#!/usr/bin/env bash
# ================================================================
# generate_videos.sh - Genera 4 videos verticales 1080x1920 con overlays
# FIX ROBUSTO: Error handling to prevent "run failed" en GitHub Actions
# ================================================================
set -uo pipefail  # Removido -e: permite recuperación en lugar de fallar inmediato

# Verificar que base_clip.mp4 exista antes de continuar
if [[ ! -f "$BASE_CLIP" ]]; then
  echo "❌ Error: El clip base no existe en: $BASE_CLIP" >&2
  echo "📁 Archivos disponibles:" >&2
  ls -la media/videos/ >&2
  exit 1
fi

echo "✅ Clip base verificado: $BASE_CLIP" >&2

# Escapar caracteres especiales para FFmpeg
HOOK_ESCAPED=$(echo "$HOOK_TEXT" | sed 's/\[[[\]][/g; s/[]]/]/g; s/&/\&/g')
CTA_ESCAPED=$(echo "$CTA_TEXT" | sed 's/\[[[\]][/g; s/[]]/]/g; s/&/\&/g')
SUB1_ESCAPED=$(echo "$SUB1" | sed 's/\[[[\]][/g; s/[]]/]/g; s/&/\&/g')
SUB2_ESCAPED=$(echo "$SUB2" | sed 's/\[[[\]][/g; s/[]]/]/g; s/&/\&/g')
SUB3_ESCAPED=$(echo "$SUB3" | sed 's/\[[[\]][/g; s/[]]/]/g; s/&/\&/g')

# Nicho detectado (por defecto "general")
NICHO="general"

# Generar video para una plataforma con manejo de errores
generate_platform() {
    local platform="$1"
    local outfile="$OUT_DIR/video_${platform}_$(date +%s)_$RANDOM.mp4"
    local success=0

    # Verificar que FFmpeg esté disponible
    if ! command -v ffmpeg &> /dev/null; then
      echo "❌ Error: FFmpeg no encontrado" >&2
      success=1
    fi

    if [[ $success -eq 0 ]]; then
      # Filtro FFmpeg con variables escapadas
      local vf="scale=1080:1920,format=yuv420p"
      vf="$vf,drawtext=enable='between(t,0.3,2.3)':text='$HOOK_ESCAPED':fontsize=38:fontcolor=white:x=(w-tw)/2:y=100:box=1:boxcolor=black@0.6:boxborderw=12"
      vf="$vf,drawtext=enable='gte(t,2)':text='$CTA_ESCAPED':fontsize=36:fontcolor=#00FF88:x=(w-tw)/2:y=h-160:box=1:boxcolor=black@0.7:boxborderw=10"
      vf="$vf,drawtext=enable='between(t,1.5,3.0)':text='$SUB1_ESCAPED':fontsize=34:fontcolor=yellow:x=(w-tw)/2:y=(h-th)/2:box=1:boxcolor=black@0.8:boxborderw=8"
      vf="$vf,drawtext=enable='between(t,3.0,4.5)':text='$SUB2_ESCAPED':fontsize=34:fontcolor=yellow:x=(w-tw)/2:y=(h-th)/2:box=1:boxcolor=black@0.8:boxborderw=8"
      vf="$vf,drawtext=enable='between(t,4.5,6.0)':text='$SUB3_ESCAPED':fontsize=34:fontcolor=yellow:x=(w-tw)/2:y=(h-th)/2:box=1:boxcolor=black@0.8:boxborderw=8"

      echo "🎬 [$platform] Generando video con overlays de alta conversión..." >&2
      if ffmpeg -y -i "$BASE_CLIP" -vf "$vf" -c:a copy "$outfile" -loglevel error -stats >&2; then
        if [[ -f "$outfile" ]]; then
          echo "✅ $platform generado: $outfile" >&2
          printf '%s' "$outfile"
        else
          echo "❌ $platform: video no creado" >&2
          success=1
        fi
      else
        echo "❌ $platform: FFmpeg error" >&2
        success=1
      fi
    fi

    if [[ $success -eq 1 ]]; then
      echo "None"
    fi
}

# Generar videos para todas las plataformas (error en uno no detiene los demás)
TIKTOK_VIDEO="$(generate_platform "tiktok")" || true
YOUTUBE_VIDEO="$(generate_platform "youtube")" || true
INSTAGRAM_VIDEO="$(generate_platform "instagram")" || true
FACEBOOK_VIDEO="$(generate_platform "facebook")" || true

# Guardar rutas de videos generados
echo "{" > generated-video-paths.json
first=true
[[ "$TIKTOK_VIDEO" != "None" ]] && { echo -n '"tiktok":"'$TIKTOK_VIDEO'"' >&2; first=false; }
[[ "$YOUTUBE_VIDEO" != "None" ]] && { if ! $first; then echo -n, >> generated-video-paths.json; fi; echo -n '"youtube":"'$YOUTUBE_VIDEO'"' >&2; first=false; }
[[ "$INSTAGRAM_VIDEO" != "None" ]] && { if ! $first; then echo -n, >> generated-video-paths.json; fi; echo -n '"instagram":"'$INSTAGRAM_VIDEO'"' >&2; first=false; }
[[ "$FACEBOOK_VIDEO" != "None" ]] && { if ! $first; then echo -n, >> generated-video-paths.json; fi; echo -n '"facebook":"'$FACEBOOK_VIDEO'"' >&2; first=false; }
echo "}" >&2
