import os
import json
import base64
import urllib.request
import urllib.error


def api(method, url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, method=method)
    if headers:
        for k, v in headers.items():
            req.add_header(k, v)
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8")


def github_api(method, path, data=None, token=None):
    url = "https://api.github.com" + path
    headers = {
        "Authorization": "token " + token,
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
    }
    return api(method, url, data=data, headers=headers)


def get_github_public_key(token, repo):
    st, body = github_api("GET", "/repos/" + repo + "/actions/secrets/public-key", token=token)
    if st != 200:
        raise RuntimeError(f"No se pudo obtener la clave pública de GitHub: {st} {body}")
    return json.loads(body)


def encrypt_secret(public_key_b64, plaintext):
    from nacl.public import PublicKey, SealedBox
    pk = PublicKey(base64.b64decode(public_key_b64))
    box = SealedBox(pk)
    encrypted = box.encrypt(plaintext.encode("utf-8"))
    return base64.b64encode(encrypted).decode("utf-8")


def set_github_secret(token, repo, name, value, key_id, public_key_b64):
    encrypted = encrypt_secret(public_key_b64, value)
    data = json.dumps({"encrypted_value": encrypted, "key_id": key_id}).encode("utf-8")
    st, body = github_api("PUT", "/repos/" + repo + "/actions/secrets/" + name, data=data, token=token)
    if st not in (200, 201):
        raise RuntimeError(f"No se pudo actualizar el secreto {name}: {st} {body}")
    print(f"✅ Secreto actualizado: {name}")


def refresh_tiktok_token():
    """Refresca el access token de TikTok usando el refresh token."""
    client_key = os.getenv("TIKTOK_CLIENT_KEY")
    client_secret = os.getenv("TIKTOK_CLIENT_SECRET")
    refresh_token = os.getenv("TIKTOK_REFRESH_TOKEN")

    if not all([client_key, client_secret, refresh_token]):
        print("⚠️ Faltan credenciales de TikTok, saltando refrescado")
        return None

    payload = {
        "client_key": client_key,
        "client_secret": client_secret,
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    }
    data = json.dumps(payload).encode("utf-8")
    st, body = api(
        "POST",
        "https://open-api.tiktok.com/oauth/access_token/",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    if st != 200:
        print(f"❌ Error refrescando TikTok: {st} {body}")
        return None

    resp = json.loads(body)
    if resp.get("error_code") != 0:
        print(f"❌ TikTok API error: {resp}")
        return None

    data_obj = resp.get("data", {})
    new_access_token = data_obj.get("access_token")
    new_refresh_token = data_obj.get("refresh_token", refresh_token)
    expires_in = data_obj.get("expires_in", 0)

    print(f"✅ TikTok token refrescado (expires_in: {expires_in}s)")
    return new_access_token, new_refresh_token


def refresh_meta_token():
    """Refresca el access token de Meta (IG/FB) usando fb_exchange_token."""
    app_id = os.getenv("META_APP_ID")
    app_secret = os.getenv("META_APP_SECRET")
    short_lived_token = os.getenv("META_TOKEN") or os.getenv("INSTAGRAM_ACCESS_TOKEN") or os.getenv("FACEBOOK_ACCESS_TOKEN")

    if not all([app_id, app_secret, short_lived_token]):
        print("⚠️ Faltan credenciales de Meta, saltando refrescado")
        return None

    url = (
        "https://graph.facebook.com/v19.0/oauth/access_token"
        "?grant_type=fb_exchange_token"
        f"&client_id={app_id}"
        f"&client_secret={app_secret}"
        f"&fb_exchange_token={short_lived_token}"
    )
    st, body = api("GET", url)
    if st != 200:
        print(f"❌ Error refrescando Meta: {st} {body}")
        return None

    resp = json.loads(body)
    if "error" in resp:
        print(f"❌ Meta API error: {resp['error']}")
        return None

    new_access_token = resp.get("access_token")
    expires_in = resp.get("expires_in", 0)

    print(f"✅ Meta token refrescado (expires_in: {expires_in}s)")
    return new_access_token, None  # Meta no devuelve refresh token separado


def main():
    token = os.getenv("GH_PAT")
    if token:
        token = token.strip()
    repo = os.getenv("GITHUB_REPOSITORY", "g87200785-crypto/vgp-videos")

    if not token:
        print("❌ Falta GH_PAT para actualizar secrets en GitHub")
        return

    print("🔑 Iniciando refrescado de tokens...")

    # Obtener clave pública de GitHub
    pk_info = get_github_public_key(token, repo)
    key_id = pk_info["key_id"]
    public_key_b64 = pk_info["key"]

    # Refrescar TikTok
    tiktok_result = refresh_tiktok_token()
    if tiktok_result:
        new_access_token, new_refresh_token = tiktok_result
        set_github_secret(token, repo, "TIKTOK_ACCESS_TOKEN", new_access_token, key_id, public_key_b64)
        set_github_secret(token, repo, "TIKTOK_REFRESH_TOKEN", new_refresh_token, key_id, public_key_b64)

    # Refrescar Meta
    meta_result = refresh_meta_token()
    if meta_result:
        new_access_token, _ = meta_result
        set_github_secret(token, repo, "INSTAGRAM_ACCESS_TOKEN", new_access_token, key_id, public_key_b64)
        set_github_secret(token, repo, "FACEBOOK_ACCESS_TOKEN", new_access_token, key_id, public_key_b64)
        set_github_secret(token, repo, "META_TOKEN", new_access_token, key_id, public_key_b64)

    print("✅ Refrescado de tokens completado")


if __name__ == "__main__":
    main()