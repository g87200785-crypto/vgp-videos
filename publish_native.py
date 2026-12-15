import sys
import os
import json
import subprocess
import time
from pathlib import Path

# ---------------------------------------------------------------------------
# Variables de entorno usadas (GitHub Secrets / .env):
#   YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN
#   TIKTOK_ACCESS_TOKEN, INSTAGRAM_ACCESS_TOKEN, FACEBOOK_ACCESS_TOKEN, FB_PAGE_ID, INSTAGRAM_USER_ID
# ---------------------------------------------------------------------------

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
TOKEN_URI = "https://oauth2.googleapis.com/token"


def validar_tokens_requeridos(platform: str) -> tuple[bool, str]:
    """
    Valida que los tokens requeridos estén presentes antes de publicar.
    Devuelve (True, mensaje) si todo está OK, o (False, mensaje_error) si falta algo.
    """
    if platform == "youtube":
        client_id = os.getenv("YOUTUBE_CLIENT_ID")
        client_secret = os.getenv("YOUTUBE_CLIENT_SECRET")
        refresh_token = os.getenv("YOUTUBE_REFRESH_TOKEN")
        if not client_id:
            return False, "Falta YOUTUBE_CLIENT_ID"
        if not client_secret:
            return False, "Falta YOUTUBE_CLIENT_SECRET"
        if not refresh_token:
            return False, "Falta YOUTUBE_REFRESH_TOKEN"
        return True, "Tokens YouTube OK"

    elif platform == "tiktok":
        access_token = os.getenv("TIKTOK_ACCESS_TOKEN")
        if not access_token:
            return False, "Falta TIKTOK_ACCESS_TOKEN"
        return True, "Token TikTok OK"

    elif platform == "instagram":
        access_token = os.getenv("INSTAGRAM_ACCESS_TOKEN")
        ig_user_id = os.getenv("INSTAGRAM_USER_ID")
        if not access_token:
            return False, "Falta INSTAGRAM_ACCESS_TOKEN"
        if not ig_user_id:
            return False, "Falta INSTAGRAM_USER_ID"
        return True, "Tokens Instagram OK"

    elif platform == "facebook":
        page_id = os.getenv("FB_PAGE_ID")
        access_token = os.getenv("FACEBOOK_ACCESS_TOKEN")
        if not page_id:
            return False, "Falta FB_PAGE_ID"
        if not access_token:
            return False, "Falta FACEBOOK_ACCESS_TOKEN"
        return True, "Tokens Facebook OK"

    return True, "Plataforma desconocida, sin validación"


def _safe_publish(platform, video_path, uid):
    """
    Intenta publicar el video en la plataforma dada.
    Devuelve True si el envío se realizó correctamente.
    """
    # Validar tokens antes de intentar publicar
    token_ok, token_msg = validar_tokens_requeridos(platform)
    if not token_ok:
        print(f"❌ {platform}: {token_msg}")
        return False
    print(f"✅ {platform}: {token_msg}")

    try:
        hook_score = float(os.getenv('HOOK_SCORE', '0'))
        min_score = float(os.getenv('MIN_HOOK_SCORE', '0'))
    except ValueError:
        hook_score = 0.0
        min_score = 0.0

    if hook_score < min_score:
        print(f"❌ Hook score {hook_score} < min {min_score} para {platform}. Se omitirá.")
        return False

    # title y description vienen del entorno o se generan por defecto
    title = os.getenv("TITLE", f"Oferta VGP — {platform.upper()}")
    description = os.getenv("DESCRIPTION", f"Publicado desde MarketingBot v138. {os.getenv('LANDING_URL', '')}")

    print(f"🚀 Subiendo {platform} …")

    if platform == "youtube":
        ok = _upload_youtube(video_path)
    elif platform == "tiktok":
        ok = _publish_tiktok(os.getenv("TIKTOK_ACCESS_TOKEN"), video_path, title, description)
    elif platform == "instagram":
        ok = _publish_instagram(os.getenv("INSTAGRAM_ACCESS_TOKEN"), video_path, title, description)
    elif platform == "facebook":
        page_id = os.getenv("FB_PAGE_ID")
        if not page_id:
            print("❌ Facebook: falta variable de entorno FB_PAGE_ID")
            return False
        ok = _publish_facebook(page_id, os.getenv("FACEBOOK_ACCESS_TOKEN"), video_path, title, description)
    else:
        print(f"❌ Plataforma desconocida: {platform}")
        return False

    if ok:
        print(f"✅ {platform} publicado correctamente ({video_path})")
    else:
        print(f"⚠️ Verificación fallida para {platform}")
    return ok


