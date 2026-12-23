// One file on purpose: dashboard uploads don't bundle imports.
// Everything here needs the SITE_PASSWORD login, and videos are only read through the private MEDIA binding.

const routes = new Map([
  ['/media/orange-town-sub.mp4', 'CanonPiece_Orange_Town_English_Subbed.mp4'],
  ['/media/romance-dawn-sub.mp4', 'CanonPiece_Romance_Dawn_English_Subbed.mp4'],
  ['/media/romance-dawn-dub.mp4', 'CanonPiece_Romance_Dawn_English_Dubbed.mp4'],
  ['/media/romance-dawn.mp4', 'Anchorline_Romance_Dawn_English_Dub.mp4'],
  ['/media/orange-town.mp4', 'Anchorline_Orange_Town_English_Dub.mp4'],
  ['/media/syrup-village-sub.mp4', 'CanonPiece_Syrup_Village_English_Subbed.mp4'],
  ['/media/baratie-sub.mp4', 'CanonPiece_Baratie_English_Subbed.mp4'],
  ['/media/return-to-sabaody-sub.mp4', 'CanonPiece_Return_to_Sabaody_English_Subbed.mp4'],
  ['/media/whole-cake-island-01-sub.mp4', 'CanonPiece_Whole_Cake_Island_01.mp4'],
  ['/media/gaimon-special-sub.mp4', 'Anchorline_Gaimon_Special_English_Subbed.mp4'],
]);

const types = {
  m3u8: 'application/vnd.apple.mpegurl', ts: 'video/mp2t', m4s: 'video/iso.segment', mp4: 'video/mp4',
  vtt: 'text/vtt; charset=utf-8', json: 'application/json', jpg: 'image/jpeg', webp: 'image/webp',
  webm: 'video/webm', mov: 'video/quicktime', mkv: 'video/x-matroska', mp3: 'audio/mpeg', m4a: 'audio/mp4', png: 'image/png',
};

function videoHeaders(object) {
  const headers = new Headers();
  object.writeHttpMetadata(headers);
  headers.set('content-type', types[object.key.split('.').pop().toLowerCase()] || 'application/octet-stream');
  // Segments, sprites and subtitles never change once uploaded; playlists may be re-uploaded.
  if (object.key.startsWith('hls/')) headers.set('cache-control', object.key.endsWith('.m3u8') ? 'private, max-age=300' : 'private, max-age=31536000, immutable');
  headers.set('content-disposition', 'inline');
  headers.set('x-content-type-options', 'nosniff');
  headers.set('accept-ranges', 'bytes');
  headers.set('content-length', String(object.size));
  headers.set('etag', object.httpEtag);
  headers.set('last-modified', object.uploaded.toUTCString());
  return headers;
}

function parseRange(value, size) {
  const match = /^bytes=(\d*)-(\d*)$/i.exec(value.trim());
  if (!match || (!match[1] && !match[2])) return undefined;
  const start = match[1] ? Number(match[1]) : Math.max(0, size - Number(match[2]));
  const end = match[1] && match[2] ? Math.min(Number(match[2]), size - 1) : size - 1;
  return start < size && end >= start ? { offset: start, length: end - start + 1 } : null;
}

async function streamVideo(request, bucket, key) {
  const rangeHeader = request.headers.get('range');
  const ifRange = request.headers.get('if-range');
  let range;
  if (rangeHeader || request.method === 'HEAD') {
    const metadata = await bucket.head(key);
    if (!metadata) return new Response(null, { status: 404 });
    const headers = videoHeaders(metadata);
    if (request.method === 'HEAD') return new Response(null, { headers });
    if (!ifRange || ifRange === metadata.httpEtag || ifRange === headers.get('last-modified')) {
      range = parseRange(rangeHeader, metadata.size);
      if (range === null) {
        return new Response(null, {
          status: 416,
          headers: { 'accept-ranges': 'bytes', 'content-range': `bytes */${metadata.size}` },
        });
      }
    }
  }
  const object = await bucket.get(key, range ? { range } : undefined);
  if (!object) return new Response(null, { status: 404 });
  const headers = videoHeaders(object);
  if (!range) return new Response(object.body, { headers });
  const offset = object.range?.offset ?? range.offset;
  const length = object.range?.length ?? Math.min(range.length, object.size - offset);
  headers.set('content-length', String(length));
  headers.set('content-range', `bytes ${offset}-${offset + length - 1}/${object.size}`);
  return new Response(object.body, { status: 206, headers });
}

