const $ = (id) => document.getElementById(id);
let files = [];
let queue = Promise.resolve();
let active = 0;

const size = (n) => {
  if (n < 1000) return `${n} B`;
  const units = ['KB', 'MB', 'GB', 'TB'];
  let i = -1;
  do { n /= 1000; i += 1; } while (n >= 999.95 && i < units.length - 1);
  return `${n.toFixed(n < 10 && i > 0 ? 1 : 0)} ${units[i]}`;
};
const el = (tag, props = {}, ...kids) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...kids);
  return node;
};
const say = (message) => { $('notice').textContent = message; };
const uploadURL = (params) => `/api/upload?${new URLSearchParams(params)}`;

async function call(url, options) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw Object.assign(new Error(data.error || 'Something went wrong. Try again.'), { status: response.status });
  return data;
}

function draw() {
  const find = $('search').value.trim().toLowerCase();
  const shown = files.filter((f) => f.key.toLowerCase().includes(find));
  $('files').replaceChildren(...shown.map((f) => {
    const url = `/media/${f.key.split('/').map(encodeURIComponent).join('/')}`;
    const remove = el('button', { type: 'button', className: 'delete', textContent: 'Delete' });
    remove.setAttribute('aria-label', `Delete ${f.key}`);
    remove.onclick = async () => {
      if (!confirm(`Delete “${f.key}”? This can’t be undone.`)) return;
      try {
        await call(`/api/files?${new URLSearchParams({ key: f.key })}`, { method: 'DELETE' });
        say(`Deleted ${f.key}`);
        await load();
      } catch (error) { say(error.message); }
    };
    return el('li', {},
      el('span', { className: 'file-name', textContent: f.key }),
      el('span', { className: 'file-meta', textContent: `${size(f.size)} · ${new Date(f.uploaded).toLocaleDateString()}` }),
      el('span', { className: 'file-actions' },
        ...(/\.(mp4|m4v|webm|mov|mkv)$/i.test(f.key) ? [el('button', { type: 'button', textContent: 'Play', onclick: () => play(url) })] : []),
        el('a', { href: `${url}?download`, textContent: 'Download' }), remove));
  }));
  if (!shown.length) $('files').append(el('li', { className: 'file-meta', textContent: find ? 'No files match that search.' : 'No files yet. Upload one above.' }));
}

async function load() {
  try {
    const data = await call('/api/files');
    files = data.files.sort((a, b) => new Date(b.uploaded) - new Date(a.uploaded));
    $('used').textContent = `${size(data.used)} used`;
    $('left').textContent = `of ${size(data.limit)}, ${size(data.left)} left${data.left < data.limit - data.used ? ' on this drive' : ''}`;
    $('meter').value = data.used / data.limit;
    draw();
  } catch (error) {
    $('used').textContent = 'Couldn’t load storage';
    say(error.message);
  }
}

function play(url) {
  const video = $('player').querySelector('video');
  video.src = url;
  $('player').showModal();
  video.play().catch(() => {});
}
$('player').querySelector('button').onclick = () => $('player').close();
$('player').onclose = () => {
  const video = $('player').querySelector('video');
  video.removeAttribute('src');
  video.load();
};

// XMLHttpRequest, because fetch can't report upload progress.
const sendChunk = (url, blob, signal, onProgress) => new Promise((resolve, reject) => {
  const xhr = new XMLHttpRequest();
  const stop = () => xhr.abort();
  signal.addEventListener('abort', stop, { once: true });
  xhr.open('PUT', url);
  xhr.upload.onprogress = (e) => onProgress(e.loaded);
  xhr.onloadend = () => {
    signal.removeEventListener('abort', stop);
    if (xhr.status === 200) resolve(JSON.parse(xhr.responseText).offset);
    else reject(new Error('The connection dropped. Choose the file again to continue.'));
  };
  xhr.send(blob);
});

async function upload(file, bar, state, signal) {
  const id = { key: file.name, size: file.size, stamp: file.lastModified };
  // The server says how much it already has, so a dropped upload carries on from there.
  const ask = async () => {
    try { return await call(uploadURL(id)); } catch (error) {
      if (error.status !== 409) throw error;
      if (!confirm(`“${file.name}” already exists. Replace it?`)) throw new Error('Skipped. That file already exists.');
      id.replace = 1;
      return call(uploadURL(id));
    }
  };
  let { offset, chunk } = await ask();
  let failures = 0;
  while (offset < file.size) {
    signal.throwIfAborted();
    try {
      const from = offset;
      offset = await sendChunk(uploadURL({ ...id, offset }), file.slice(offset, offset + chunk), signal, (n) => {
        const done = Math.min(1, (from + n) / file.size);
        bar.value = done;
        state.textContent = `${Math.floor(done * 100)}% of ${size(file.size)}`;
      });
      failures = 0;
    } catch (error) {
      if (signal.aborted) break;
      for (;;) {
        failures += 1;
        if (failures > 6) throw error;
        state.textContent = 'Reconnecting…';
        await new Promise((r) => setTimeout(r, 1000 * failures));
        try { ({ offset } = await ask()); break; } catch (e) { if (e.status && e.status !== 423) throw e; }
      }
    }
  }
  if (signal.aborted) {
    // The server may need a moment to notice the closed connection.
    for (let i = 0; i < 5; i += 1) {
      const response = await fetch(uploadURL(id), { method: 'DELETE' }).catch(() => null);
      if (response?.ok) break;
      await new Promise((r) => setTimeout(r, 500));
    }
    signal.throwIfAborted();
  }
  await call(uploadURL(id), { method: 'POST' });
}

function add(list) {
  for (const file of list) {
    const bar = el('progress', { max: 1, value: 0 });
    bar.setAttribute('aria-label', `Uploading ${file.name}`);
    const state = el('span', { className: 'file-meta', textContent: 'Waiting' });
    const cancel = el('button', { type: 'button', textContent: 'Cancel' });
    const row = el('li', {}, el('span', { className: 'file-name', textContent: file.name }), state, cancel, bar);
    const control = new AbortController();
    cancel.onclick = () => { control.abort(); state.textContent = 'Cancelling…'; };
    $('uploads').append(row);
    active += 1;
    queue = queue.then(async () => {
      try {
        control.signal.throwIfAborted();
        await upload(file, bar, state, control.signal);
        row.remove();
        say(`Uploaded ${file.name}`);
      } catch (error) {
        state.textContent = control.signal.aborted ? 'Cancelled' : error.message;
        bar.remove();
        cancel.textContent = 'Dismiss';
        cancel.onclick = () => row.remove();
      }
      active -= 1;
      await load();
    });
  }
}

$('pick').onchange = (e) => { add([...e.target.files]); e.target.value = ''; };
$('search').oninput = draw;
const drop = $('drop');
drop.ondragover = (e) => { e.preventDefault(); drop.classList.add('over'); };
drop.ondragleave = () => drop.classList.remove('over');
drop.ondrop = (e) => { e.preventDefault(); drop.classList.remove('over'); add([...e.dataTransfer.files]); };
addEventListener('beforeunload', (e) => { if (active) e.preventDefault(); });
load();
