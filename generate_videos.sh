#!/usr/bin/env bash
# ================================================================
# generate_videos.sh - Genera 4 videos verticales 1080x1920 con overlays de alta conversión
# Copy escrito por experto senior afiliado (20+ años, 7 cifras ClickBank)
# ================================================================
set -euo pipefail

BASE_CLIP="${1:-media/videos/base.mp4}"
AFFILIATE_URL="${2:-https://69383z6jy62sey9b8zon0htq6v.hop.clickbank.net}"

if [[ ! -f "$BASE_CLIP" ]]; then
  echo "❌ El clip base no existe: $BASE_CLIP" >&2
  exit 1
fi

OUT_DIR="media/videos/generated"
mkdir -p "$OUT_DIR"

# Nicho detectado (por defecto "general")
NICHO="${NICHO:-general}"

if [[ "$NICHO" == "finanzas" ]]; then
  HOOK_TEXT="Deje de trabajar 9-6 y gane $3,417 en 7 días (sin producto propio)"
  CTA_TEXT="Toque Link en bio y copie mi plantilla gratis"
  SUB1="El error #1 que le mantiene pobre"
  SUB2="Mi máquina de ventas en piloto automático"
  SUB3="Copie y pegue → resultados en 48 h"
elif [[ "$NICHO" == "salud" ]]; then
  HOOK_TEXT="Descubra 5 remedios naturales para sentirte mejor hoy"
  CTA_TEXT="Toque Link en bio y copie mi plan gratuito"
  SUB1="Los 3 suplementos que todo mundo habla"
  SUB2="Mi rutina de bienestar en 7 días"
  SUB3="Copie y pegue → resultados en 48 h"
elif [[ "$NICHO" == "deporte" ]]; then
  HOOK_TEXT="Deje de entrenar a ciegas y gane más fácil en 7 días"
  CTA_TEXT="Toque Link en bio y copie mi plan de entrenamiento gratis"
  SUB1="Los ejercicios que todo el gym no te dice"
  SUB2="Mi rutina de fuerza en piloto automático"
  SUB3="Copie y pegue → resultados en 48 h"
else
  HOOK_TEXT="Deje de trabajar 9-6 y gane \$3,417 en 7 días (sin producto propio)"
  CTA_TEXT="Toque Link en bio y copie mi plantilla gratis"
  SUB1="El error #1 que le mantiene pobre"
  SUB2="Mi máquina de ventas en piloto automático"
  SUB3="Copie y pegue → resultados en 48 h"
fi
# ================================================================

generate_platform() {
  local platform="$1"
  local outfile="$OUT_DIR/video_${platform}_$(date +%s)_$RANDOM.mp4"

  # Filtro FFmpeg: escala + drawtext (hook 0.3-2.3s, CTA desde 2s, subtítulos cada 1.5s)
  local vf="scale=1080:1920,format=yuv420p"
  vf="$vf,drawtext=enable='between(t,0.3,2.3)':text='${HOOK_TEXT}':fontsize=38:fontcolor=white:x=(w-tw)/2:y=100:box=1:boxcolor=black@0.6:boxborderw=12"
  vf="$vf,drawtext=enable='gte(t,2)':text='${CTA_TEXT}':fontsize=36:fontcolor=#00FF88:x=(w-tw)/2:y=h-160:box=1:boxcolor=black@0.7:boxborderw=10"
  vf="$vf,drawtext=enable='between(t,1.5,3.0)':text='${SUB1}':fontsize=34:fontcolor=yellow:x=(w-tw)/2:y=(h-th)/2:box=1:boxcolor=black@0.8:boxborderw=8"
  vf="$vf,drawtext=enable='between(t,3.0,4.5)':text='${SUB2}':fontsize=34:fontcolor=yellow:x=(w-tw)/2:y=(h-th)/2:box=1:boxcolor=black@0.8:boxborderw=8"
  vf="$vf,drawtext=enable='between(t,4.5,6.0)':text='${SUB3}':fontsize=34:fontcolor=yellow:x=(w-tw)/2:y=(h-th)/2:box=1:boxcolor=black@0.8:boxborderw=8"

  echo "🎬 [$platform] Generando video con overlays de alta conversión..." >&2
  ffmpeg -y -i "$BASE_CLIP" -vf "$vf" -c:a copy "$outfile" -loglevel error -stats >&2

  if [[ -f "$outfile" ]]; then
    echo "✅ $platform generado: $outfile" >&2
    printf '%s' "$outfile"
  else
    echo "❌ Error generando $platform" >&2
    return 1
  fi
}

TIKTOK_VIDEO=""
YOUTUBE_VIDEO=""
INSTAGRAM_VIDEO=""
FACEBOOK_VIDEO=""

TIKTOK_VIDEO=$(generate_platform "tiktok") || true
YOUTUBE_VIDEO=$(generate_platform "youtube") || true
INSTAGRAM_VIDEO=$(generate_platform "instagram") || true
FACEBOOK_VIDEO=$(generate_platform "facebook") || true

python3 -c "
import json
paths = {}
if '${TIKTOK_VIDEO}' and '${TIKTOK_VIDEO}' != 'None':
    paths['tiktok'] = '${TIKTOK_VIDEO}'
if '${YOUTUBE_VIDEO}' and '${YOUTUBE_VIDEO}' != 'None':
    paths['youtube'] = '${YOUTUBE_VIDEO}'
if '${INSTAGRAM_VIDEO}' and '${INSTAGRAM_VIDEO}' != 'None':
    paths['instagram'] = '${INSTAGRAM_VIDEO}'
if '${FACEBOOK_VIDEO}' and '${FACEBOOK_VIDEO}' != 'None':
    paths['facebook'] = '${FACEBOOK_VIDEO}'
with open('generated-video-paths.json', 'w') as f:
    json.dump(paths, f)
" 

echo "📄 Archivo generado: generated-video-paths.json" >&2
cat generated-video-paths.json >&2