async function media(request, env, url) {
  const path = url.pathname;
  // /media/hls/<release>/… serves a whole folder made by tools/build-arc.sh (or older 360/720 renditions).
  const hls = /^\/media\/hls\/[a-z0-9-]+\/(?:thumbs\/)?[A-Za-z0-9_.-]+\.(?:m3u8|ts|m4s|mp4|vtt|json|jpg|webp)$/.test(path) && !path.includes('..');
  let key = routes.get(path) ?? (hls ? path.slice('/media/'.length) : undefined);
  // /media/file/<name> serves any file in the bucket (storage page, catalog.js).
  if (path.startsWith('/media/file/')) {
    try { key = decodeURIComponent(path.slice('/media/file/'.length)); } catch { key = undefined; }
  }
  if (!key) return new Response(null, { status: 404 });
  if (request.method !== 'GET' && request.method !== 'HEAD') {
    return new Response(null, { status: 405, headers: { Allow: 'GET, HEAD' } });
  }
  if (!env.MEDIA) return new Response('Configure the MEDIA R2 bucket binding', { status: 503 });
  try {
    const response = await streamVideo(request, env.MEDIA, key);
    if (url.searchParams.has('download')) {
      response.headers.set('content-disposition', `attachment; filename*=UTF-8''${encodeURIComponent(key.split('/').pop()).replace(/['()*]/g, (c) => '%' + c.charCodeAt(0).toString(16))}`);
    }
    return response;
  } catch {
    return new Response('Video storage is temporarily unavailable', { status: 502 });
  }
}

