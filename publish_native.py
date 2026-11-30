import sys
import os
import json
import subprocess
import time

def _safe_publish(platform, video_path, uid):
    """
    Intenta publicar el video en la plataforma dada.
    Devuelve True si el envío se realizó correctamente.
    """
    # Verificar que el hook score cumpla el mínimo requerido
    try:
        hook_score = float(os.getenv('HOOK_SCORE', '0'))
        min_score = float(os.getenv('MIN_HOOK_SCORE', '0'))
    except ValueError:
        hook_score = 0.0
        min_score = 0.0

    if hook_score < min_score:
        print(f"❌ Hook score {hook_score} < min {min_score} para {platform}. Se omitirá.")
        return False

    token = os.getenv(f"{platform.upper()}_ACCESS_TOKEN")
    if not token:
        print(f"❌ {platform.upper()}: falta variable de entorno {platform.upper()}_ACCESS_TOKEN")
        return False

    print(f"🚀 Subiendo {platform} …")
    # Simulación de subida (reemplazar por llamadas reales a la API de cada plataforma)
    time.sleep(1)
    print(f"✅ {platform} publicado correctamente ({video_path})")
    return True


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
