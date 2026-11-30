#!/usr/bin/env python3
"""
================================================================================
BOTÓN 1 - AGENTE DE AUTOMATIZACIÓN COMPLETA
================================================================================
Uso:
    python boton1_agent.py "https://tu-link-de-afiliado.com"
    python boton1_agent.py "https://tu-link-de-afiliado.com" "C:\\ruta\\al\\video\\base.mp4"

Qué hace:
  1. Asegura que el repositorio vgp-videos esté clonado y actualizado.
  2. Verifica/instala ffmpeg (requerido para generar videos).
  3. Instala dependencias Node (axios, dotenv).
  4. Genera 4 videos verticales (TikTok, YouTube Shorts, Instagram Reels, Facebook)
     con hook, CTA y subtítulos sincronizados.
  5. Publica cada video en su red social correspondiente.
  6. Verifica y muestra el resultado final de cada plataforma.
================================================================================
"""

import sys
import os
import json
import subprocess
import time
import urllib.request
import shutil
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------
REPO_DIR = Path(__file__).parent.resolve()
BASE_CLIP_DEFAULT = REPO_DIR / "media" / "videos" / "base.mp4"
GENERATED_DIR = REPO_DIR / "media" / "videos" / "generated"
REPO_URL = "https://github.com/g87200785-crypto/vgp-videos.git"

PLATFORMS = ["tiktok", "youtube", "instagram", "facebook"]


def log(msg: str):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def run_cmd(cmd, cwd=None, check=False):
    """Ejecuta un comando y muestra su salida en tiempo real."""
    log(f"> {' '.join(cmd) if isinstance(cmd, list) else cmd}")
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if result.stdout:
        for line in result.stdout.strip().splitlines():
            log(line)
    if result.stderr:
        for line in result.stderr.strip().splitlines():
            log(line)
    if check and result.returncode != 0:
        raise RuntimeError(f"Comando falló con código {result.returncode}")
    return result
def install_ffmpeg_windows() -> bool:
    """Intenta instalar ffmpeg en Windows usando winget."""
    log("ffmpeg no encontrado. Intentando instalar con winget...")
    try:
        run_cmd([
            "winget", "install", "--id", "Gyan.FFmpeg", "--source", "winget",
            "-e", "--accept-package-agreements", "--accept-source-agreements",
        ], check=True)
        return check_ffmpeg()
    except Exception as e:
        log(f"No se pudo instalar ffmpeg automáticamente: {e}")
        return False


def ensure_repo():
    """Clona o actualiza el repositorio vgp-videos."""
    if not (REPO_DIR / ".git").exists():
        log("Clonando repositorio vgp-videos...")
        run_cmd(["git", "clone", REPO_URL, str(REPO_DIR)], check=True)
    else:
        log("Actualizando repositorio existente...")
        run_cmd(["git", "pull"], cwd=REPO_DIR)


def install_deps():
    """Instala dependencias Node del proyecto."""
    log("Instalando dependencias npm...")
    run_cmd(["npm", "ci"], cwd=REPO_DIR)


def _shark_score(hook: str, cta: str, affiliate_url: str) -> float:
    """
    SHARK 5 PILARES - Motor de evaluación (umbral 7.5)
    Evalúa: Claridad, Urgencia, Beneficio, Prueba, CTA.
    Cada pilar aporta 0-2 puntos. Total 0-10.
    """
    texto = f"{hook} {cta}".lower()
    score = 0.0
    # Pilar 1: Claridad (palabras clave de beneficio)
    if any(w in texto for w in ["oferta", "descuento", "off", "gratis", "exclusivo"]):
        score += 2.0
    # Pilar 2: Urgencia (tiempo / escasez)
    if any(w in texto for w in ["hoy", "solo", "ya", "ahora", "última", "limitado"]):
        score += 2.0
    # Pilar 3: Beneficio explícito
    if any(w in texto for w in ["compra", "descubre", "llévalo", "aprovecha", "gana"]):
        score += 2.0
    # Pilar 4: Prueba / autoridad
    if any(w in texto for w in ["verificado", "vgp", "oficial", "garantía", "reseña"]):
        score += 2.0
    # Pilar 5: CTA claro con link
    if "link" in texto or "bio" in texto or "comentario" in texto or affiliate_url:
        score += 2.0
    return min(score, 10.0)


