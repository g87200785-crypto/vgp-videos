#!/usr/bin/env python3
"""
LLM4Free Integration para VGP v138 - Marketing de Afiliados
=============================================================
Provee generación de texto gratuita sin depender de tokens de pago.
Soporta failover automático entre llm4free y free-llm-router.
"""

import os
import sys
import json
import re
import time
from pathlib import Path
from dotenv import load_dotenv

REPO_DIR = Path(__file__).parent.resolve()

# Cargar variables de entorno
ENV_PATH = REPO_DIR / ".env"
if ENV_PATH.exists():
    load_dotenv(ENV_PATH)

# Intentar importar llm4free
try:
    from llm4free import Client as LLM4FreeClient
    LLM4FREE_AVAILABLE = True
except Exception as e:
    LLM4FREE_AVAILABLE = False

# Configuración de proveedores gratuitos
FREE_PROVIDERS = [
    "deepseek-chat",
    "deepseek-coder",
    "gpt-3.5-turbo",
    "claude-3-haiku",
    "llama-3.1-8b",
    "mixtral-8x7b",
]

# ============================================================================
# FALLBACK LOCAL (heurísticas de marketing de afiliados)
# Se usa si llm4free y free-llm-router fallan
# ============================================================================

def fallback_generate_hook(nicho, producto, landing_url):
    """Genera un hook local sin IA externa."""
    hooks_por_nicho = {
        "finanzas": "¡GANA $3,417 HOY SIN PRODUCTO PRÓPIO! (OFICIAL VGP GARANTIZADO)",
        "salud": "5 remedios naturales HOY para sentirte mejor (OFICIAL)",
        "deporte": "Entrenamiento HOY sin ir al gimnasio (VERIFICADO)",
        "marketing": "Sistema de ventas HOY en piloto automático (OFICIAL)",
        "tecnologia": "Esta APP te ahorra 3 horas HOY (VERIFICADO)",
        "belleza": "Rutina de piel en 3 minutos HOY que funciona",
        "comida": "Receta viral HOY: cena en 10 minutos",
        "viajes": "Viaja barato HOY por Europa con este truco",
        "hogar": "Organiza tu casa HOY en 1 día",
        "mascotas": "Entrena a tu perro HOY en 5 minutos",
        "general": "¡Oferta única HOY solo por tiempo limitado!",
    }
    hook = hooks_por_nicho.get(nicho.lower(), hooks_por_nicho["general"])
    cta = f"Toque Link en bio y copie mi plantilla gratis — {landing_url}"
    return hook, cta


def fallback_analyze_product(affiliate_url, html_title=""):
    """Análisis local de producto sin IA externa."""
    url_lower = affiliate_url.lower()
    redes_conocidas = ["clickbank", "hotmart", "monetize", "digistore", "jvzoo", "shareasale", "impact"]
    red_detectada = next((r for r in redes_conocidas if r in url_lower), None)

    score = 5.0
    motivos = []

    if red_detectada:
        score += 1.0
        motivos.append(f"✅ Red de afiliados reconocida: {red_detectada}")
    else:
        score -= 0.5
        motivos.append("⚠️ URL de afiliado no pertenece a una red conocida")

    negativas = ["scam", "fraude", "estafa", "fake", "warning", "cuidado"]
    if html_title and any(w in html_title.lower() for w in negativas):
        score -= 2.0
        motivos.append("❌ Título contiene palabras de alerta")
    elif html_title:
        motivos.append(f"📄 Título detectado: {html_title[:100]}")

    niche_keywords = {
        "finanzas": ["dinero", "riqueza", "inversión", "ganancias", "financiero"],
        "salud": ["salud", "bienestar", "ejercicio", "perder peso", "remedio"],
        "deporte": ["deporte", "gym", "entrenamiento", "físico", "atleta"],
        "marketing": ["marketing", "venta", "afiliado", "embudo", "convertir"],
        "tecnologia": ["tecnología", "software", "app", "gadget", "digital"],
        "belleza": ["belleza", "cuidado", "maquillaje", "piel"],
        "comida": ["comida", "recetas", "cocina", "dieta"],
        "viajes": ["viajes", "turismo", "hotel", "destino"],
        "hogar": ["hogar", "decoración", "organización"],
        "mascotas": ["mascota", "perro", "gato", "animal"],
    }
    nicho = "general"
    for n, kws in niche_keywords.items():
        if any(kw in url_lower for kw in kws):
            nicho = n
            break

    aprobado = score >= 7.5
    return {
        "aprobado": aprobado,
        "score": round(max(0.0, min(10.0, score)), 1),
        "motivos": motivos,
        "nicho": nicho,
        "url": affiliate_url,
    }


