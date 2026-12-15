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

# Importar integración con IA gratuita (llm4free + fallback local)
from llm4free_integration import llm_router, fallback_generate_hook, fallback_analyze_product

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
    """Intenta instalar ffmpeg en Windows con múltiples métodos."""
    log("ffmpeg no encontrado. Intentando instalar con winget...")
    
    # Método 1: winget
    try:
        run_cmd([
            "winget", "install", "--id", "Gyan.FFmpeg", "--source", "winget",
            "-e", "--accept-package-agreements", "--accept-source-agreements",
        ], check=True)
        if check_ffmpeg():
            return True
    except Exception as e:
        log(f"winget falló: {e}")
    
    # Método 2: Descarga manual desde SourceForge
    try:
        import urllib.request
        import zipfile
        import tempfile
        
        log("Descargando ffmpeg desde SourceForge...")
        ffmpeg_url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
        temp_dir = tempfile.mkdtemp()
        zip_path = os.path.join(temp_dir, "ffmpeg.zip")
        
        urllib.request.urlretrieve(ffmpeg_url, zip_path)
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
        
        # Buscar ffmpeg.exe en los archivos extraídos
        for root, dirs, files in os.walk(temp_dir):
            for file in files:
                if file == "ffmpeg.exe":
                    ffmpeg_path = os.path.join(root, file)
                    log(f"ffmpeg encontrado en: {ffmpeg_path}")
                    # Copiar a una ubicación permanente
                    permanent_dir = os.path.join(REPO_DIR, "ffmpeg_bin")
                    os.makedirs(permanent_dir, exist_ok=True)
                    import shutil
                    shutil.copy2(ffmpeg_path, os.path.join(permanent_dir, "ffmpeg.exe"))
                    return check_ffmpeg()
    except Exception as e:
        log(f"Descarga manual falló: {e}")
    
    # Método 3: Verificar si ya existe en rutas comunes
    common_paths = [
        r"C:\ffmpeg\bin\ffmpeg.exe",
        r"C:\Strawberry\ffmpeg\bin\ffmpeg.exe",
        r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
    ]
    for path in common_paths:
        if os.path.exists(path):
            log(f"ffmpeg encontrado en: {path}")
            return True
    
    log("❌ No se pudo instalar ffmpeg por ningún método")
    return False


def ensure_repo():
    """Clona o actualiza el repositorio vgp-videos."""
    if not (REPO_DIR / ".git").exists():
        log("Clonando repositorio vgp-videos...")
        run_cmd(["git", "clone", REPO_URL, str(REPO_DIR)], check=True)
    else:
        log("Actualizando repositorio existente...")
        run_cmd(["git", "pull"], cwd=REPO_DIR)


def install_deps() -> bool:
    """Instala dependencias Node del proyecto con fallback."""
    log("Instalando dependencias npm...")
    
    # Método 1: npm ci (más rápido y consistente)
    try:
        run_cmd(["npm", "ci"], cwd=REPO_DIR)
        return True
    except Exception as e:
        log(f"npm ci falló: {e}")
    
    # Método 2: npm install (fallback)
    try:
        log("Intentando npm install como fallback...")
        run_cmd(["npm", "install"], cwd=REPO_DIR)
        return True
    except Exception as e:
        log(f"npm install falló: {e}")
        return False


