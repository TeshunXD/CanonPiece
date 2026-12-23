import { arcs, sagas } from './catalog.js?v=31';
import { createPlayer } from './player.js?v=31';
import { arrowNav, format, press } from './ui.js?v=31';
import { getLastPlayed, prefs } from './watch-library.js?v=31';
import { artHTML, esc, findArc, metaParts, runtime, status } from './cards.js?v=31';

const $ = id => document.getElementById(id);
const nextOf = arc => arcs[arcs.indexOf(arc) + 1] || null;
const smooth = () => (matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth');

document.body.classList.toggle('is-wide', prefs.get('wide', false));
const player = createPlayer($('player'), {
  getNext: arc => (arc ? nextOf(arc) : null),
  playNext: next => select(next.id, { autoplay: true }),
  isWide: () => document.body.classList.contains('is-wide'),
  toggleWide: () => {
    const on = document.body.classList.toggle('is-wide');
    prefs.set('wide', on);
    return on;
  },
});

// ---------- voyage log (every release, grouped by saga) ----------
const log = $('log-list');
$('log-count').textContent = `${arcs.length} releases`;
log.innerHTML = sagas.map(saga => {
  const list = arcs.filter(a => a.saga === saga.name);
  if (!list.length) return '';
  return `<li class="log-saga"><b>${esc(saga.name)} Saga</b></li>` + list.map(arc => `
  <li>
    <a class="log-item" href="#${arc.id}" data-id="${arc.id}">
      <span class="log-node" aria-hidden="true"></span>
      <span class="log-thumb">${artHTML(arc)}<span class="log-bar"><i></i></span></span>
      <span class="log-text">
        <span class="log-no">No. ${arc.number}</span>
        <span class="log-title">${esc(arc.title)}</span>
        <span class="log-sub"></span>
      </span>
    </a>
  </li>`).join('');
}).join('');

// ---------- now playing panel ----------
let current = null;

function renderNow() {
  const arc = current;
  $('now-no').textContent = `${arc.saga} Saga · No. ${arc.number}`;
  $('now-title').textContent = arc.title;
  $('now-meta').innerHTML = [...metaParts(arc), `${arc.resolution || '720p'} ${arc.edition}`].map(p => `<li>${esc(p)}</li>`).join('');
  $('now-desc').textContent = arc.description;
  document.title = `${arc.title} · CanonPiece`;

  const next = nextOf(arc);
  $('next').innerHTML = next ? `
    <a class="next-link" href="#${next.id}" data-id="${next.id}">
      <span class="next-art">${artHTML(next)}</span>
      <span class="next-text">
        <span class="next-label">Next release</span>
        <span class="next-title">${esc(next.title)}</span>
        <span class="next-meta">No. ${next.number} · ${runtime(next)}</span>
      </span>
    </a>` : '<p class="next-none">This is the newest release.</p>';
  $('autoplay').hidden = !next;
}

// ---------- chapters ----------
const chapters = $('chapters');
const chapterList = $('chapter-list');
let chapterIndex = -1;

function renderChapters() {
  chapters.hidden = !current.chapters.length;
  chapters.open = matchMedia('(min-width: 760px)').matches;
  $('chapters-count').textContent = current.chapters.length;
  chapterList.innerHTML = current.chapters.map(([at, title], i) => `
    <li><button class="chapter" type="button" data-index="${i}"><span class="chapter-time">${format(at)}</span><span class="chapter-title">${esc(title)}</span></button></li>`).join('');
  chapterIndex = -1;
  markChapter();
}

// Highlights the chapter that is playing. Runs on every timeupdate, so it only writes on a change.
function markChapter() {
  if (!current.chapters.length) return;
  const t = player.video.readyState ? player.video.currentTime : status(current).time;
  let i = 0;
  current.chapters.forEach(([at], n) => { if (at <= t + 0.25) i = n; });
  if (i === chapterIndex) return;
  chapterList.children[chapterIndex]?.firstChild.removeAttribute('aria-current');
  chapterList.children[i].firstElementChild.setAttribute('aria-current', 'true');
  chapterIndex = i;
}

function playFrom(seconds) {
  const arc = current;
  const go = () => {
    if (current !== arc) return;
    player.seekTo(seconds);
    player.play();
    markChapter();
  };
  if (player.video.readyState) go();
  else player.video.addEventListener('loadedmetadata', go, { once: true });
  player.el.focus({ preventScroll: true });
  $('watch').scrollIntoView({ behavior: smooth(), block: 'start' });
}
press(chapterList, e => {
  const button = e.target.closest('.chapter');
  if (button) playFrom(current.chapters[button.dataset.index][0]);
});
player.video.addEventListener('timeupdate', markChapter);
player.video.addEventListener('seeked', markChapter);

// ---------- progress ----------
function renderProgress() {
  for (const arc of arcs) {
    const s = status(arc);
    const item = log.querySelector(`[data-id="${arc.id}"]`);
    if (!item) continue;
    item.classList.toggle('is-watched', s.done);
    item.classList.toggle('is-current', arc === current);
    if (arc === current) item.setAttribute('aria-current', 'true'); else item.removeAttribute('aria-current');
    item.querySelector('.log-sub').textContent = arc === current ? 'Now showing'
      : s.resumable ? `Stopped at ${format(s.time)}` : s.watched ? 'Watched' : runtime(arc);
    item.querySelector('.log-bar i').style.width = `${s.done ? 100 : s.fraction * 100}%`;
    item.querySelector('.log-bar').hidden = !s.resumable && !s.watched;
  }
  const s = current && status(current);
  $('now-resume').hidden = !s?.resumable || !player.video.paused || player.el.classList.contains('is-started');
  if (s?.resumable) $('now-resume').querySelector('span').textContent = `Resume from ${format(s.time)}`;
}

function select(id, { autoplay = false, scroll = false } = {}) {
  const arc = findArc(id);
  if (!arc) return;
  current = arc;
  player.load(arc, { autoplay });
  renderNow();
  renderChapters();
  renderProgress();
  // Keep the current release in view inside the log without moving the page.
  const item = log.querySelector('.is-current');
  if (item && log.scrollHeight > log.clientHeight) log.scrollTop += item.getBoundingClientRect().top - log.getBoundingClientRect().top - 48;
  if (location.hash.slice(1) !== arc.id) history.replaceState(null, '', `#${arc.id}`);
  if (scroll) $('watch').scrollIntoView({ behavior: smooth(), block: 'start' });
  if (autoplay) player.el.focus({ preventScroll: true });
}

document.addEventListener('click', e => {
  const link = e.target.closest('a[data-id]');
  if (!link || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
  e.preventDefault();
  const id = link.dataset.id;
  if (current?.id === id && !player.video.paused) { $('watch').scrollIntoView({ behavior: smooth() }); return; }
  select(id, { autoplay: true, scroll: true });
});

// The button disappears once playback starts, so hand its focus to the player.
$('now-resume').addEventListener('click', () => { player.el.focus({ preventScroll: true }); player.play(); });

const autoplayToggle = $('autoplay-toggle');
autoplayToggle.checked = prefs.get('autoplay', true);
autoplayToggle.addEventListener('change', () => prefs.set('autoplay', autoplayToggle.checked));
window.addEventListener('cp-prefs', e => { if (e.detail.name === 'autoplay') autoplayToggle.checked = e.detail.value; });

window.addEventListener('cp-progress', renderProgress);
window.addEventListener('storage', renderProgress);
player.video.addEventListener('play', renderProgress);

window.addEventListener('hashchange', () => {
  const arc = findArc(location.hash.slice(1));
  if (arc && arc !== current) select(arc.id, { scroll: true });
});

// Initial pick: linked release, else the one you were last watching, else the first.
const last = findArc(getLastPlayed());
const initial = findArc(location.hash.slice(1)) || (last && status(last).resumable ? last : arcs[0]);
const fromHome = new URLSearchParams(location.search).has('play');
if (fromHome) history.replaceState(null, '', location.pathname + location.search.replace(/[?&]play\b/, '').replace(/^&/, '?') + location.hash);
select(initial.id, { autoplay: fromHome });
arrowNav();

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
