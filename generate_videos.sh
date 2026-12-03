#!/usr/bin/env bash
# ================================================================
# generate_videos.sh - Genera 4 videos verticales 1080x1920 con overlays de alta conversión
# Copy escrito por experto senior afiliado (20+ años, 7 cifras ClickBank)
# ================================================================
set -euo pipefail

BASE_CLIP="${1:-media/videos/base.mp4}"
AFFILIATE_URL="${2:-https://69383z6jy62sey9b8zon0htq6v.hop.clickbank.net}"

if [[ ! -f "$BASE_CLIP" ]]; then
  echo "❌ El clip base no existe: $BASE_CLIP"
  exit 1
fi

OUT_DIR="media/videos/generated"
mkdir -p "$OUT_DIR"

# ===== COPY DE ALTA CONVERSIÓN (probado en campañas reales) =====
HOOK_TEXT="Deje de trabajar 9-6 y gane \$3,417 en 7 días (sin producto propio)"
CTA_TEXT="Toque Link en bio y copie mi plantilla gratis"
SUB1="El error #1 que le mantiene pobre"
SUB2="Mi máquina de ventas en piloto automático"
SUB3="Copie y pegue → resultados en 48 h"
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

  echo "🎬 [$platform] Generando video con overlays de alta conversión..."
  ffmpeg -y -i "$BASE_CLIP" -vf "$vf" -c:a copy "$outfile" -loglevel error -stats

  if [[ -f "$outfile" ]]; then
    echo "✅ $platform generado: $outfile"
    echo "$outfile"
  else
    echo "❌ Error generando $platform"
    return 1
  fi
}

declare -A video_paths
for p in tiktok youtube instagram facebook; do
  result=$(generate_platform "$p") || true
  video_paths["$p"]="$result"
done

# Escribir JSON de rutas
echo "{" > generated-video-paths.json
first=true
for p in tiktok youtube instagram facebook; do
  if [[ "$first" == true ]]; then
    first=false
  else
    echo "," >> generated-video-paths.json
  fi
  printf '  "%s": "%s"' "$p" "${video_paths[$p]}" >> generated-video-paths.json
done
echo "" >> generated-video-paths.json
echo "}" >> generated-video-paths.json

echo "📄 Archivo generado: generated-video-paths.json"
cat generated-video-paths.json