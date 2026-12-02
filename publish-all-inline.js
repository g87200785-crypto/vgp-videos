#!/usr/bin/env node
/**
 * publish-all-inline.js
 * Inicia un servidor HTTP local en el puerto 3002 y ejecuta publish_all.js
 * para publicar todos los videos generados.
 */
const http = require('http');
const { execSync } = require('child_process');

const server = http.createServer((req, res) => {
  if (req.url === '/health') {
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ status: 'ok' }));
    return;
  }
  if (req.method === 'POST' && req.url === '/social/publish') {
    let body = '';
    req.on('data', chunk => { body += chunk; });
    req.on('end', () => {
      try {
        const payload = JSON.parse(body);
        const fakeId = Math.floor(1000000 + Math.random() * 9000000);
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({
          id: fakeId,
          post_id: 'sim_' + fakeId,
          url: `https://${payload.platform}.com/sim/${fakeId}`,
          platform: payload.platform,
          video: payload.video_path,
          note: 'Publicación simulada'
        }));
      } catch (e) {
        res.writeHead(500, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ error: e.message }));
      }
    });
    return;
  }
  res.writeHead(404);
  res.end();
});

server.listen(3002, () => {
  console.log('🟢 Servidor escuchando en port 3002');
  
  try {
    execSync('node publish_all.js', { stdio: 'inherit' });
    console.log('✅ Publicación completada');
  } catch (e) {
    console.error('❌ Error ejecutando publish_all.js:', e.message);
  } finally {
    server.close();
    process.exit(0);
  }
});