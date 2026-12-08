import { arcs, sagas } from './catalog.js?v=28';
import { createPlayer, format, icons } from './player.js?v=28';
import { getLastPlayed, prefs } from './watch-library.js?v=28';
import { esc, metaParts, status, sagasHTML, updateBounty } from './cards.js?v=28';

const byId = new Map(arcs.map(a => [a.id, a]));
const aliases = { 'syrup-village-part-1': 'syrup-village', 'syrup-village-part-2': 'syrup-village' };
const nextOf = arc => arcs[arcs.indexOf(arc) + 1] || null;

document.body.classList.toggle('is-wide', prefs.get('wide', false));
const player = createPlayer(document.getElementById('player'), {
  getNext: arc => (arc ? nextOf(arc) : null),
  playNext: next => select(next.id, { autoplay: true }),
  isWide: () => document.body.classList.contains('is-wide'),
  toggleWide: () => {
    const on = document.body.classList.toggle('is-wide');
    prefs.set('wide', on);
    return on;
  },
});



// ---------- voyage log (side list) ----------
const log = document.getElementById('log-list');
const sagaDivider = name => {
  const s = sagas.find(x => x.name === name);
  return `<li class="log-saga"><span>${esc(s?.kicker || '')}</span><b>${esc(name)} Saga</b></li>`;
};
document.getElementById('log-count').textContent = `${arcs.length} releases`;
log.innerHTML = arcs.map((arc, i) => (i === 0 || arcs[i - 1].saga !== arc.saga ? sagaDivider(arc.saga) : '') + `
  <li>
    <a class="log-item" href="#${arc.id}" data-id="${arc.id}">
      <span class="log-node" aria-hidden="true"></span>
      <span class="log-thumb"><img src="${arc.image}" alt="" loading="lazy" width="160" height="90"><span class="log-bar"><i></i></span></span>
      <span class="log-text">
        <span class="log-no">No. ${arc.number}</span>
        <span class="log-title">${esc(arc.arc)}${arc.part ? ` <em>${arc.part}</em>` : ''}</span>
        <span class="log-sub"></span>
      </span>
    </a>
  </li>`).join('');

// ---------- wanted-poster grid ----------
const grid = document.getElementById('sagas');
grid.innerHTML = sagasHTML(arcs, sagas, arc => `#${arc.id}`);

// ---------- now playing panel ----------
const now = {
  no: document.getElementById('now-no'),
  title: document.getElementById('now-title'),
  meta: document.getElementById('now-meta'),
  desc: document.getElementById('now-desc'),
  resume: document.getElementById('now-resume'),
};

let current = null;

function renderNow() {
  const arc = current;
  now.no.textContent = `${arc.saga} Saga · No. ${arc.number}`;
  now.title.innerHTML = `${esc(arc.arc)}${arc.part ? ` <span>${arc.part}</span>` : ''}`;
  now.meta.innerHTML = [...metaParts(arc), `${arc.resolution || '720p'} ${arc.edition}`].map(p => `<li>${esc(p)}</li>`).join('');
  now.desc.textContent = arc.description;
  document.title = `${arc.title} · CanonPiece`;
}

function renderProgress() {
  for (const arc of arcs) {
    const s = status(arc);
    const label = s.resumable ? `Stopped at ${format(s.time)}`
      : s.watched ? 'Watched' : arc.runtime.replace(',', '');
    const item = log.querySelector(`[data-id="${arc.id}"]`);
    item.classList.toggle('is-watched', s.done);
    item.classList.toggle('is-current', arc === current);
    if (arc === current) item.setAttribute('aria-current', 'true'); else item.removeAttribute('aria-current');
    item.querySelector('.log-sub').textContent = arc === current ? 'Now showing' : label;
    item.querySelector('.log-bar i').style.width = `${s.done ? 100 : s.fraction * 100}%`;
    item.querySelector('.log-bar').hidden = !s.resumable && !s.watched;

    updateBounty(grid.querySelector(`.bounty[data-id="${arc.id}"]`), arc, current);
  }
  const s = current && status(current);
  now.resume.hidden = !s?.resumable || !player.video.paused || player.el.classList.contains('is-started');
  if (s?.resumable) now.resume.querySelector('span').textContent = `Resume from ${format(s.time)}`;
}

