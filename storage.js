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
  if (response.status === 401) { location.href = '/login?next=/storage'; throw new Error('Sign in again.'); }
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw Object.assign(new Error(data.error || 'Something went wrong. Try again.'), { status: response.status });
  return data;
}

function draw() {
  const find = $('search').value.trim().toLowerCase();
  const shown = files.filter((f) => f.key.toLowerCase().includes(find));
  $('files').replaceChildren(...shown.map((f) => {
    const url = `/media/file/${encodeURIComponent(f.key)}`;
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
        el('a', { href: url, target: '_blank', textContent: 'Open' }),
        el('a', { href: `${url}?download`, textContent: 'Download' }), remove));
  }));
  if (!shown.length) $('files').append(el('li', { className: 'file-meta', textContent: find ? 'No files match that search.' : 'No files yet. Upload one above.' }));
}

async function load() {
  try {
    const data = await call('/api/files');
    files = data.files.sort((a, b) => new Date(b.uploaded) - new Date(a.uploaded));
    $('used').textContent = `${size(data.used)} used`;
    $('left').textContent = `of ${size(data.limit)}, ${size(Math.max(0, data.limit - data.used))} left`;
    $('meter').value = data.used / data.limit;
    draw();
  } catch (error) {
    $('used').textContent = 'Couldn’t load storage';
    say(error.message);
  }
}

// XMLHttpRequest, because fetch can't report upload progress.
const sendPart = (url, blob, signal, onProgress) => new Promise((resolve, reject) => {
  const xhr = new XMLHttpRequest();
  const stop = () => xhr.abort();
  signal.addEventListener('abort', stop, { once: true });
  xhr.open('PUT', url);
  xhr.upload.onprogress = (e) => onProgress(e.loaded);
  xhr.onloadend = () => {
    signal.removeEventListener('abort', stop);
    if (xhr.status === 200) resolve(JSON.parse(xhr.responseText));
    else reject(new Error(xhr.status === 401 ? 'Sign in again.' : 'The connection dropped.'));
  };
  xhr.send(blob);
});

async function upload(file, row, bar, state, signal) {
  const key = file.name;
  let started;
  try {
    started = await call(uploadURL({ key, size: file.size }), { method: 'POST' });
  } catch (error) {
    if (error.status !== 409) throw error;
    if (!confirm(`“${key}” already exists. Replace it?`)) throw new Error('Skipped. That file already exists.');
    started = await call(uploadURL({ key, size: file.size, replace: 1 }), { method: 'POST' });
  }
  const { id, partSize } = started;
  const count = Math.ceil(file.size / partSize);
  const sent = new Array(count).fill(0);
  const parts = new Array(count);
  let next = 0;
  const failure = new AbortController();
  const stop = AbortSignal.any([signal, failure.signal]);
  const worker = async () => {
    while (next < count) {
      const i = next++;
      const blob = file.slice(i * partSize, (i + 1) * partSize);
      for (let attempt = 0; ; attempt += 1) {
        stop.throwIfAborted();
        try {
          parts[i] = await sendPart(uploadURL({ key, id, part: i + 1 }), blob, stop, (n) => {
            sent[i] = n;
            const done = Math.min(1, sent.reduce((a, b) => a + b, 0) / file.size);
            bar.value = done;
            state.textContent = `${Math.floor(done * 100)}% of ${size(file.size)}`;
          });
          break;
        } catch (error) {
          if (stop.aborted || attempt >= 5) throw error;
          await new Promise((r) => setTimeout(r, 1000 * 2 ** attempt));
        }
      }
    }
  };
  try {
    await Promise.all([worker(), worker(), worker()].map((p) => p.catch((e) => { failure.abort(); throw e; })));
    signal.throwIfAborted();
    state.textContent = 'Finishing…';
    await call(uploadURL({ key, id }), { method: 'PATCH', body: JSON.stringify({ parts }) });
  } catch (error) {
    await fetch(uploadURL({ key, id }), { method: 'DELETE' }).catch(() => {});
    throw error;
  }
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
        await upload(file, row, bar, state, control.signal);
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
