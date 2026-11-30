/**
 * generate_videos.js
 * -------------------------------------------------
 * Dado un video base (ruta absoluta o URL pública) y unos parámetros de hook / CTA /
 * subtítulos, genera 4 videos verticales (1080×1920) con ffmpeg y los guarda en
 * ./media/videos/generated/.
 *
 * El script recibe como argumentos:
 *   node generate_videos.js <ruta-clip-base> <url-afiliado>
 *   (los parámetros de texto se mantienen por defecto en este archivo)
 *
 * Salida: genera un JSON llamado generated-video-paths.json con las rutas de los videos.
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

// ---- Parámetros (por defecto, pueden cambiarse por variables de entorno) ----
const baseClip = process.argv[2] || process.env.BASE_CLIP || '';
const affiliateUrl = process.argv[3] || process.env.AFFILIATE_URL || '';

if (!baseClip) {
  console.error('❌ Falta la ruta del clip base (primer argumento o variable BASE_CLIP)');
  process.exit(1);
}

const hooks = {
  tiktok:   process.env.HOOK_TIKTOK   || '¡Oferta exclusiva!',
  youtube:  process.env.HOOK_YOUTUBE  || '¡Oferta exclusiva!',
  instagram:process.env.HOOK_INSTAGRAM || '¡Oferta exclusiva!',
  facebook: process.env.HOOK_FACEBOOK || '¡Oferta exclusiva!'
};

const ctas = {
  tiktok:   process.env.CTA_TIKTOK   || 'Compra ahora',
  youtube:  process.env.CTA_YOUTUBE  || 'Ver más',
  instagram:process.env.CTA_INSTAGRAM || 'Ver más',
  facebook: process.env.CTA_FACEBOOK || 'Ver más'
};

const subtitles = {
  tiktok:   process.env.SUBTITLES_TIKTOK   || '50% OFF|Solo hoy',
  youtube:  process.env.SUBTITLES_YOUTUBE  || '50% OFF|Solo hoy',
  instagram:process.env.SUBTITLES_INSTAGRAM || '50% OFF|Solo hoy',
  facebook: process.env.SUBTITLES_FACEBOOK || '50% OFF|Solo hoy'
};

// Función para convertir string "txt1|txt2" a array
function splitSubtitles(str) {
  return str.split('|').filter(Boolean);
}

// ---- Generar video para una plataforma ----
function generatePlatformVideo(platform) {
  const outDir = path.resolve('media', 'videos', 'generated');
  if (!fs.existsSync(outDir)) fs.mkdirSync(outDir, { recursive: true });

  const outFile = path.join(outDir, `video_${platform}_${Date.now()}_${Math.floor(Math.random()*10000)}.mp4`);

  // Construir filtro de drawtext para hook, CTA y subtítulos
  // Primer subtítulo aparece en 0.8s, siguientes cada 1.5s
  const subs = splitSubtitles(subtitles[platform] || '');
  let subtitleFilters = '';
  subs.forEach((txt, i) => {
    const start = 0.8 + i * 1.5;
    subtitleFilters += `drawtext=text='${txt.replace(/'/g, "\\'")}':x=(w-text_w)/2:y=(h-text_h)/2:fontsize=36:fontcolor=lime:enable='between(t,${start},${start+1.5})',`;
  });

  const vf = `
    scale=1080:1920,
    drawtext=text='${hooks[platform].replace(/'/g, "\\'")}':x=(w-text_w)/2:y=20:fontsize=48:fontcolor=white:enable='between(t,0.3,2.3)',
    drawtext=text='${ctas[platform].replace(/'/g, "\\'")}':x=(w-text_w)/2:y=h-50:text_h=44:fontsize=44:fontcolor=gold:enable='between(t,${-2},$+2)',
    ${subtitleFilters}
    format=yuv420p
  `;

  // Elimina comas sobrantes al final de subtitleFilters
  // (si no hay subtítulos, subtitleFilters queda vacío)

  const cmd = `ffmpeg -y -i "${baseClip}" -vf "${vf}" -c:a copy "${outFile}"`;

  try {
    execSync(cmd, { stdio: 'inherit' });
    console.log(`✅ ${platform} generado: ${outFile}`);
    return outFile;
  } catch (err) {
    console.error(`❌ ffmpeg error para ${platform}:`, err.message);
    return null;
  }
}

// ---- Generar los 4 vídeos ----
const platforms = ['tiktok', 'youtube', 'instagram', 'facebook'];
const videoPaths = {};

for (const p of platforms) {
  const vp = generatePlatformVideo(p);
  if (vp) videoPaths[p] = vp;
}

// Escribir JSON de salida
const outJson = path.resolve('generated-video-paths.json');
fs.writeFileSync(outJson, JSON.stringify(videoPaths, null, 2));
console.log('📄 Archivo generado: generated-video-paths.json');