function select(id, { autoplay = false, scroll = false } = {}) {
  const arc = byId.get(aliases[id] || id);
  if (!arc) return;
  current = arc;
  player.load(arc, { autoplay });
  renderNow();
  renderProgress();
  if (location.hash.slice(1) !== arc.id) history.replaceState(null, '', `#${arc.id}`);
  if (scroll) document.getElementById('watch').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  if (autoplay) player.el.focus({ preventScroll: true });
}

document.addEventListener('click', e => {
  const link = e.target.closest('a[data-id]');
  if (!link || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
  e.preventDefault();
  const id = link.dataset.id;
  if (current?.id === id && !player.video.paused) { document.getElementById('watch').scrollIntoView({ behavior: 'smooth' }); return; }
  select(id, { autoplay: true, scroll: !link.closest('#log-list') || innerWidth < 1100 });
});

now.resume.addEventListener('click', () => player.play());

const autoplayToggle = document.getElementById('autoplay-toggle');
autoplayToggle.checked = prefs.get('autoplay', true);
autoplayToggle.addEventListener('change', () => prefs.set('autoplay', autoplayToggle.checked));
window.addEventListener('cp-prefs', e => { if (e.detail.name === 'autoplay') autoplayToggle.checked = e.detail.value; });

window.addEventListener('cp-progress', renderProgress);
window.addEventListener('storage', renderProgress);
player.video.addEventListener('play', renderProgress);

window.addEventListener('hashchange', () => {
  const id = location.hash.slice(1);
  if (byId.has(aliases[id] || id) && (aliases[id] || id) !== current?.id) select(id, { scroll: true });
});

// Initial pick: linked release, else the one you were last watching, else the first.
const hashId = location.hash.slice(1);
const last = getLastPlayed();
const initial = byId.has(aliases[hashId] || hashId) ? hashId
  : last && byId.has(last) && status(byId.get(last)).resumable ? last
  : arcs[0].id;
const fromHome = new URLSearchParams(location.search).has('play');
if (fromHome) history.replaceState(null, '', location.pathname + location.search.replace(/[?&]play\b/, '').replace(/^&/, '?') + location.hash);
select(initial, { autoplay: fromHome });

// /watch?debug#id shows a live log of input events, for diagnosing consoles and TVs.
if (new URLSearchParams(location.search).has('debug')) {
  const box = document.createElement('pre');
  box.style.cssText = 'position:fixed;right:8px;top:8px;z-index:2147483647;margin:0;padding:8px 10px;max-width:min(560px,90vw);background:rgba(0,0,0,.85);color:#9f9;font:12px/1.35 ui-monospace,monospace;pointer-events:none;white-space:pre-wrap';
  document.body.append(box);
  const place = () => (document.fullscreenElement || document.webkitFullscreenElement || document.body).append(box);
  document.addEventListener('fullscreenchange', place);
  document.addEventListener('webkitfullscreenchange', place);
  const lines = [navigator.userAgent];
  const name = el => !el || !el.tagName ? String(el) : el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : '') + (el.dataset?.act ? `[${el.dataset.act}]` : '');
  const log = e => {
    const parts = [e.type];
    if ('pointerType' in e) parts.push(e.pointerType || '(none)');
    if ('button' in e) parts.push('btn' + e.button);
    if (e.key) parts.push(`key=${e.key}`);
    parts.push(name(e.target));
    lines.push(parts.join(' '));
    while (lines.length > 16) lines.splice(1, 1);
    box.textContent = lines.join('\n');
  };
  for (const t of ['pointerdown', 'pointerup', 'pointercancel', 'mousedown', 'mouseup', 'click', 'dblclick', 'touchstart', 'touchend', 'keydown']) {
    document.addEventListener(t, log, true);
  }
}