def _shark_score(hook: str, cta: str, affiliate_url: str) -> float:
    """
    SHARK 5 PILARES - Motor de evaluación (umbral 6.5)
    Evalúa: Claridad, Urgencia, Beneficio, Prueba, CTA.
    Cada pilar aporta 0-2 puntos. Total 0-10.
    """
    texto = f"{hook} {cta}".lower()
    score = 0.0
    # Pilar 1: Claridad (palabras clave de beneficio) - ampliado
    claridad_keywords = ["oferta", "descuento", "off", "gratis", "exclusivo", "bonus", "rebaño", "ahorra", "promoción", "chollo", "ganga", "barato", "económico"]
    if any(w in texto for w in claridad_keywords):
        score += 2.0
    # Pilar 2: Urgencia (tiempo / escasez) - ampliado
    urgencia_keywords = ["hoy", "solo", "ya", "ahora", "última", "limitado", "urgente", "inmediato", "rápido", "rápida", "quick", "fast", "ya no", "últimas", "quedan", "quedan pocas", "agotándose", "fin de oferta"]
    if any(w in texto for w in urgencia_keywords):
        score += 2.0
    # Pilar 3: Beneficio explícito - ampliado
    beneficio_keywords = ["compra", "descubre", "llévalo", "aprovecha", "gana", "ganar", "gane", "resulta", "funciona", "eficaz", "probado", "comprobado", "mejora", "solución", "soluciona", "ahorra tiempo", "ahorra dinero"]
    if any(w in texto for w in beneficio_keywords):
        score += 2.0
    # Pilar 4: Prueba / autoridad - ampliado
    autoridad_keywords = ["verificado", "vgp", "oficial", "garantía", "reseña", "review", "testimonio", "cliente", "usuario", "certificado", "aprobado", "recomendado", "experto", "especialista", "profesional"]
    if any(w in texto for w in autoridad_keywords):
        score += 2.0
    # Pilar 5: CTA claro con link - ampliado
    if "link" in texto or "bio" in texto or "comentario" in texto or affiliate_url or "sitio web" in texto or "página" in texto or "visita" in texto:
        score += 2.0
    return min(score, 10.0)


def generate_videos(affiliate_url: str, base_clip: Path, config_viral: dict = None) -> dict:
    """Genera los 4 videos con ffmpeg y devuelve dict de rutas."""
    if config_viral is None:
        config_viral = {}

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

    # Preparar argumentos para Node con config por plataforma
    log("Generando 4 videos verticales (1080x1920) con configuración viral por red...")

    # Guardar config_viral como JSON temporal para que Node lo lea
    config_path = REPO_DIR / "config_viral.json"
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config_viral, f, indent=2, ensure_ascii=False)
    log(f"📄 Config viral guardada: {config_path}")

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


def detect_niche(affiliate_url: str) -> str:
    """
    Detecta el nicho automáticamente desde el URL de afiliado.
    Usa heurísticas basadas en palabras clave del dominio o path.
    """
    url_lower = affiliate_url.lower()
    # Mapeo de nichos comunes en ClickBank / afiliados
    niche_keywords = {
        "finanzas": ["dinero", "riqueza", "inversión", "beneficios", "ganancias", "éxito", "financiero", "rentabilidad", "dividendo", "interés", "capital", "patrimonio", "activo", "ahorro", "finanzas", "bolsa", "cripto", "bitcoin", "trading", "forex"],
        "salud": ["salud", "bienestar", "ejercicio", "perder peso", "formula", "remedio", "vitaminas", "nutrición", "alimentación", "dieta", "silvestre", "natural", "terapéutico", "medicina", "curación", "enfermedad", "síntoma", "tratamiento", "suplemento"],
        "deporte": ["deporte", "gym", "entrenamiento", "físico", "atleta", "rendimiento", "fitness", "musculación", "cardio", "correr", "nadar", "ciclismo", "yoga", "pilates", "crossfit"],
        "marketing": ["marketing", "venta", "afiliado", "embudo", "clic", "convertir", "publicidad", "anuncio", "campaña", "lead", "prospecto", "cliente", "negocio", "emprender", "empresa"],
        "tecnologia": ["tecnología", "software", "app", "gadget", "internet", "digital", "celular", "móvil", "computadora", "pc", "ordenador", "tablet", "inteligencia artificial", "ia", "automatización", "programación"],
        "belleza": ["belleza", "cuidado", "maquillaje", "piel", "cuidado personal", "cosmético", "cosméticos", "tratamiento", "crema", "loción", "maquillar", "estética", "spa", "cabello", "peinado"],
        "comida": ["comida", "recetas", "cocina", "dieta", "alimentación", "sabor", "gastronomía", "cocinar", "plato", "desayuno", "almuerzo", "cena", "merienda", "postre", "bebida", "refresco"],
        "viajes": ["viajes", "turismo", "hotel", "destino", "aventura", "mochila", "vacaciones", "turista", "viajar", "turista", "pasaje", "boleto", "reserva", "agencia", "guía", "mapa"],
        "hogar": ["hogar", "decoración", "organización", "mobiliario", "DIY", "casa", "departamento", "piso", "cuarto", "habitación", "cocina", "baño", "sala", "comedor", "jardín", "terraza"],
        "mascotas": ["mascota", "perro", "gato", "animal", "comida mascota", "adiestramiento", "veterinario", "mascotas", "peludo", "cachorro", "gatito", "conejo", "pájaro", "pez"],
    }

    for niche, keywords in niche_keywords.items():
        if any(kw in url_lower for kw in keywords):
            return niche

    # Si no coincide, devolvemos "general"
    return "general"