def _upload_youtube(video_path):
    """
    Sube el video a YouTube usando la YouTube Data API v3 con OAuth
    (refresh token). NO usa Selenium ni navegador.
    """
    client_id = os.getenv("YOUTUBE_CLIENT_ID")
    client_secret = os.getenv("YOUTUBE_CLIENT_SECRET")
    refresh_token = os.getenv("YOUTUBE_REFRESH_TOKEN")

    if not client_id or not client_secret or not refresh_token:
        print("❌ YouTube: faltan YOUTUBE_CLIENT_ID / YOUTUBE_CLIENT_SECRET / YOUTUBE_REFRESH_TOKEN")
        return False

    try:
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
    except ImportError as exc:
        print(f"❌ YouTube: faltan dependencias de la API de Google ({exc}). "
              f"Instala: pip install google-api-python-client google-auth google-auth-oauthlib")
        return False

    creds = Credentials(
        None,
        refresh_token=refresh_token,
        client_id=client_id,
        client_secret=client_secret,
        token_uri=TOKEN_URI,
        scopes=SCOPES,
    )
    try:
        creds.refresh(Request())
    except Exception as exc:
        print(f"❌ YouTube: no se pudo refrescar el token OAuth: {exc}")
        return False

    youtube = build("youtube", "v3", credentials=creds)

    title = os.getenv("TITLE", f"Video {Path(video_path).stem}")
    desc = os.getenv("DESCRIPTION", "Publicado desde MarketingBot (YouTube Data API v3)")
    tags = [t.strip() for t in os.getenv("YOUTUBE_TAGS", "oferta,marketing").split(",") if t.strip()]
    privacy = os.getenv("YOUTUBE_PRIVACY", "public")

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": title[:100],
                "description": desc[:5000],
                "tags": tags,
                "categoryId": "22",
            },
            "status": {
                "privacyStatus": privacy,
                "madeForKids": False,
                "selfDeclaredMadeForKids": False,
            },
        },
        media_body=MediaFileUpload(video_path, chunksize=-1, resumable=True),
    )

    video_id = None
    for status, response in request:
        if status is not None:
            print(f"📥 Progreso YouTube: {int(status.progress() * 100)}%")
        elif isinstance(response, dict) and "id" in response:
            video_id = response["id"]

    if not video_id:
        print("❌ YouTube: upload incompleto, no se obtuvo video_id")
        return False
    print(f"✅ YouTube publicado: https://youtu.be/{video_id}")
    return bool(video_id)


def _publish_facebook(page_id, access_token, video_path, title, description):
    """Publica un video real en Facebook Page mediante Graph API (upload de video)."""
    try:
        import requests
    except ImportError:
        print("❌ Facebook: faltan dependencias. Instala: pip install requests")
        return False

    url = f"https://graph-video.facebook.com/v21.0/{page_id}/videos"
    title = title[:100] if title else f"Video de MarketingBot"
    description = description[:2000] if description else "Publicado desde MarketingBot (MCP + vgp-videos)"

    try:
        with open(video_path, "rb") as f:
            files = {"source": f}
            data = {
                "access_token": access_token,
                "title": title,
                "description": description,
                "privacy": "EVERYONE",
                "published": "true",
            }
            r = requests.post(url, data=data, files=files, timeout=300)
            r.raise_for_status()
            res = r.json()
            video_id = res.get("id")
            if video_id:
                print(f"✅ Facebook publicado: https://facebook.com/{page_id}/videos/{video_id}")
                return True
            print(f"⚠️ Facebook: respuesta sin video_id → {res}")
            return False
    except Exception as exc:
        print(f"❌ Facebook: error subiendo video: {exc}")
        return False


def _publish_instagram(access_token, video_path, title, description):
    """Publica un video en Instagram Reels (Graph API two-step)."""
    try:
        import requests
    except ImportError:
        print("❌ Instagram: faltan dependencias. Instala: pip install requests")
        return False

    ig_user_id = os.getenv("INSTAGRAM_USER_ID")
    if not ig_user_id:
        print("❌ Instagram: falta INSTAGRAM_USER_ID")
        return False

    caption = (description or "")[:2200]
    title = title or "Video"
    media_url = None

    try:
        # Paso 1: crear contenedor de video (requiere URL pública)
        create_url = f"https://graph.facebook.com/v21.0/{ig_user_id}/media"
        create_data = {
            "video_url": media_url or video_path,
            "access_token": access_token,
            "caption": f"{title}\n\n{caption}",
            "media_type": "REELS",
        }
        r = requests.post(create_url, data=create_data, timeout=120)
        r.raise_for_status()
        creation_id = r.json().get("id")
        if not creation_id:
            print(f"⚠️ Instagram: no se obtuvo creation_id → {r.text}")
            return False

        # Paso 2: publicar contenedor
        pub_url = f"https://graph.facebook.com/v21.0/{ig_user_id}/media_publish"
        pub_data = {"creation_id": creation_id, "access_token": access_token}
        r2 = requests.post(pub_url, data=pub_data, timeout=120)
        r2.raise_for_status()
        print(f"✅ Instagram Reel publicado (creation_id={creation_id})")
        return True
    except Exception as exc:
        print(f"❌ Instagram: error publicando Reel: {exc}")
        return False


def _publish_tiktok(access_token, video_path, title, description):
    """Intenta publicar en TikTok mediante Content Posting API (si hay upload_url)."""
    try:
        import requests
    except ImportError:
        print("❌ TikTok: faltan dependencias. Instala: pip install requests")
        return False

    print("⚠️ TikTok: publicación real requiere upload_url previa de TikTok (Content Posting API). Se omite subida de archivo.")
    return False


def main():
    if len(sys.argv) < 3:
        print("Uso: python publish_native.py <platform> <video_path>")
        sys.exit(1)

    platform = sys.argv[1].lower()
    video_path = sys.argv[2]
    uid = f"VGP_{platform}_{int(time.time())}"

    ok = _safe_publish(platform, video_path, uid)

    if ok:
        print(f"🔍 Verificación OK para {platform}")
    else:
        print(f"⚠️ Verificación fallida para {platform}")

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