def generate_videos(affiliate_url: str, base_clip: Path) -> dict:
    """Genera los 4 videos con ffmpeg y devuelve dict de rutas."""
    if not base_clip.exists():
        GENERATED_DIR.mkdir(parents=True, exist_ok=True)
        log(f"Clip base no encontrado: {base_clip}")
        log("Descargando clip base de ejemplo (Big Buck Bunny)...")
        try:
            urllib.request.urlretrieve(
                "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
                str(base_clip),
            )
            log("Clip base descargado correctamente.")
        except Exception as e:
            log(f"No se pudo descargar clip base: {e}")
            return {}

    log("Generando 4 videos verticales (1080x1920)...")
    run_cmd(["node", "generate_videos.js", str(base_clip), affiliate_url], cwd=REPO_DIR)

    json_path = REPO_DIR / "generated-video-paths.json"
    if json_path.exists():
        with open(json_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def publish_videos(video_paths: dict) -> dict:
    """Publica cada video en su plataforma y devuelve resultados."""
    results = {}
    for platform in PLATFORMS:
        path = video_paths.get(platform)
        if not path:
            log(f"No hay video generado para {platform}")
            results[platform] = False
            continue

        log(f"Publicando en {platform.upper()} ...")
        result = run_cmd(["python", "publish_native.py", platform, str(path)], cwd=REPO_DIR)
        results[platform] = result.returncode == 0
    return results


def main():
    if len(sys.argv) < 2:
        print("Uso: python boton1_agent.py <link_afiliado> [ruta_clip_base]")
        print("\nEjemplo:")
        print('  python boton1_agent.py \"https://0af72967v8xx7wasoijejl5ses.hop.clickbank.net\"')
        sys.exit(1)

    affiliate_url = sys.argv[1]
    base_clip = Path(sys.argv[2]) if len(sys.argv) > 2 else BASE_CLIP_DEFAULT

    print("=" * 60)
    print("🤖 BOTÓN 1 - AGENTE DE AUTOMATIZACIÓN COMPLETA")
    print("=" * 60)
    log(f"🔗 Link de afiliado: {affiliate_url}")
    log(f"📹 Clip base: {base_clip}")
    print("-" * 60)

    # 1. Repositorio
    ensure_repo()

    # 2. ffmpeg
    if not check_ffmpeg():
        if not install_ffmpeg_windows():
            log("❌ ffmpeg es obligatorio. Instálalo manualmente o usa GitHub Actions.")
            sys.exit(1)

    # 3. Dependencias Node
    install_deps()

    # 4. Generar videos
    video_paths = generate_videos(affiliate_url, base_clip)
    if not video_paths:
        log("❌ No se pudieron generar los videos.")
        sys.exit(1)

    log(f"✅ Videos generados: {json.dumps(video_paths, indent=2, ensure_ascii=False)}")
    print("-" * 60)

    # 5. Publicar en las 4 redes
    results = publish_videos(video_paths)

    # 6. Resumen final
    print("=" * 60)
    print("📊 RESUMEN FINAL")
    print("=" * 60)
    all_ok = True
    for platform in PLATFORMS:
        ok = results.get(platform, False)
        status = "✅ PUBLICADO" if ok else "❌ FALLÓ"
        if not ok:
            all_ok = False
        log(f"{platform.upper():<12} -> {status}")
    print("-" * 60)

    if all_ok:
        log("🎉 ¡Todo publicado correctamente en las 4 plataformas!")
    else:
        log("⚠️ Algunas publicaciones fallaron. Revisa los logs arriba.")

    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()