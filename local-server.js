const http = require('http');

const PROXY_PORT = 3000;
const VIDEO_PORT = 3001;
const CAPCUT_PORT = 3002;

function sendJson(res, code, body) {
  const payload = JSON.stringify(body);
  res.writeHead(code, { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*', 'Content-Length': Buffer.byteLength(payload) });
  res.end(payload);
}

// Puerto 3000 – Proxy / health
const proxyServer = http.createServer((req, res) => {
  if (req.method === 'OPTIONS') { res.writeHead(204); res.end(); return; }
  if (req.url === '/health') return sendJson(res, 200, { status: 'ok' });
  sendJson(res, 404, { error: 'not found' });
});

// Puerto 3001 – Video (solo health)
const videoServer = http.createServer((req, res) => {
  if (req.method === 'OPTIONS') { res.writeHead(204); res.end(); return; }
  if (req.url === '/health') return sendJson(res, 200, { status: 'ok', service: 'video' });
  sendJson(res, 404, { error: 'not found' });
});

// Puerto 3002 – CapCut (health + social publish)
const capcutServer = http.createServer(async (req, res) => {
  if (req.method === 'OPTIONS') { res.writeHead(204); res.end(); return; }
  if (req.url === '/health') return sendJson(res, 200, { status: 'ok', service: 'capcut' });

  // Endpoint para publicación social - usado por publish_all.js
  if (req.method === 'POST' && req.url === '/social/publish') {
    let body = '';
    req.on('data', chunk => { body += chunk; });
    req.on('end', () => {
      try {
        const payload = JSON.parse(body);
        console.log(`📤 Publicando en ${payload.platform}: ${payload.video_path}`);
        
        // Simulación de publicación exitosa
        const fakeId = Math.floor(1000000 + Math.random() * 9000000);
        sendJson(res, 200, {
          id: fakeId,
          post_id: 'sim_' + fakeId,
          url: `https://${payload.platform}.com/sim/${fakeId}`,
          platform: payload.platform,
          video: payload.video_path,
          note: 'Publicación simulada (requiere tokens reales para publicación real)'
        });
      } catch (e) {
        sendJson(res, 500, { error: e.message });
      }
    });
    return;
  }

  sendJson(res, 404, { error: 'not found' });
});

proxyServer.listen(PROXY_PORT, () => console.log(`PROXY http://localhost:${PROXY_PORT}`));
videoServer.listen(VIDEO_PORT, () => console.log(`VIDEO http://localhost:${VIDEO_PORT}`));
capcutServer.listen(CAPCUT_PORT, () => console.log(`CAPCUT http://localhost:${CAPCUT_PORT}`));

console.log('Servidores locales iniciados');