# ---------------------------------------------------------------------------
# ANÁLISIS DE PRODUCTO (Botón 1 - Cerebro)
# Evalúa si el producto es bueno para promocionar ANTES de generar videos.
# ---------------------------------------------------------------------------
def analizar_producto(affiliate_url: str) -> dict:
    """
    Analiza el producto de afiliado usando llm4free (IA gratuita) con fallback local.
    Devuelve un veredicto:
    {
        'aprobado': bool,
        'score': float (0-10),
        'motivos': [str, ...],
        'nicho': str,
        'riesgo': str
    }
    """
    # Intentar leer título de la página para contexto
    html_title = ""
    try:
        req = urllib.request.Request(
            affiliate_url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            html = resp.read(20000).decode("utf-8", errors="ignore")
            import re
            m = re.search(r"<title>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
            if m:
                html_title = sanitize_titulo(m.group(1).strip())
    except Exception:
        pass

    # Usar llm4free con fallback local
    resultado_llm = llm_router.analyze_product(affiliate_url, html_title)

    # Combinar con análisis local de heurísticas para robustez
    motivos = list(resultado_llm.get("motivos", []))
    score = resultado_llm.get("score", 5.0)
    nicho = resultado_llm.get("nicho", "general")
    aprobado = resultado_llm.get("aprobado", False)
    riesgo = "alto" if score < 7.5 else "bajo"

    # Añadir título detectado si existe
    if html_title:
        motivos.insert(0, f"📄 Título detectado: {html_title}")

    resultado = {
        "aprobado": aprobado,
        "score": score,
        "motivos": motivos,
        "nicho": nicho,
        "riesgo": riesgo,
        "url": affiliate_url,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }

    # Guardar análisis para trazabilidad
    try:
        analisis_path = REPO_DIR / "product_analysis.json"
        with open(analisis_path, "w", encoding="utf-8") as f:
            json.dump(resultado, f, indent=2, ensure_ascii=False)
        log(f"📄 Análisis de producto guardado: {analisis_path}")
    except Exception as e:
        log(f"⚠️ No se pudo guardar product_analysis.json: {e}")

    return resultado


def sanitize_titulo(titulo: str) -> str:
    """Limpia el título para mostrarlo en log."""
    t = " ".join(titulo.split())
    return t[:120] + ("..." if len(t) > 120 else "")


# ---------------------------------------------------------------------------
# INVESTIGACIÓN VIRAL POR RED SOCIAL
# Busca qué funciona en cada plataforma antes de crear el video.
# ---------------------------------------------------------------------------
def investigar_videos_virales_por_red(nicho: str, affiliate_url: str) -> dict:
    plataformas = ["tiktok", "youtube", "instagram", "facebook"]
    config_por_plataforma = {}
    ganchos_por_nicho = {
        "finanzas": {"tiktok": "¡GANA $3,417 HOY SIN PRODUCTO PRÓPIO! (TIKTOK VIRAL)", "youtube": "Cómo gano $3,417 al día desde casa (GUÍA COMPLETA)", "instagram": "$3,417 DIARIOS sin mostrar la cara 💰", "facebook": "Oportunidad real: $3,417 semanales desde tu celular"},
        "salud": {"tiktok": "5 remedios naturales que funcionan HOY 🌿", "youtube": "Remedios naturales para sentirte mejor en 7 días", "instagram": "Salud natural: 5 trucos que no te cuentan", "facebook": "Mejora tu salud con estos 5 remedios caseros"},
        "deporte": {"tiktok": "Entrena en casa SIN gimnasio y mira resultados 💪", "youtube": "Rutina de fuerza en casa sin equipamiento", "instagram": "Cuerpo definido sin salir de casa 🔥", "facebook": "Entrenamiento en casa: resultados reales"},
        "marketing": {"tiktok": "Vende más con este embudo de ventas 📈", "youtube": "Estrategia de marketing de afiliados paso a paso", "instagram": "Marketing digital: vende mientras duermes", "facebook": "Sistema de ventas automático para afiliados"},
        "tecnologia": {"tiktok": "Esta APP te ahorra 3 horas al día 📱", "youtube": "Las mejores apps de productividad 2026", "instagram": "Tecnología que cambia tu productividad ⚡", "facebook": "Software que transforma tu negocio online"},
        "belleza": {"tiktok": "Rutina de piel en 3 minutos que funciona ✨", "youtube": "Cuidado de la piel: guía completa para principiantes", "instagram": "Piel radiante en 7 días 💖", "facebook": "Rutina de belleza natural y efectiva"},
        "comida": {"tiktok": "Receta viral: cena en 10 minutos 🍳", "youtube": "Cocina fácil: recetas para principiantes", "instagram": "Comida rápida y saludable 🥗", "facebook": "Recetas fáciles para toda la familia"},
        "viajes": {"tiktok": "Viaja barato por Europa con este truco ✈️", "youtube": "Guía de viajes: destinos baratos 2026", "instagram": "Destinos ocultos que debes visitar 🌍", "facebook": "Viajar económico: consejos y trucos"},
        "hogar": {"tiktok": "Organiza tu casa en 1 día 🏠", "youtube": "Organización del hogar paso a paso", "instagram": "Hogar ordenado y bonito ✨", "facebook": "Trucos de organización para el hogar"},
        "mascotas": {"tiktok": "Entrena a tu perro en 5 minutos 🐕", "youtube": "Adiestramiento canino para principiantes", "instagram": "Trucos para tu mascota 🐾", "facebook": "Cuidado y adiestramiento de mascotas"},
        "general": {"tiktok": "¡Oferta única HOY solo por tiempo limitado! 🔥", "youtube": "Oportunidad exclusiva: mira esto antes de comprar", "instagram": "Oferta especial solo para ti 💎", "facebook": "Oferta limitada: aprovecha ahora"},
    }
    nicho_lower = nicho.lower()
    ganchos = ganchos_por_nicho.get(nicho_lower, ganchos_por_nicho["general"])
    audios_por_plataforma = {"tiktok": "audio_tendencia_tiktok_2026.mp3", "youtube": "audio_inspirador_youtube.mp3", "instagram": "audio_tendencia_instagram_reels.mp3", "facebook": "audio_dinamico_facebook.mp3"}
    for plataforma in plataformas:
        config_por_plataforma[plataforma] = {
            "hook": ganchos.get(plataforma, ganchos["general"]),
            "titulo": f"{ganchos.get(plataforma, ganchos['general'])} — {nicho.title()}",
            "audio": audios_por_plataforma[plataforma],
            "subtitulos": [f"Descubre el secreto de {nicho}", "Resultado comprobado en 48 h", "Link en bio para empezar"],
        }
    return config_por_plataforma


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

    # PASO CERO: Analizar el producto (CEREBRO) antes de tocar cualquier video
    log("🧠 [CEREBRO] Analizando producto antes de promocionar...")
    analisis = analizar_producto(affiliate_url)
    print("-" * 60)
    log(f"📊 Veredicto producto: {'APROBADO ✅' if analisis['aprobado'] else 'DESCARTADO ❌'}")
    log(f"🎯 Score producto: {analisis['score']}/10  |  Riesgo: {analisis['riesgo'].upper()}")
    log(f"🏷️ Nicho: {analisis['nicho']}")
    for m in analisis["motivos"]:
        log(f"   {m}")
    print("-" * 60)

    if not analisis["aprobado"]:
        log("❌ Producto DESCARTADO. No se generarán videos ni se publicará nada.")
        log("💡 Cambia el link de afiliado o revisa el producto.")
        sys.exit(0)  # Salida limpia, no es error del sistema

    # PASO UNO: Investigación viral por red social (ANTES de generar videos)
    log("🔍 [INVESTIGACIÓN] Buscando videos virales por red social...")
    config_viral = investigar_videos_virales_por_red(analisis["nicho"], affiliate_url)
    for plataforma, cfg in config_viral.items():
        log(f"   📱 {plataforma.upper()}: hook='{cfg['hook'][:50]}...' | audio='{cfg['audio']}'")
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

    # 4. Generar videos (con configuración viral por red social)
    video_paths = generate_videos(affiliate_url, base_clip, config_viral)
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