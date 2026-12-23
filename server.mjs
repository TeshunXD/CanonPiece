// CanonPiece: serves the site and stores its videos on this computer's own drive. Needs only Node 20+.
//   node server.mjs            settings (environment): VIDEOS_DIR, STORAGE_LIMIT_GB, PORT
// It answers this computer and the home network only; requests from the internet are refused.
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { createReadStream, createWriteStream } from 'node:fs';
import { mkdir, readdir, rename, rm, stat, statfs } from 'node:fs/promises';
import { pipeline } from 'node:stream/promises';
import { fileURLToPath } from 'node:url';

const SITE = path.dirname(fileURLToPath(import.meta.url));
const VIDEOS = path.resolve(process.env.VIDEOS_DIR || path.join(SITE, 'videos'));
const PARTIAL = path.join(VIDEOS, '.uploading');
const LIMIT = (Number(process.env.STORAGE_LIMIT_GB) || 1000) * 1e9;
const PORT = Number(process.env.PORT) || 8080;
const SPARE = 1e9; // never fill the drive completely
const CHUNK = 64 * 1024 * 1024;

const TYPES = {
  html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', css: 'text/css; charset=utf-8', svg: 'image/svg+xml',
  webp: 'image/webp', woff2: 'font/woff2', jpg: 'image/jpeg', png: 'image/png', vtt: 'text/vtt; charset=utf-8', json: 'application/json',
  mp4: 'video/mp4', m4v: 'video/mp4', webm: 'video/webm', mov: 'video/quicktime', mkv: 'video/x-matroska',
  m3u8: 'application/vnd.apple.mpegurl', ts: 'video/mp2t', m4s: 'video/iso.segment', mp3: 'audio/mpeg', m4a: 'audio/mp4',
};
const MEDIA_TYPES = { ...TYPES, html: undefined, js: undefined, css: undefined, svg: undefined }; // uploads never run as pages
const extension = (name) => path.extname(name).slice(1).toLowerCase();

class Refuse extends Error {
  constructor(status, message) { super(message); this.status = status; }
}

// ---------- who may connect ----------
function homeAddress(ip = '') {
  ip = ip.replace(/^::ffff:/, '');
  return ip === '::1' || /^(127\.|10\.|192\.168\.|169\.254\.|172\.(1[6-9]|2\d|3[01])\.|f[cd][0-9a-f]{2}:|fe[89ab][0-9a-f]:)/i.test(ip);
}
function allowed(req) {
  let host;
  try { host = new URL(`http://${req.headers.host}`).hostname.replace(/^\[|\]$/g, ''); } catch { return false; }
  // Tunnels and proxies connect from this computer, but they add these headers or a public host name.
  if (req.headers['x-forwarded-for'] || req.headers.forwarded || req.headers['cf-connecting-ip']) return false;
  return homeAddress(req.socket.remoteAddress) && (homeAddress(host) || !host.includes('.') && !host.includes(':') || host.endsWith('.local'));
}