// ---------- login ----------
// One-password login. The cookie holds an expiry time signed with the password.
const DAYS = 30;
const text = new TextEncoder();
const cookie = (value, age) => `__Host-session=${value}; Path=/; Max-Age=${age}; HttpOnly; Secure; SameSite=Lax`;
const hmacKey = (env) => crypto.subtle.importKey('raw', text.encode(env.SITE_PASSWORD), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign', 'verify']);

async function signedIn(request, env) {
  const match = /(?:^|;\s*)__Host-session=(\d+)\.([0-9a-f]{64})(?:;|$)/.exec(request.headers.get('cookie') || '');
  if (!match || Number(match[1]) < Date.now()) return false;
  const signature = Uint8Array.from(match[2].match(/../g), (h) => parseInt(h, 16));
  return crypto.subtle.verify('HMAC', await hmacKey(env), signature, text.encode(`session:${match[1]}`));
}

async function samePassword(given, env) {
  const key = await hmacKey(env);
  const expected = await crypto.subtle.sign('HMAC', key, text.encode(env.SITE_PASSWORD));
  return crypto.subtle.verify('HMAC', key, expected, text.encode(given));
}

function page(body, status) {
  return new Response(`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Sign in</title>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0b0e12;color:#ece6d8;font:17px/1.5 system-ui,sans-serif}main{width:min(340px,calc(100vw - 40px))}h1{font-size:26px;margin:0 0 20px}label{display:block;margin-bottom:6px}input,button{box-sizing:border-box;width:100%;min-height:48px;border-radius:4px;font:inherit}input{padding:0 12px;background:#12161c;color:inherit;border:1px solid #4a5460}button{margin-top:14px;border:0;background:#c93a27;color:#fff;font-weight:700;cursor:pointer}:focus-visible{outline:3px solid #e9c46a;outline-offset:2px}.error{color:#ff8a75}</style><main>${body}</main></html>`, {
    status, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-frame-options': 'DENY' },
  });
}

const setupPage = () => page('<h1>Almost ready</h1><p>Add a secret named SITE_PASSWORD (12 characters or more) in Cloudflare, then redeploy.</p>', 503);

const form = (error = '') => `<h1>Sign in</h1><form method="post"><label for="p">Password</label><input id="p" name="password" type="password" autocomplete="current-password" required autofocus>${error && `<p class="error" role="alert">${error}</p>`}<button>Sign in</button></form>`;

async function login(request, env, url) {
  if (request.method !== 'POST') return page(form(), 200);
  const given = (await request.formData()).get('password');
  if (typeof given !== 'string' || !(await samePassword(given, env))) return page(form('That password isn’t right. Try again.'), 401);
  // Only ever return to a page on this site.
  let next = new URL('/', url);
  try {
    const wanted = new URL(url.searchParams.get('next') || '/', url);
    if (wanted.origin === url.origin) next = wanted;
  } catch { /* keep home */ }
  const expires = Date.now() + DAYS * 86400e3;
  const signature = new Uint8Array(await crypto.subtle.sign('HMAC', await hmacKey(env), text.encode(`session:${expires}`)));
  const hex = [...signature].map((b) => b.toString(16).padStart(2, '0')).join('');
  return new Response(null, { status: 303, headers: { location: next.href, 'set-cookie': cookie(`${expires}.${hex}`, DAYS * 86400) } });
}

function logout(request) {
  if (request.method !== 'POST') return new Response(null, { status: 405, headers: { Allow: 'POST' } });
  return new Response(null, { status: 303, headers: { location: '/login', 'set-cookie': cookie('', 0) } });
}

// ---------- storage ----------
// File storage API over the MEDIA bucket. _worker.js has already checked the login and request origin.
//   GET /api/files · DELETE /api/files?key=
//   POST /api/upload?key=&size=[&replace=1] · PUT …?key=&id=&part=n · PATCH …?key=&id= (finish) · DELETE …?key=&id= (cancel)
const json = (data, status = 200) => Response.json(data, { status, headers: { 'cache-control': 'no-store' } });
const fail = (error, status) => json({ error }, status);
const PART_SIZE = 32 * 1024 * 1024; // under Cloudflare's 100 MB request limit

async function listAll(bucket) {
  const files = [];
  let cursor;
  do {
    const page = await bucket.list({ cursor });
    for (const o of page.objects) files.push({ key: o.key, size: o.size, uploaded: o.uploaded });
    cursor = page.truncated ? page.cursor : undefined;
  } while (cursor);
  return files;
}

async function api(request, env, url) {
  const bucket = env.MEDIA;
  if (!bucket) return fail('Connect the R2 bucket: add the MEDIA binding in Cloudflare.', 503);
  const limit = (Number(env.STORAGE_LIMIT_GB) || 1000) * 1e9;
  const query = url.searchParams;
  const key = query.get('key') || '';
  const action = `${request.method} ${url.pathname}`;
  try {
    if (action === 'GET /api/files') {
      const files = await listAll(bucket);
      return json({ files, used: files.reduce((n, f) => n + f.size, 0), limit });
    }
    if (!key || key.startsWith('/') || new TextEncoder().encode(key).length > 1024 || /[\u0000-\u001f\u007f]/.test(key)) return fail('That file name can’t be used.', 400);
    if (action === 'DELETE /api/files') {
      await bucket.delete(key);
      return json({ ok: true });
    }
    if (url.pathname !== '/api/upload') return fail('Not found', 404);

    if (request.method === 'POST') {
      const size = Number(query.get('size'));
      if (!Number.isSafeInteger(size) || size <= 0) return fail('That file is empty.', 400);
      if (size > PART_SIZE * 10000) return fail('That file is too large (320 GB is the most for one file).', 413);
      const files = await listAll(bucket);
      const old = files.find((f) => f.key === key);
      if (old && !query.has('replace')) return fail('A file with that name already exists.', 409);
      const used = files.reduce((n, f) => n + f.size, 0) - (old?.size || 0);
      if (used + size > limit) return fail('Not enough space left for that file.', 413);
      const upload = await bucket.createMultipartUpload(key);
      return json({ id: upload.uploadId, partSize: PART_SIZE });
    }
    const id = query.get('id');
    if (!id) return fail('Missing upload id', 400);
    const upload = bucket.resumeMultipartUpload(key, id);
    if (request.method === 'PUT') {
      const part = Number(query.get('part'));
      const length = Number(request.headers.get('content-length'));
      if (!Number.isInteger(part) || part < 1 || part > 10000 || !request.body || length > PART_SIZE) return fail('Bad upload part', 400);
      return json(await upload.uploadPart(part, request.body));
    }
    if (request.method === 'PATCH') {
      const object = await upload.complete((await request.json()).parts);
      return json({ key: object.key, size: object.size });
    }
    if (request.method === 'DELETE') {
      await upload.abort();
      return json({ ok: true });
    }
    return fail('Not found', 404);
  } catch (error) {
    console.error(error);
    return fail('Storage didn’t respond. Try again.', 502);
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    // No password configured: stay closed instead of open.
    if (!env.SITE_PASSWORD || env.SITE_PASSWORD.length < 12) return setupPage();
    // Other sites can't send changes using this browser's login.
    if (!['GET', 'HEAD'].includes(request.method) && request.headers.get('origin') !== url.origin) {
      return new Response('Forbidden', { status: 403 });
    }
    if (url.pathname === '/login') return login(request, env, url);
    if (!(await signedIn(request, env))) {
      if (/^\/(api|media)\//.test(url.pathname)) return new Response('Sign in first', { status: 401 });
      return Response.redirect(`${url.origin}/login?next=${encodeURIComponent(url.pathname + url.search)}`, 302);
    }
    if (url.pathname === '/logout') return logout(request);
    if (url.pathname.startsWith('/api/')) return api(request, env, url);
    if (url.pathname.startsWith('/media/')) return media(request, env, url);
    return env.ASSETS.fetch(request);
  },
};
