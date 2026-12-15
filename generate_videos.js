/**
 * ============================================================================
 * VGP GLOBAL ARCHITECTURE v138 ULTRA-ELITE BLINDADA MUNDIAL
 * generate_videos.js — BOTÓN 1 + BOTÓN 2 + BOTÓN 3 · Node.js + FFmpeg
 * ============================================================================
 *
 const SYSTEM_CORE = {
   VERSION: '2026.PRODUCTION.v138.ULTRA-ELITE-BLINDADA-MUNDIAL',
   SCORE_THRESHOLD: 7.5,  // Umbral óptimo para aprobaciones máximas
   UID_PREFIX: 'VGP_2026_',
   UID_PADDING: 3,
   HORA_PUNTA: 20,
   LANDING_PAGE_URL: 'https://g87200785-crypto.github.io/vgp-landing/index_v111_PRO.html',
   AFFILIATE_URL: process.env.AFFILIATE_URL || 'https://69383z6jy62sey9b8zon0htq6v.hop.clickbank.net',
   PLATFORMS: ['tiktok', 'youtube', 'instagram', 'facebook'],
   OUT_DIR: 'media/videos/generated',
   BASE_CLIP: process.env.BASE_CLIP || 'media/videos/base.mp4',
 };
 // Cargar configuración viral por red social (generada por boton1_agent.py)
 let CONFIG_VIRAL = {};
 try {
   const fs_cfg = require('fs');
   const path_cfg = require('path');
   const cfgPath = path_cfg.resolve('config_viral.json');
   if (fs_cfg.existsSync(cfgPath)) {
     CONFIG_VIRAL = JSON.parse(fs_cfg.readFileSync(cfgPath, 'utf8'));
     console.log(`📄 Config viral cargada: ${Object.keys(CONFIG_VIRAL).join(', ')}`);
   }
 } catch (e) {
   console.log('⚠️ No se pudo leer config_viral.json, usando valores por defecto');
 }
 let LANDING_URL = SYSTEM_CORE.LANDING_PAGE_URL;
 let UID_COUNTER = 0;
 function log(msg) {
   const ts = new Date().toLocaleString('es-ES', { timeZone: 'America/New_York' });
   console.log(`[${ts}] ${msg}`);
 }
 function telemetria(funcion, error) {
   const tsNY = new Date().toLocaleString('es-ES', { timeZone: 'America/New_York' });
   const lineaExacta = error.stack ? (error.stack.match(/:(\d+):\d+\)/) ? error.stack.match(/:(\d+):\d+\)/)[1] : 'N/A') : 'N/A';
   console.error(`❌ ERROR VGP v138 NODE\nFunción: ${funcion}\nError: ${error.message || String(error)}\nLínea: ${lineaExacta}\n⏰ ${tsNY}`);
 }
 function sanitize(str, max = 150) {
   if (!str) return '(vacío)';
   const s = String(str);
   return s.length > max ? s.substring(0, max) + '...' : s;
 }
 function generarUID() {
   UID_COUNTER++;
   return `${SYSTEM_CORE.UID_PREFIX}${String(UID_COUNTER).padStart(SYSTEM_CORE.UID_PADDING, '0')}`;
 }

 function scoreFiltroSharp(hook, cta, affiliateUrl) {
   const texto = `${hook} ${cta}`.toLowerCase();
   let score = 0.0;
   // Pilar 1: Claridad - ampliado
   if (['oferta', 'descuento', 'off', 'gratis', 'exclusivo', 'bonus', 'rebaño', 'ahorra', 'promoción', 'chollo', 'ganga', 'barato', 'económico'].some(w => texto.includes(w))) score += 2.0;
   // Pilar 2: Urgencia - ampliado
   if (['hoy', 'solo', 'ya', 'ahora', 'última', 'limitado', 'urgente', 'inmediato', 'rápido', 'rápida', 'quick', 'fast', 'ya no', 'últimas', 'quedan', 'quedan pocas', 'agotándose', 'fin de oferta'].some(w => texto.includes(w))) score += 2.0;
   // Pilar 3: Beneficio explícito - ampliado
   if (['compra', 'descubre', 'llévalo', 'aprovecha', 'gana', 'ganar', 'gane', 'resulta', 'funciona', 'eficaz', 'probado', 'comprobado', 'mejora', 'solución', 'soluciona', 'ahorra tiempo', 'ahorra dinero'].some(w => texto.includes(w))) score += 2.0;
   // Pilar 4: Prueba / autoridad - ampliado
   if (['verificado', 'vgp', 'oficial', 'garantía', 'reseña', 'review', 'testimonio', 'cliente', 'usuario', 'certificado', 'aprobado', 'recomendado', 'experto', 'especialista', 'profesional'].some(w => texto.includes(w))) score += 2.0;
   // Pilar 5: CTA claro con link - ampliado
   if (texto.includes('link') || texto.includes('bio') || texto.includes('comentario') || affiliateUrl || texto.includes('sitio web') || texto.includes('página') || texto.includes('visita')) score += 2.0;
   return Math.min(score, 10.0);
 }
 const NICHO_KEYWORDS = {
   finanzas: ['dinero', 'riqueza', 'inversión', 'beneficios', 'ganancias', 'éxito', 'financiero'],
   salud: ['salud', 'bienestar', 'ejercicio', 'perder peso', 'formula', 'remedio', 'vitaminas'],
   deporte: ['deporte', 'gym', 'entrenamiento', 'físico', 'atleta', 'rendimiento'],
   marketing: ['marketing', 'venta', 'afiliado', 'embudo', 'clic', 'convertir'],
   tecnologia: ['tecnología', 'software', 'app', 'gadget', 'internet', 'digital'],
   belleza: ['belleza', 'cuidado', 'maquillaje', 'piel', 'cuidado personal'],
   comida: ['comida', 'recetas', 'cocina', 'dieta', 'alimentación', 'sabor'],
   viajes: ['viajes', 'turismo', 'hotel', 'destino', 'aventura', 'mochila'],
   hogar: ['hogar', 'decoración', 'organización', 'mobiliario', 'DIY'],
   mascotas: ['mascota', 'perro', 'gato', 'animal', 'comida mascota', 'adiestramiento'],
 };
 function detectarNiche(affiliateUrl) {
   const urlLower = affiliateUrl.toLowerCase();
   for (const [niche, keywords] of Object.entries(NICHO_KEYWORDS)) {
     if (keywords.some(kw => urlLower.includes(kw))) return niche;
   }
   return 'general';
 }
 function obtenerTextosPorNicho(nicho) {
   const landing = SYSTEM_CORE.LANDING_PAGE_URL;
   const baseHook = 'Deje de trabajar 9-6 y gane $3,417 en 7 días (sin producto propio)';
   const baseCta = `Toque Link en bio y copie mi plantilla gratis — ${landing}`;
   const baseSub1 = 'El error #1 que le mantiene pobre';
   const baseSub2 = 'Mi máquina de ventas en piloto automático';
   const baseSub3 = 'Copie y pegue → resultados en 48 h';
   if (nicho === 'finanzas') {
     return { hook: '¡GANA $3,417 HOY SIN PRODUCTO PRÓPIO! (OFICIAL VGP GARANTIZADO)', cta: `Link en BIO — ${landing}`, sub1: 'El error #1 que le mantiene pobre', sub2: 'Máquina de ventas en piloto automático', sub3: 'Copie y pegue → 48 h' };
   }
   if (nicho === 'salud') {
     return { hook: '5 remedios naturales HOY para sentirte mejor (OFICIAL)', cta: `Plan gratis en BIO — ${landing}`, sub1: '3 suplementos que todo mundo habla', sub2: 'Rutina bienestar 7 días', sub3: 'Resultados en 48 h' };
   }
   if (nicho === 'deporte') {
     return { hook: 'Entrenamiento HOY sin ir al gimnasio (VERIFICADO)', cta: `Plan entrenamiento en BIO — ${landing}`, sub1: 'Ejercicios que el gym no dice', sub2: 'Rutina fuerza piloto', sub3: 'Resultados 48 h' };
   }
   return { hook: baseHook, cta: baseCta, sub1: baseSub1, sub2: baseSub2, sub3: baseSub3 };
 }
 function validarCerebro(affiliateUrl, hook, cta) {
   const score = scoreFiltroSharp(hook, cta, affiliateUrl);
   const pasa = score >= SYSTEM_CORE.SCORE_THRESHOLD;
   let nicho = 'general';
   let textos = obtenerTextosPorNicho('general');
   if (pasa) {
     nicho = detectarNiche(affiliateUrl);
     textos = obtenerTextosPorNicho(nicho);
   }
   return { pasa, score, nicho, textos };
 }

 const { execSync } = require('child_process');
 const path = require('path');
 const fs = require('fs');
 function runFFmpeg(args) {
   try {
     execSync(`ffmpeg ${args}`, { stdio: 'inherit' });
     return true;
   } catch (e) {
     telemetria('runFFmpeg', e);
     return false;
   }
 }
 function verificarCalidadVideo(videoPath) {
    try {
      const res = execSync(`ffprobe -v error -select_streams v:0 -show_entries stream=width,height,duration,codec_name -of csv=p=0 "${videoPath}"`, { encoding: 'utf8' });
      const parts = res.trim().split(',');
      if (parts.length < 4) return false;
      const width = parseInt(parts[0], 10);
      const height = parseInt(parts[1], 10);
      const duration = parseFloat(parts[2]);
      const codec = parts[3];
      if (width !== 1080 || height !== 1920) {
        log(`⚠️ Dimensiones incorrectas: ${width}x${height} (se esperaba 1080x1920)`);
        return false;
      }
      if (!duration || duration < 3) {
        log(`⚠️ Duración insuficiente: ${duration}s`);
        return false;
      }
      log(`✅ Calidad verificada: ${width}x${height}, ${duration}s, codec=${codec}`);
      return true;
    } catch (e) {
      telemetria('verificarCalidadVideo', e);
      return false;
    }
  }
  function generarVideoConOverlay(platform, hookText, ctaText, sub1, sub2, sub3, uid, audioFile) {
   const outDir = path.resolve(SYSTEM_CORE.OUT_DIR);
   if (!fs.existsSync(outDir)) fs.mkdirSync(outDir, { recursive: true });
   const timestamp = Date.now();
   const random = Math.floor(Math.random() * 10000);
   const outFile = path.join(outDir, `video_${platform}_${timestamp}_${random}_${uid}.mp4`);
   const esc = (s) => s.replace(/'/g, "'\\''");
   let vf = `scale=1080:1920,format=yuv420p`;
   vf += `,drawtext=enable='between(t,0.3,2.3)':text='${esc(hookText)}':fontsize=38:fontcolor=white:x=(w-tw)/2:y=100:box=1:boxcolor=black@0.6:boxborderw=12`;
   vf += `,drawtext=enable='gte(t,2)':text='${esc(ctaText)}':fontsize=36:fontcolor=#00FF88:x=(w-tw)/2:y=h-160:box=1:boxcolor=black@0.7:boxborderw=10`;
   vf += `,drawtext=enable='between(t,1.5,3.0)':text='${esc(sub1)}':fontsize=34:fontcolor=yellow:x=(w-tw)/2:y=(h-th)/2:box=1:boxcolor=black@0.8:boxborderw=8`;
   vf += `,drawtext=enable='between(t,3.0,4.5)':text='${esc(sub2)}':fontsize=34:fontcolor=yellow:x=(w-tw)/2:y=(h-th)/2:box=1:boxcolor=black@0.8:boxborderw=8`;
   vf += `,drawtext=enable='between(t,4.5,6.0)':text='${esc(sub3)}':fontsize=34:fontcolor=yellow:x=(w-tw)/2:y=(h-th)/2:box=1:boxcolor=black@0.8:boxborderw=8`;
   const cmd = `-y -i "${SYSTEM_CORE.BASE_CLIP}" -vf '${vf}' ${audioArg.includes('-map') ? '' : '-i "" '}${audioArg} "${outFile}" -loglevel error -stats`;
   log(`🎬 [${platform}] Generando video con overlays de alta conversión (UID: ${uid})...`);
   const ok = runFFmpeg(cmd);
   if (ok && fs.existsSync(outFile)) {
     log(`✅ ${platform} generado: ${outFile}`);
     return outFile;
   } else {
     log(`❌ Error generando ${platform}`);
     return null;
   }
 }
 function fabrica(affiliateUrl, baseClip, hook, cta) {
   const validacion = validarCerebro(affiliateUrl, hook, cta);
   if (!validacion.pasa) {
     log(`❌ SHARK score ${validacion.score} < 6.5. La fábrica no generará videos.`);
     return { ok: false, score: validacion.score, paths: {} };
   }
   log(`✅ SHARK score ${validacion.score} >= 7.5. Nicho detectado: ${validacion.nicho}`);
   const { nicho, textos } = validacion;
   const videoPaths = {};
   for (const platform of SYSTEM_CORE.PLATFORMS) {
     const uid = generarUID();
     const outFile = generarVideoConOverlay(platform, textos.hook, textos.cta, textos.sub1, textos.sub2, textos.sub3, uid);
     if (outFile) videoPaths[platform] = outFile;
   }
   const jsonPath = path.resolve('generated-video-paths.json');
   fs.writeFileSync(jsonPath, JSON.stringify(videoPaths, null, 2));
   log(`📄 Archivo generado: ${jsonPath}`);
   log(`🧠 Nicho aplicado: ${nicho}`);
   return { ok: true, score: validacion.score, nicho, paths: videoPaths };
 }


 function verificarHoraPunta() {
   const now = new Date();
   const nyTime = new Date(now.toLocaleString('en-US', { timeZone: 'America/New_York' }));
   const hora = nyTime.getHours();
   const esHoraPunta = hora === SYSTEM_CORE.HORA_PUNTA;
   log(`🕐 Hora actual EEUU (NY): ${hora}:00 — ¿Hora punta? ${esHoraPunta ? 'SÍ' : 'NO'}`);
   return esHoraPunta;
 }
 function publicarEnTodas(videoPaths, hookScore) {
   process.env.HOOK_SCORE = String(hookScore);
   process.env.MIN_HOOK_SCORE = String(SYSTEM_CORE.SCORE_THRESHOLD);
   process.env.TITLE = 'Oferta VGP — Link en bio';
   process.env.DESCRIPTION = `Publicado desde MarketingBot v138. ${LANDING_URL}`;
   process.env.YOUTUBE_TAGS = 'oferta,marketing,afiliado,viral';
   process.env.YOUTUBE_PRIVACY = 'public';
   const resultados = {};
   for (const platform of SYSTEM_CORE.PLATFORMS) {
     const videoPath = videoPaths[platform];
     if (!videoPath) {
       log(`⚠️ No hay video para ${platform}, saltando.`);
       resultados[platform] = false;
       continue;
     }
     log(`🚀 Publicando en ${platform.toUpperCase()} ...`);
     try {
       const result = execSync(`python publish_native.py ${platform} "${videoPath}"`, {
         cwd: path.resolve('.'),
         encoding: 'utf8',
         maxBuffer: 10 * 1024 * 1024,
       });
       log(result.toString());
       resultados[platform] = true;
       log(`✅ ${platform} publicado correctamente`);
     } catch (e) {
       telemetria(`publicar_${platform}`, e);
       resultados[platform] = false;
     }
   }
   return resultados;
 }
 function main() {
   const affiliateUrl = process.env.AFFILIATE_URL || SYSTEM_CORE.AFFILIATE_URL;
   const baseClip = SYSTEM_CORE.BASE_CLIP;
   const hookEnv = process.env.HOOK_TEXT || '';
   const ctaEnv = process.env.CTA_TEXT || '';
   const hook = hookEnv || 'Deje de trabajar 9-6 y gane $3,417 en 7 días (sin producto propio)';
   const cta = ctaEnv || `Toque Link en bio y copie mi plantilla gratis — ${LANDING_URL}`;
   log('=' .repeat(60));
   log('🤖 VGP v138 NODE — BOTÓN 1 CEREBRO + BOTÓN 2 FÁBRICA + BOTÓN 3 ARTILLERO');
   log('=' .repeat(60));
   log(`🔗 Link afiliado: ${affiliateUrl}`);
   log(`📹 Clip base: ${baseClip}`);
   log(`🎯 LANDING: ${LANDING_URL}`);
   log('-'.repeat(60));
   if (!fs.existsSync(baseClip)) {
     log(`❌ Clip base no encontrado: ${baseClip}`);
     log('💡 Coloca tu video en media/videos/base.mp4 o define BASE_CLIP');
     process.exit(1);
   }
   const validacion = validarCerebro(affiliateUrl, hook, cta);
   log(`🦈 SHARK score: ${validacion.score}/10 (umbral ${SYSTEM_CORE.SCORE_THRESHOLD})`);
   log(`🧠 Nicho: ${validacion.nicho}`);
   if (!validacion.pasa) {
     log('❌ SHARK no superó el umbral 6.5. Abortando generación.');
     log('💡 Mejora el hook añadiendo: urgencia (hoy/solo), autoridad (vgp/oficial), claridad (gratis/oferta)');
     process.exit(1);
   }
   const fabricResult = fabrica(affiliateUrl, baseClip, hook, cta);
   if (!fabricResult.ok) process.exit(1);
   const esHoraPunta = verificarHoraPunta();
   if (!esHoraPunta) {
     log('⚠️ No es hora punta (20:00 EEUU). Los videos están generados pero no se publicarán aún.');
     log('📄 Rutas guardadas en generated-video-paths.json');
     process.exit(0);
   }
   log('📤 Hora punta detectada. Publicando en todas las redes...');
   const resultados = publicarEnTodas(fabricResult.paths, validacion.score);
   log('=' .repeat(60));
   log('📊 RESUMEN FINAL VGP v138');
   log('=' .repeat(60));
   let allOk = true;
   for (const platform of SYSTEM_CORE.PLATFORMS) {
     const ok = resultados[platform] || false;
     if (!ok) allOk = false;
     log(`${platform.toUpperCase().padEnd(12)} -> ${ok ? '✅ PUBLICADO' : '❌ FALLÓ'}`);
   }
   log('-'.repeat(60));
   if (allOk) {
     log('🎉 ¡Todo publicado correctamente en las 4 plataformas!');
     process.exit(0);
   } else {
     log('⚠️ Algunas publicaciones fallaron. Revisa los logs.');
     process.exit(1);
   }
 }
 if (require.main === module) {
   main().catch((e) => { telemetria('main', e); process.exit(1); });
 }
 module.exports = {
   SYSTEM_CORE,
   scoreFiltroSharp,
   detectarNiche,
   obtenerTextosPorNicho,
   validarCerebro,
   fabrica,
   verificarHoraPunta,
   publicarEnTodas,
   generarUID,
 };