// ---------- files ----------
async function walk(dir, base = '') {
  const found = [];
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    if (entry.name.startsWith('.')) continue;
    const key = base + entry.name;
    if (entry.isDirectory()) found.push(...await walk(path.join(dir, entry.name), `${key}/`));
    else if (entry.isFile()) {
      const info = await stat(path.join(dir, entry.name));
      found.push({ key, size: info.size, uploaded: info.mtime });
    }
  }
  return found;
}
// Names must be safe on Windows, macOS and Linux, and must stay inside the videos folder.
function videoPath(key) {
  const bad = !key || key.length > 400 || key.split('/').some((part) => !part || part.length > 180 || /^[. ]|[. ]$|[\u0000-\u001f<>:"\\|?*]/.test(part)
    || /^(con|prn|aux|nul|com\d|lpt\d)(\.|$)/i.test(part));
  if (bad) throw new Refuse(400, 'That file name can’t be used. Rename it without \\ / : * ? " < > |');
  return path.join(VIDEOS, ...key.split('/'));
}
const sizeOf = async (file) => (await stat(file).catch(() => null))?.size;

async function usage() {
  const files = await walk(VIDEOS);
  let used = files.reduce((n, f) => n + f.size, 0);
  for (const name of await readdir(PARTIAL)) used += await sizeOf(path.join(PARTIAL, name)) || 0;
  const disk = await statfs(VIDEOS);
  const free = Math.max(0, disk.bavail * disk.bsize - SPARE);
  return { files, used, limit: LIMIT, left: Math.max(0, Math.min(LIMIT - used, free)), diskFree: free };
}

async function sendFile(req, res, file, { type, download, cache }) {
  const info = await stat(file).catch(() => null);
  if (!info?.isFile()) throw new Refuse(404, 'Not found');
  const etag = `"${info.size.toString(36)}-${Math.floor(info.mtimeMs).toString(36)}"`;
  const headers = { 'content-type': type || 'application/octet-stream', 'accept-ranges': 'bytes', etag, 'cache-control': cache || 'no-cache', 'x-content-type-options': 'nosniff' };
  if (download) headers['content-disposition'] = `attachment; filename*=UTF-8''${encodeURIComponent(path.basename(file)).replace(/['()*]/g, (c) => `%${c.charCodeAt(0).toString(16)}`)}`;
  if (req.headers['if-none-match'] === etag) { res.writeHead(304, headers).end(); return; }
  let start = 0;
  let end = info.size - 1;
  let status = 200;
  const range = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range || '');
  if (range && (range[1] || range[2]) && (!req.headers['if-range'] || req.headers['if-range'] === etag)) {
    start = range[1] ? Number(range[1]) : Math.max(0, info.size - Number(range[2]));
    if (range[1] && range[2]) end = Math.min(Number(range[2]), end);
    if (start > end) { res.writeHead(416, { 'content-range': `bytes */${info.size}` }).end(); return; }
    status = 206;
    headers['content-range'] = `bytes ${start}-${end}/${info.size}`;
  }
  headers['content-length'] = end - start + 1;
  res.writeHead(status, headers);
  if (req.method === 'HEAD' || !info.size) { res.end(); return; }
  await pipeline(createReadStream(file, { start, end }), res).catch(() => {}); // viewer seeked or closed the page
}

// ---------- storage API ----------
//   GET /api/files · DELETE /api/files?key=
//   /api/upload?key=&size=&stamp=   GET: bytes already here · PUT &offset=: add a chunk · POST: finish · DELETE: cancel
const busy = new Map(); // partial file -> bytes it still needs
async function api(req, res, url) {
  const json = (data) => res.writeHead(200, { 'content-type': 'application/json', 'cache-control': 'no-store' }).end(JSON.stringify(data));
  const q = url.searchParams;
  if (url.pathname === '/api/files' && req.method === 'GET') return json(await usage());
  const key = q.get('key') || '';
  const target = videoPath(key);
  if (url.pathname === '/api/files' && req.method === 'DELETE') {
    await rm(target);
    return json({ ok: true });
  }
  if (url.pathname !== '/api/upload') throw new Refuse(404, 'Not found');

  const size = Number(q.get('size'));
  const stamp = Number(q.get('stamp'));
  if (key.includes('/') || !Number.isSafeInteger(size) || size <= 0 || !Number.isSafeInteger(stamp)) throw new Refuse(400, 'That file is empty or can’t be uploaded.');
  // The same file (name, size, date) always maps to the same partial, so an upload can continue after a restart.
  const partial = path.join(PARTIAL, `${size}-${stamp}-${key}`);
  if (busy.has(partial)) throw new Refuse(423, 'That file is already uploading.');
  busy.set(partial, 0);
  try {
    const have = await sizeOf(partial) ?? 0;
    if (req.method === 'DELETE') {
      await rm(partial, { force: true });
      return json({ ok: true });
    }
    if (req.method === 'GET') {
      if (await sizeOf(target) !== undefined && !q.has('replace')) throw new Refuse(409, 'A file with that name already exists.');
      const others = [...busy.values()].reduce((a, b) => a + b, 0);
      if (size - have > (await usage()).left - others) throw new Refuse(413, 'Not enough space left for that file.');
      return json({ offset: have, chunk: CHUNK });
    }
    if (req.method === 'PUT') {
      const length = Number(req.headers['content-length']);
      if (Number(q.get('offset')) !== have) throw new Refuse(409, 'Upload out of step.');
      if (!(length > 0) || length > CHUNK || have + length > size) throw new Refuse(400, 'Bad upload chunk.');
      const others = [...busy.values()].reduce((a, b) => a + b, 0);
      if (length > (await usage()).left - others) throw new Refuse(413, 'Not enough space left for that file.');
      busy.set(partial, length);
      await pipeline(req, createWriteStream(partial, { flags: 'a' }));
      return json({ offset: have + length });
    }
    if (req.method === 'POST') {
      if (have !== size) throw new Refuse(409, 'The upload isn’t complete.');
      if (await sizeOf(target) !== undefined && !q.has('replace')) throw new Refuse(409, 'A file with that name already exists.');
      await rename(partial, target);
      return json({ key, size });
    }
    throw new Refuse(405, 'Not allowed');
  } finally {
    busy.delete(partial);
  }
}

