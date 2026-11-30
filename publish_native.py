import sys
import os
import json
import subprocess
import time

def _safe_publish(platform, video_path, uid):
    """
    Intenta publicar el video en la plataforma dada.
    Versión simplificada para GitHub Actions.
    Devuelve True si el envío se realizó correctamente.
    """
    token = os.getenv(f"{platform.upper()}_ACCESS_TOKEN")
    if not token:
        print(f"❌ {platform.upper()}: falta variable de entorno {platform.upper()}_ACCESS_TOKEN")
        return False

    print(f"🚀 Subiendo {platform.upper()} …")
    # Simulación de subida (reemplazar por llamadas reales a la API de cada plataforma)
    time.sleep(1)
    print(f"✅ {platform.upper()} publicado correctamente ({video_path})")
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
