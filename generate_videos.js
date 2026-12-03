/**
 * generate_videos.js - Genera 4 videos verticales 1080x1920 a partir de un clip base.
 *
 const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const baseClip = process.argv[2] || process.env.BASE_CLIP || '';
const affiliateUrl = process.argv[3] || process.env.AFFILIATE_URL || '';

if (!baseClip) {
  console.error('❌ Falta la ruta del clip base (primer argumento o variable BASE_CLIP)');
  process.exit(1);
}

function generatePlatformVideo(platform) {
  const outDir = path.resolve('media', 'videos', 'generated');
  if (!fs.existsSync(outDir)) fs.mkdirSync(outDir, { recursive: true });
  const outFile = path.join(outDir, 'video_' + platform + '_' + Date.now() + '_' + Math.floor(Math.random()*10000) + '.mp4');

  // Solo escala y formateo (sin drawtext para evitar problemas de fuentes)
  const vf = 'scale=1080:1920,format=yuv420p';

  const cmd = 'ffmpeg -y -i "' + baseClip + '" -vf "' + vf + '" -c:a copy "' + outFile + '"';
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