// ---------- requests ----------
async function handle(req, res) {
  if (!allowed(req)) throw new Refuse(403, 'This site only works at home.');
  const url = new URL(req.url, `http://${req.headers.host}`);
  const read = req.method === 'GET' || req.method === 'HEAD';
  // Other websites open in the same browser can't change files here.
  if (!read && req.headers.origin !== url.origin) throw new Refuse(403, 'Forbidden');
  if (url.pathname.startsWith('/api/')) return api(req, res, url);
  if (!read) throw new Refuse(405, 'Not allowed');
  let name;
  try { name = decodeURIComponent(url.pathname); } catch { throw new Refuse(400, 'Bad address'); }
  if (name.startsWith('/media/')) {
    const file = videoPath(name.slice(7));
    return sendFile(req, res, file, { type: MEDIA_TYPES[extension(file)], download: url.searchParams.has('download') });
  }
  // Only the site's own pages, scripts, art and fonts; nothing else in this folder is served.
  if (name === '/') name = '/index.html';
  else if (/^\/[a-z]+$/.test(name)) name += '.html';
  if (!/^\/(?:(?:fonts|thumbs|previews)\/)?[a-z0-9-]+\.(?:html|js|css|svg|webp|woff2)$/.test(name)) throw new Refuse(404, 'Not found');
  return sendFile(req, res, path.join(SITE, name), { type: TYPES[extension(name)], cache: name.startsWith('/fonts/') ? 'max-age=31536000, immutable' : undefined });
}

await mkdir(PARTIAL, { recursive: true });
for (const name of await readdir(PARTIAL)) { // uploads abandoned for a week
  const file = path.join(PARTIAL, name);
  if ((await stat(file)).mtimeMs < Date.now() - 7 * 86400e3) await rm(file);
}
const server = http.createServer((req, res) => handle(req, res).catch((error) => {
  if (!error.status && error.code !== 'ECONNRESET' && error.code !== 'ERR_STREAM_PREMATURE_CLOSE' && error.code !== 'ENOENT') console.error(error);
  if (res.headersSent) { res.destroy(); return; }
  const status = error.status || (error.code === 'ENOENT' ? 404 : error.code === 'ENOSPC' ? 507 : 500);
  // Drop the connection when an upload body was refused unread.
  res.writeHead(status, { 'content-type': 'application/json', ...(req.method === 'PUT' && { connection: 'close' }) });
  res.end(JSON.stringify({ error: error.status ? error.message : status === 404 ? 'That file is gone.' : status === 507 ? 'The drive is full.' : 'Something went wrong on the server.' }));
}));
server.requestTimeout = 0; // big uploads over slow Wi-Fi
server.on('error', (error) => {
  console.error(error.code === 'EADDRINUSE' ? `Port ${PORT} is in use. CanonPiece may already be running.` : error);
  process.exit(1);
});
server.listen(PORT, async () => {
  const { used, left, diskFree } = await usage();
  const gb = (n) => `${(n / 1e9).toFixed(1)} GB`;
  console.log(`\nCanonPiece is running.\n\n  On this computer:  http://localhost:${PORT}`);
  for (const list of Object.values(os.networkInterfaces())) for (const a of list) if (a.family === 'IPv4' && !a.internal && homeAddress(a.address)) console.log(`  Phone, TV, tablet: http://${a.address}:${PORT}`);
  console.log(`\n  Videos folder:     ${VIDEOS}\n  Used ${gb(used)} of ${gb(LIMIT)}; room for ${gb(left)} more.`);
  if (used + diskFree < LIMIT) console.log(`  This drive is smaller than the limit. For the full ${gb(LIMIT)}, set VIDEOS_DIR to a bigger drive (see SETUP.txt).`);
  console.log('\nKeep this window open while you watch. Press Ctrl+C to stop.');
});