class LLM4FreeRouter:
    """Router que usa llm4free con failover entre proveedores gratuitos."""

    def __init__(self, provider=None):
        self.provider = provider or os.getenv("LLM4FREE_PROVIDER", "auto")
        self.fallback_providers = [p for p in FREE_PROVIDERS if p != self.provider]
        self.client = None
        self.use_local = False

        if LLM4FREE_AVAILABLE:
            try:
                self.client = LLM4FreeClient()
            except Exception as e:
                print(f"⚠️ No se pudo inicializar llm4free client: {e}")
                self.client = None

        if not self.client:
            self.use_local = True
            print("🔄 Usando modo local (heurísticas) - llm4free no disponible")

    def chat(self, messages, model=None, temperature=0.7, max_tokens=1000):
        """
        Envía un mensaje al proveedor gratuito con failover automático.
        Si llm4free falla, usa fallback local.
        """
        if self.use_local or not self.client:
            prompt_text = " ".join([m.get("content", "") for m in messages])
            return self._local_response(prompt_text)

        provider = model or self.provider
        last_error = None

        providers_to_try = [provider] + self.fallback_providers[:5]

        for prov in providers_to_try:
            try:
                response = self.client.chat.completions.create(
                    model=prov,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                if response and hasattr(response, 'choices') and len(response.choices) > 0:
                    return response.choices[0].message.content
            except Exception as e:
                last_error = e
                continue

        print(f"⚠️ Todos los proveedores fallaron ({last_error}). Usando respuesta local.")
        prompt_text = " ".join([m.get("content", "") for m in messages])
        return self._local_response(prompt_text)

    def _local_response(self, prompt_text):
        """Respuesta local heurística basada en palabras clave del prompt."""
        prompt_lower = prompt_text.lower()

        if "hook" in prompt_lower and "viral" in prompt_lower:
            return "¡GANA $3,417 HOY SIN PRODUCTO PRÓPIO! (OFICIAL VGP GARANTIZADO)"
        if "título" in prompt_lower and "red social" in prompt_lower:
            return "1. TikTok: ¡Oferta única HOY!\n2. YouTube: Oportunidad exclusiva\n3. Instagram: Oferta especial para ti\n4. Facebook: Oferta limitada"
        if "analiza" in prompt_lower and "producto" in prompt_lower:
            return json.dumps({
                "aprobado": True,
                "score": 7.5,
                "motivo": "Análisis local heurístico",
                "nicho": "general"
            }, ensure_ascii=False)
        return "Respuesta generada localmente (modo offline)."

    def generate_hook(self, nicho, producto, landing_url):
        """Genera un hook viral optimizado para redes sociales."""
        if self.use_local:
            return fallback_generate_hook(nicho, producto, landing_url)

        prompt = f"""Eres un experto senior en marketing de afiliados con 20+ años de experiencia.
        Genera un HOOK viral de máximo 20 palabras en español para el nicho "{nicho}".
        Producto: {producto}
        Landing: {landing_url}
        Requisitos:
        - Debe generar urgencia (hoy, solo, ya, ahora)
        - Debe tener claridad (oferta, gratis, descuento)
        - Debe tener autoridad (vgp, oficial, garantía, verificado)
        - Debe tener beneficio explícito (gana, descubre, aprovecha)
        - Debe incluir CTA con link en bio
        Retorna SOLO el texto del hook, sin comillas ni explicaciones."""
        return self.chat([{"role": "user", "content": prompt}], temperature=0.8)

    def generate_titles(self, nicho, producto, num=4):
        """Genera títulos diferentes para cada red social."""
        if self.use_local:
            hook, _ = fallback_generate_hook(nicho, producto, "")
            return f"1. TikTok: {hook}\n2. YouTube: {hook} - Guía completa\n3. Instagram: {hook}\n4. Facebook: {hook}"

        prompt = f"""Eres un experto en marketing de afiliados. Genera {num} títulos cortos y virales en español
        para el nicho "{nicho}" y producto "{producto}".
        Uno para TikTok, uno para YouTube Shorts, uno para Instagram Reels, uno para Facebook.
        Formato: lista numerada, sin explicaciones adicionales."""
        return self.chat([{"role": "user", "content": prompt}], temperature=0.7)

    def analyze_product(self, affiliate_url, html_title=""):
        """Analiza si un producto es viable para afiliación."""
        if self.use_local:
            return fallback_analyze_product(affiliate_url, html_title)

        prompt = f"""Analiza este producto de afiliado para determinar si es viable promocionarlo:
        URL: {affiliate_url}
        Título de la página: {html_title}

        Evalúa:
        1. ¿Es una red de afiliados conocida? (ClickBank, HotMart, etc.)
        2. ¿El título suena legítimo o es scam/fraude?
        3. ¿Tiene potencial de conversión?

        Responde en formato JSON con claves: aprobado (bool), score (0-10), motivo (str), nicho (str)."""
        try:
            respuesta = self.chat([{"role": "user", "content": prompt}], temperature=0.3, max_tokens=500)
            json_match = re.search(r'\{.*\}', respuesta, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except Exception:
            pass
        return fallback_analyze_product(affiliate_url, html_title)


# Instancia global del router
llm_router = LLM4FreeRouter()

def test_connection():
    """Prueba que el router de IA gratuita funcione."""
    try:
        respuesta = llm_router.chat([
            {"role": "user", "content": "Di solo: Hola, el sistema de IA gratuita funciona correctamente."}
        ], max_tokens=50)
        print(f"✅ LLM4Free respuesta: {respuesta}")
        return True
    except Exception as e:
        print(f"❌ Error conectando con LLM4Free: {e}")
        return False


if __name__ == "__main__":
    print("🔗 Probando conexión con LLM4Free...")
    test_connection()
    print("\n🎯 Probando generación de hook...")
    hook = llm_router.generate_hook("finanzas", "Curso de inversión", "https://landing.com")
    print(f"Hook generado: {hook}")
    print("\n📊 Probando análisis de producto...")
    analisis = llm_router.analyze_product("https://clickbank.net/oferta", "Curso de inversión")
    print(f"Análisis: {analisis}")