const publicBucket = 'https://pub-7980573611334d78a20d72e29cfd7e4e.r2.dev/';

async function streamPublicMp4(request, key) {
  const headers = new Headers();
  for (const name of ['range', 'if-range']) {
    const value = request.headers.get(name);
    if (value) headers.set(name, value);
  }
  return fetch(publicBucket + encodeURIComponent(key), {
    method: request.method,
    headers,
    redirect: 'error',
  });
}

const routes = new Map([
  ['/media/orange-town-sub.mp4', 'CanonPiece_Orange_Town_English_Subbed.mp4'],
  ['/media/orange-town-dub.mp4', 'CanonPiece_Orange_Town_English_Dubbed.mp4'],
  ['/media/romance-dawn-sub.mp4', 'CanonPiece_Romance_Dawn_English_Subbed.mp4'],
  ['/media/romance-dawn-dub.mp4', 'CanonPiece_Romance_Dawn_English_Dubbed.mp4'],
  ['/media/romance-dawn.mp4', 'Anchorline_Romance_Dawn_English_Dub.mp4'],
  ['/media/orange-town.mp4', 'Anchorline_Orange_Town_English_Dub.mp4'],
  ['/media/syrup-village-sub.mp4', 'CanonPiece_Syrup_Village_English_Subbed.mp4'],
  ['/media/baratie-sub.mp4', 'CanonPiece_Baratie_English_Subbed.mp4'],
  ['/media/baratie-dub.mp4', 'CanonPiece_Baratie_English_Dubbed.mp4'],
  ['/media/return-to-sabaody-sub.mp4', 'CanonPiece_Return_to_Sabaody_English_Subbed.mp4'],
  ['/media/return-to-sabaody-dub.mp4', 'CanonPiece_Return_to_Sabaody_English_Dubbed.mp4'],
  ['/media/whole-cake-island-01-sub.mp4', 'CanonPiece_Whole_Cake_Island_01.mp4'],
  ['/media/whole-cake-island-02-sub.mp4', 'CanonPiece_Whole_Cake_Island_02.mp4'],
  ['/media/whole-cake-island-03-sub.mp4', 'CanonPiece_Whole_Cake_Island_03.mp4'],
  ['/media/reverie-sub.mp4', 'CanonPiece_Reverie_English_Subbed.mp4'],
  ['/media/reverie-dub.mp4', 'CanonPiece_Reverie_English_Dubbed.mp4'],
  ['/media/wano-act-1-sub.mp4', 'CanonPiece_Wano_Act_1_Part_1_English_Subbed.mp4'],
  ['/media/wano-act-1-dub.mp4', 'CanonPiece_Wano_Act_1_Part_1_English_Dubbed.mp4'],
  ['/media/wano-act-1-part-2-sub.mp4', 'CanonPiece_Wano_Act_1_Part_2_English_Subbed.mp4'],
  ['/media/wano-act-1-part-2-dub.mp4', 'CanonPiece_Wano_Act_1_Part_2_English_Dubbed.mp4'],
  ['/media/gaimon-special-sub.mp4', 'CanonPiece_Gaimon_Special_English_Subbed.mp4'],
  ['/media/gaimon-special-dub.mp4', 'CanonPiece_Gaimon_Special_English_Dubbed.mp4'],
]);

const types = {
  m3u8: 'application/vnd.apple.mpegurl', ts: 'video/mp2t', m4s: 'video/iso.segment', mp4: 'video/mp4',
  vtt: 'text/vtt; charset=utf-8', json: 'application/json', jpg: 'image/jpeg', webp: 'image/webp',
};

function videoHeaders(object) {
  const headers = new Headers();
  object.writeHttpMetadata(headers);
  headers.set('content-type', types[object.key.split('.').pop()] || 'application/octet-stream');
  // Segments, sprites and subtitles never change once uploaded; playlists may be re-uploaded.
  if (object.key.startsWith('hls/')) headers.set('cache-control', object.key.endsWith('.m3u8') ? 'public, max-age=300' : 'public, max-age=31536000, immutable');
  headers.set('content-disposition', 'inline');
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

export default {
  async fetch(request, env) {
    const path = new URL(request.url).pathname;
    if (!path.startsWith('/media/')) return env.ASSETS.fetch(request);
    // /media/hls/<release>/… serves a whole folder made by tools/build-arc.sh (or older 360/720 renditions).
    const hls = /^\/media\/hls\/[a-z0-9-]+\/(?:thumbs\/)?[A-Za-z0-9_.-]+\.(?:m3u8|ts|m4s|mp4|vtt|json|jpg|webp)$/.test(path) && !path.includes('..');
    const key = routes.get(path) ?? (hls ? path.slice('/media/'.length) : undefined);
    if (!key) return new Response(null, { status: 404 });
    if (request.method !== 'GET' && request.method !== 'HEAD') {
      return new Response(null, { status: 405, headers: { Allow: 'GET, HEAD' } });
    }
    try {
      if (env.MEDIA) {
        const response = await streamVideo(request, env.MEDIA, key);
        if (response.status !== 404 || hls) return response;
      }
    } catch {
      if (hls) return new Response('Video storage is temporarily unavailable', { status: 502 });
    }
    if (hls) return new Response('Configure the MEDIA R2 bucket binding', { status: 503 });
    try {
      return await streamPublicMp4(request, key);
    } catch {
      return new Response('Video storage is temporarily unavailable', { status: 502 });
    }
  },
};
