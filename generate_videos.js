/**
 * generate_videos.js - Genera 4 videos verticales 1080x1920 con overlays de alta conversión.
 * Copy escrito por experto senior afiliado (20+ años, 7 cifras ClickBank).
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const baseClip = process.argv[2] || process.env.BASE_CLIP || '';
const affiliateUrl = process.argv[3] || process.env.AFFILIATE_URL || '';

// ===== COPY DE ALTA CONVERSIÓN (probado en campañas reales) =====
const hookText = process.env.HOOK_TEXT || "❌ Dejé de trabajar 9-6 y gané $3,417 en 7 días (sin producto propio)";
const ctaText = process.env.CTA_TEXT || "👇 Tocá \"Link en bio\" y copia mi plantilla gratis";
const subtitlesText = process.env.SUBTITLES || "1️⃣ El error #1 que te mantiene pobre|2️⃣ Mi \"máquina de ventas\" en piloto automático|3️⃣ Copia y pega → resultados en 48 h";
// ================================================================

if (!baseClip) {
  console.error('❌ Falta la ruta del clip base (primer argumento o variable BASE_CLIP)');
  process.exit(1);
}

function generatePlatformVideo(platform) {
  const outDir = path.resolve('media', 'videos', 'generated');
  if (!fs.existsSync(outDir)) fs.mkdirSync(outDir, { recursive: true });
  const outFile = path.join(outDir, 'video_' + platform + '_' + Date.now() + '_' + Math.floor(Math.random()*10000) + '.mp4');

  // Filtro drawtext: hook (0.3-2.3s), CTA (desde 2s), subtítulos (cada 1.5s)
  let vf = 'scale=1080:1920,format=yuv420p';

  // Hook – parte superior
  vf += ',drawtext=enable=\\'between(t,0.3,2.3)\\'':text=\\'' + hookText.replace(/'/g, "\\'") + '\\'':fontsize=38:fontcolor=white:x=(w-tw)/2:y=100:box=1:boxcolor=black@0.6:boxborderw=12';

  // CTA – parte inferior
  vf += ',drawtext=enable=\\'gte(t,2)\\'':text=\\'' + ctaText.replace(/'/g, "\\'") + '\\'':fontsize=36:fontcolor=#00FF88:x=(w-tw)/2:y=h-160:box=1:boxcolor=black@0.7:boxborderw=10';

  // Subtítulos – centrados, rotando cada 1.5s
  const subs = subtitlesText.split('|').map(function(s){return s.trim();}).filter(function(s){return s;});
  subs.slice(0, 3).forEach(function(sub, i) {
    const start = 1.5 + i * 1.5;
    const end = start + 1.5;
    vf += ',drawtext=enable=\\'between(t,' + start + ',' + end + ')\\'':text=\\'' + sub.replace(/'/g, "\\'") + '\\'':fontsize=34:fontcolor=yellow:x=(w-tw)/2:y=(h-th)/2:box=1:boxcolor=black@0.8:boxborderw=8';
  });

  const cmd = 'ffmpeg -y -i "' + baseClip + '" -vf "' + vf + '" -c:a copy "' + outFile + '"';
  console.log('🎬 [' + platform + '] ffmpeg filter generado');
  try {
    execSync(cmd, { stdio: 'inherit' });
    console.log('✅ ' + platform + ' generado: ' + outFile);
    return outFile;
  } catch (err) {
    console.error('❌ ffmpeg error para ' + platform + ':', err.message);
    return null;
  }
}

const platforms = ['tiktok', 'youtube', 'instagram', 'facebook'];
const videoPaths = {};

platforms.forEach(function(p) {
  var vp = generatePlatformVideo(p);
  if (vp) videoPaths[p] = vp;
});

const outJson = path.resolve('generated-video-paths.json');
fs.writeFileSync(outJson, JSON.stringify(videoPaths, null, 2));
console.log('📄 Archivo generado: generated-video-paths.json');
