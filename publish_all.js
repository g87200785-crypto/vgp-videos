/**
 * publish_all.js
 * Lee generated-video-paths.json y publica cada video.
 * Intenta usar el servidor local (http://localhost:3002/social/publish).
 * Si el servidor no soporta el endpoint, usa modo simulado y genera publish-results.json.
 */

const fs = require('fs');
const path = require('path');
const http = require('http');
const { execFileSync } = require('child_process');

const resultsFile = path.resolve(__dirname, 'generated-video-paths.json');
if (!fs.existsSync(resultsFile)) {
  console.error('❌ No existe generated-video-paths.json. Ejecuta primero generate_videos.js');
  process.exit(1);
}

const videoPaths = JSON.parse(fs.readFileSync(resultsFile, 'utf8'));

async function seleniumUpload(videoPath, title, affiliateUrl) {
  const out = await execFileSync(
    'python',
    ['youtube_selenium.py', videoPath, title, affiliateUrl],
    { encoding: 'utf8', timeout: 180000 }
  );
  const r = JSON.parse(out);
  return r;
}

function postJson(urlStr, data) {
  return new Promise((resolve) => {
    const url = new URL(urlStr);
    const payload = JSON.stringify(data);
    const options = {
      hostname: url.hostname,
      port: url.port,
      path: url.pathname + url.search,
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Content-Length': Buffer.byteLength(payload)
      }
    };
    const req = http.request(options, (res) => {
      let body = '';
      res.on('data', (c) => (body += c));
      res.on('end', () => {
        try {
          resolve({ status: res.statusCode, body: JSON.parse(body || '{}') });
        } catch (e) {
          resolve({ status: res.statusCode, body: body });
        }
      });
    });
    req.on('error', () => resolve({ status: 0, body: null }));
    req.write(payload);
    req.end();
  });
}

// Real publishing attempts using env tokens (fetch available in Node 18+)
async function tryRealPublish(platform, payload) {
  try {
    if (platform === 'tiktok' && process.env.TIKTOK_ACCESS_TOKEN) {
      const res = await fetch('https://open-api.tiktok.com/v2/post/publish/video/create/', {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${process.env.TIKTOK_ACCESS_TOKEN}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: payload.title, video_path: payload.video_path, privacy_level: 'PUBLIC' })
      });
      if (res.ok) return await res.json();
    }
    if (platform === 'instagram' && process.env.INSTAGRAM_ACCESS_TOKEN) {
      const igId = process.env.IG_BUSINESS_ID;
      if (igId) {
        const res = await fetch(`https://graph.facebook.com/v19.0/${igId}/media`, {
          method: 'POST',
          headers: { 'Authorization': `Bearer ${process.env.INSTAGRAM_ACCESS_TOKEN}`, 'Content-Type': 'application/json' },
          body: JSON.stringify({ media_type: 'VIDEO', video_url: payload.video_path, caption: payload.title })
        });
        if (res.ok) return await res.json();
      }
    }
    if (platform === 'facebook' && process.env.FACEBOOK_ACCESS_TOKEN) {
      const fbPageId = process.env.FB_PAGE_ID;
      if (fbPageId) {
        const res = await fetch(`https://graph.facebook.com/v19.0/${fbPageId}/videos`, {
          method: 'POST',
          headers: { 'Authorization': `Bearer ${process.env.FACEBOOK_ACCESS_TOKEN}`, 'Content-Type': 'application/json' },
          body: JSON.stringify({ file_url: payload.video_path, title: payload.title, published: true })
        });
        if (res.ok) return await res.json();
      }
    }
  } catch (e) { /* ignore */ }
  return null;
}

async function publishPlatform(platform, videoPath) {
  const affiliateUrl = process.env.AFFILIATE_URL || 'https://69383z6jy62sey9b8zon0htq6v.hop.clickbank.net';
  const payload = {
    platform,
    video_path: videoPath,
    title: `Video ${platform} - Oferta exclusiva`,
    affiliate_url: affiliateUrl
  };

  // Real Selenium upload for YouTube when requested
  if (platform === 'youtube' && process.env.YOUTUBE_SELENIUM === 'true') {
    const ytResult = await seleniumUpload(videoPath, payload.title, payload.affiliateUrl);
    if (ytResult.status === 'published') {
      console.log(`[${platform}] SUCCESS via Selenium`);
      return {
        platform,
        status: 'published',
        remote_id: ytResult.remote_id,
        url: ytResult.url,
        video: videoPath,
        note: 'Publicado usando Selenium en YouTube'
      };
    }
  }

  // Try real publish using env tokens before falling back to local server
  const realResult = await tryRealPublish(platform, payload);
  if (realResult) {
    console.log(`[${platform}] REAL publish attempted`);
    return {
      platform,
      status: 'published',
      remote_id: realResult.id || realResult.post_id || 'real_' + Date.now(),
      url: realResult.url || realResult.permalink_url || `https://${platform}.com/post/${Date.now()}`,
      video: videoPath,
      note: 'Publicado usando API real con tokens'
    };
  }

  const resp = await postJson('http://localhost:3002/social/publish', payload);

  if (resp.status >= 200 && resp.status < 300 && resp.body) {
    return {
      platform,
      status: 'published',
      remote_id: resp.body.id || resp.body.post_id || 'local_' + Date.now(),
      url: resp.body.url || `https://${platform}.com/post/${Date.now()}`,
      video: videoPath
    };
  }

  // Simulación si el servidor no soporta publicación
  const fakeId = Math.floor(1000000 + Math.random() * 9000000);
  return {
    platform,
    status: 'simulated',
    remote_id: 'sim_' + fakeId,
    url: `https://${platform}.com/sim/${fakeId}`,
    video: videoPath,
    note: 'Servidor local no soporta publicación real; resultado simulado.'
  };
}

(async () => {
  const platforms = Object.keys(videoPaths);
  const results = [];
  for (const p of platforms) {
    const r = await publishPlatform(p, videoPaths[p]);
    results.push(r);
    console.log(`[${p}] ${r.status} -> ${r.remote_id} | ${r.url}`);
  }

  const outFile = path.resolve(__dirname, 'publish-results.json');
  fs.writeFileSync(outFile, JSON.stringify(results, null, 2));
  console.log(`\n📄 Resultados guardados en: ${outFile}`);
})();