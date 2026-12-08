import { getProgress, saveProgress, clearProgress, markWatched, markLastPlayed, prefs } from './watch-library.js?v=27';

const svg = inner => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${inner}</svg>`;
const speaker = '<path fill="currentColor" stroke="none" d="M3 9.5A1.5 1.5 0 0 1 4.5 8H7l4.4-3.6A1 1 0 0 1 13 5.2v13.6a1 1 0 0 1-1.6.8L7 16H4.5A1.5 1.5 0 0 1 3 14.5z"/>';

export const icons = {
  play: svg('<path fill="currentColor" stroke="none" d="M7 5.4v13.2a1.2 1.2 0 0 0 1.84 1l10.4-6.6a1.2 1.2 0 0 0 0-2L8.84 4.4A1.2 1.2 0 0 0 7 5.4Z"/>'),
  pause: svg('<rect fill="currentColor" stroke="none" x="5.5" y="4.5" width="4.5" height="15" rx="1.2"/><rect fill="currentColor" stroke="none" x="14" y="4.5" width="4.5" height="15" rx="1.2"/>'),
  replay: svg('<path d="M3.5 12a8.5 8.5 0 1 0 2.6-6.1"/><path d="M3.5 4v4.5H8"/>'),
  volHigh: svg(speaker + '<path d="M16 9a4 4 0 0 1 0 6"/><path d="M18.8 6.2a8 8 0 0 1 0 11.6"/>'),
  volLow: svg(speaker + '<path d="M16 9a4 4 0 0 1 0 6"/>'),
  mute: svg(speaker + '<path d="m16.5 9.5 5 5m0-5-5 5"/>'),
  fsEnter: svg('<path d="M4 9V5a1 1 0 0 1 1-1h4M15 4h4a1 1 0 0 1 1 1v4M20 15v4a1 1 0 0 1-1 1h-4M9 20H5a1 1 0 0 1-1-1v-4"/>'),
  fsExit: svg('<path d="M9 4v4a1 1 0 0 1-1 1H4M20 9h-4a1 1 0 0 1-1-1V4M15 20v-4a1 1 0 0 1 1-1h4M4 15h4a1 1 0 0 1 1 1v4"/>'),
  gear: svg('<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1Z"/>'),
  pip: svg('<rect x="2.5" y="4.5" width="19" height="15" rx="2"/><rect fill="currentColor" stroke="none" x="12" y="11" width="7.5" height="6.5" rx="1"/>'),
  next: svg('<path fill="currentColor" stroke="none" d="M5 5.6v12.8a1.1 1.1 0 0 0 1.7.9l9.3-6.4a1.1 1.1 0 0 0 0-1.8L6.7 4.7A1.1 1.1 0 0 0 5 5.6Z"/><rect fill="currentColor" stroke="none" x="16.8" y="4.5" width="2.7" height="15" rx="1"/>'),
  right: svg('<path d="m9 6 6 6-6 6"/>'),
  left: svg('<path d="m15 6-6 6 6 6"/>'),
  check: svg('<path d="m5 12.5 4.5 4.5L19 7.5"/>'),
  back: svg('<path d="M11 7 6 12l5 5M18 7l-5 5 5 5"/>'),
  fwd: svg('<path d="m13 7 5 5-5 5M6 7l5 5-5 5"/>'),
  alert: svg('<circle cx="12" cy="12" r="9"/><path d="M12 7.5v5.5M12 16.5h.01"/>'),
  cc: svg('<rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="M10.5 10.2a2.4 2.4 0 1 0 0 3.6M17.5 10.2a2.4 2.4 0 1 0 0 3.6"/>'),
  theater: svg('<rect x="2.5" y="6" width="19" height="12" rx="2"/>'),
  skip: svg('<path d="m6 7 5 5-5 5M13 7l5 5-5 5"/>'),
};

// hls.js is only fetched when a release is actually served as HLS (.m3u8) and the
// browser can't play HLS natively (everything except Safari/iOS).
let hlsLib;
function loadHls() {
  hlsLib ||= import('https://cdn.jsdelivr.net/npm/hls.js@1.5.17/dist/hls.mjs').then(m => m.default);
  return hlsLib;
}

// Minimal WebVTT parser: cues for subtitles, and #xywh sprite tiles for timeline previews.
function parseTs(ts) {
  return ts.trim().split(':').reduce((acc, p) => acc * 60 + parseFloat(p), 0);
}
function parseVtt(text) {
  const cues = [];
  for (const block of text.replace(/\r/g, '').split(/\n{2,}/)) {
    const lines = block.split('\n');
    const i = lines.findIndex(l => l.includes('-->'));
    if (i < 0) continue;
    const [a, b] = lines[i].split('-->');
    cues.push({ start: parseTs(a), end: parseTs(b.trim().split(/\s+/)[0]), text: lines.slice(i + 1).join('\n') });
  }
  return cues;
}
function cueHTML(text) {
  const safe = text.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
  // keep italics/bold, drop any other tag (voice spans, classes, positioning)
  return safe.replace(/&lt;(\/?)(i|b|u)&gt;/g, '<$1$2>').replace(/&lt;[^&]*?&gt;/g, '').replace(/\n/g, '<br>');
}

const pad = n => String(n).padStart(2, '0');
export function format(seconds) {
  const t = Math.max(0, Math.floor(seconds || 0));
  const h = Math.floor(t / 3600), m = Math.floor(t / 60) % 60, s = t % 60;
  return h ? `${h}:${pad(m)}:${pad(s)}` : `${m}:${pad(s)}`;
}
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const SPEEDS = [0.5, 0.75, 1, 1.25, 1.5, 1.75, 2];
const IDLE_MS = 2600;
const speedLabel = r => (r === 1 ? 'Normal' : `${r}×`);

export function createPlayer(root, hooks = {}) {
  root.classList.add('cp', 'is-paused');
  root.tabIndex = 0;
  root.setAttribute('role', 'region');
  root.innerHTML = `
    <video class="cp-video" playsinline preload="metadata"></video>
    <div class="cp-poster" aria-hidden="true"></div>
    <div class="cp-subs" aria-hidden="true"></div>
    <div class="cp-gesture" aria-hidden="true"></div>
    <button class="cp-skip" type="button" hidden>${icons.skip}<span>Skip intro</span></button>
    <div class="cp-flash cp-flash--back" aria-hidden="true">${icons.back}<b></b></div>
    <div class="cp-flash cp-flash--fwd" aria-hidden="true">${icons.fwd}<b></b></div>
    <div class="cp-pop" aria-hidden="true"></div>
    <div class="cp-spinner" aria-hidden="true"><svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="20"/></svg></div>
    <button class="cp-big" type="button" aria-label="Play">${icons.play}</button>
    <div class="cp-top"><span class="cp-top-eyebrow"></span><span class="cp-top-title"></span></div>
    <div class="cp-toast" role="status" aria-live="polite" hidden><span></span><button type="button" hidden></button></div>
    <div class="cp-error" role="alert" hidden>
      ${icons.alert}
      <p><strong>This release didn’t load.</strong><span>Check your connection and try again.</span></p>
      <div><button class="cp-error-retry" type="button">Try again</button></div>
    </div>
    <div class="cp-upnext" hidden>
      <div class="cp-upnext-art"><img alt=""></div>
      <div class="cp-upnext-body">
        <span class="cp-upnext-label">Up next</span>
        <strong class="cp-upnext-title"></strong>
        <div class="cp-upnext-actions">
          <button class="cp-upnext-play" type="button">${icons.play}<span>Play now</span></button>
          <button class="cp-upnext-cancel" type="button">Dismiss</button>
        </div>
      </div>
    </div>
    <div class="cp-controls">
      <div class="cp-slider cp-time-slider" role="slider" tabindex="0" aria-label="Seek" aria-valuemin="0">
        <div class="cp-segs"></div>
        <div class="cp-thumb"></div>
        <div class="cp-preview" hidden><div class="cp-preview-img"></div><span class="cp-preview-chapter"></span><span class="cp-preview-time"></span></div>
      </div>
      <div class="cp-row">
        <button class="cp-btn" data-act="play" type="button"></button>
        <button class="cp-btn" data-act="next" type="button" hidden>${icons.next}</button>
        <div class="cp-volume">
          <button class="cp-btn" data-act="mute" type="button"></button>
          <div class="cp-slider cp-vol-slider" role="slider" tabindex="0" aria-label="Volume" aria-valuemin="0" aria-valuemax="100">
            <div class="cp-vol-track"><div class="cp-vol-fill"></div></div><div class="cp-vol-thumb"></div>
          </div>
        </div>
        <button class="cp-time" type="button" title="Show remaining time"><span class="cp-cur">0:00</span><span class="cp-sep">/</span><span class="cp-dur">0:00</span></button>
        <span class="cp-chapter-name"></span>
        <span class="cp-spacer"></span>
        <button class="cp-btn" data-act="cc" type="button" data-tip="Subtitles (c)" aria-label="Subtitles" aria-pressed="false" hidden>${icons.cc}</button>
        <button class="cp-btn" data-act="settings" type="button" aria-haspopup="menu" aria-expanded="false" data-tip="Settings" aria-label="Settings">${icons.gear}</button>
        <button class="cp-btn" data-act="pip" type="button" data-tip="Picture-in-picture" aria-label="Picture-in-picture" hidden>${icons.pip}</button>
        <button class="cp-btn" data-act="theater" type="button" data-tip="Wide mode (t)" aria-label="Wide mode" aria-pressed="false" hidden>${icons.theater}</button>
        <button class="cp-btn" data-act="fullscreen" type="button"></button>
      </div>
    </div>
    <div class="cp-menu" role="menu" aria-label="Settings" hidden></div>`;

  const $ = s => root.querySelector(s);
  const video = $('.cp-video');
  const poster = $('.cp-poster');
  const gesture = $('.cp-gesture');
  const big = $('.cp-big');
  const controls = $('.cp-controls');
  const timeSlider = $('.cp-time-slider');
  const segsEl = $('.cp-segs');
  const thumb = $('.cp-thumb');
  const preview = $('.cp-preview');
  const previewImg = $('.cp-preview-img');
  const volSlider = $('.cp-vol-slider');
  const menu = $('.cp-menu');
  const btn = act => $(`[data-act="${act}"]`);
  const toast = $('.cp-toast');
  const upnext = $('.cp-upnext');
  const errorBox = $('.cp-error');
  const subsEl = $('.cp-subs');
  const skipBtn = $('.cp-skip');

  let arc = null;
  let sources = [];
  let sourceIndex = 0;
  let resumeAt = 0;
  let wantPlay = false;
  let segments = [];
  let segDuration = 0;
  let dragging = null;
  let dragTime = 0;
  let idleTimer;
  let overControls = false;
  let showRemaining = prefs.get('remaining', false);
  let menuPanel = 'main';
  let countdown;
  let upnextDismissed = false;
  let savedAt = 0;
  let toastTimer;
  let lastPointerType = 'mouse';
  let hls = null;            // hls.js instance while an .m3u8 source is playing
  let subCues = [];          // parsed cues of the selected subtitle track
  let subIndex = -1;         // which of arc.subtitles is on (-1 = off)
  let subShown = '';
  let thumbs = [];           // timeline preview tiles from arc.thumbnails (.vtt)
  let loadToken = 0;         // ignores late fetches from a release you already left

  video.volume = clamp(Number(prefs.get('volume', 1)), 0, 1);
  video.muted = Boolean(prefs.get('muted', false));
  const savedRate = Number(prefs.get('rate', 1));
  video.defaultPlaybackRate = video.playbackRate = SPEEDS.includes(savedRate) ? savedRate : 1;

  if (document.pictureInPictureEnabled && video.requestPictureInPicture) btn('pip').hidden = false;
  if (hooks.toggleWide) btn('theater').hidden = false;

  // ---------- helpers ----------
  // Activate on click OR on pointer release. Some browsers (Edge on Xbox) send the
  // press/release but drop the follow-up click, so neither may be relied on alone.
  function press(el, fn) {
    let downOn = null;
    let handledAt = -1;
    el.addEventListener('pointerdown', e => { downOn = e.pointerType !== 'touch' && e.button === 0 ? e.target : null; });
    el.addEventListener('pointerup', e => {
      const from = downOn;
      downOn = null;
      if (!from || e.pointerType === 'touch' || e.button !== 0) return;
      const a = from.closest('button'), b = e.target.closest('button');
      if (!a || a !== b) return;
      handledAt = performance.now();
      fn(e);
    });
    el.addEventListener('click', e => {
      // Skip the click that belongs to a press we already handled; keyboard/touch clicks pass.
      if (handledAt >= 0 && performance.now() - handledAt < 700) { handledAt = -1; return; }
      handledAt = -1;
      fn(e);
    });
  }

  const duration = () => (Number.isFinite(video.duration) && video.duration > 0 ? video.duration : arc?.duration || 0);
  const canSeek = () => video.readyState >= 1;
  const isFullscreen = () => (document.fullscreenElement || document.webkitFullscreenElement) === root;
  const chapterAt = t => {
    if (!arc?.chapters.length) return null;
    let found = arc.chapters[0];
    for (const c of arc.chapters) if (c[0] <= t) found = c;
    return found;
  };
  const autoplayNext = () => prefs.get('autoplay', true);
  function nextChapter() {
    const c = arc?.chapters.find(c => c[0] > video.currentTime + 0.5);
    if (c) { seekTo(c[0]); showToast(c[1], null, 1200); }
  }
  function prevChapter() {
    if (!arc?.chapters.length) return;
    const t = video.currentTime;
    const prev = [...arc.chapters].reverse().find(c => c[0] < t - 3);
    seekTo(prev ? prev[0] : 0);
    if (prev) showToast(prev[1], null, 1200);
  }

  function setIcon(button, label, icon, tip = label) {
    if (button.dataset.icon === icon && button.getAttribute('aria-label') === label) return;
    button.dataset.icon = icon;
    button.setAttribute('aria-label', label);
    button.dataset.tip = tip;
    button.innerHTML = icons[icon];
  }

  function showToast(text, action, ms = 3200) {
    clearTimeout(toastTimer);
    toast.querySelector('span').textContent = text;
    const b = toast.querySelector('button');
    b.hidden = !action;
    toastAction = action;
    if (action) b.textContent = action.label;
    toast.hidden = false;
    toast.classList.remove('is-out');
    toastTimer = setTimeout(hideToast, ms);
  }
  let toastAction = null;
  press(toast.querySelector('button'), () => { toastAction?.run(); hideToast(); });
  function hideToast() {
    toast.classList.add('is-out');
    toastTimer = setTimeout(() => { toast.hidden = true; }, 200);
  }

  function pop(icon) {
    const el = $('.cp-pop');
    el.innerHTML = icons[icon];
    el.classList.remove('is-on');
    void el.offsetWidth;
    el.classList.add('is-on');
  }

  // Shows the real skip amount; quick repeated skips add up ("15 seconds").
  let flashTotal = 0, flashDir = 0, flashTimer;
  function flash(delta) {
    const dir = Math.sign(delta);
    flashTotal = dir === flashDir ? flashTotal + Math.abs(delta) : Math.abs(delta);
    flashDir = dir;
    clearTimeout(flashTimer);
    flashTimer = setTimeout(() => { flashTotal = 0; flashDir = 0; }, 700);
    const el = $(dir < 0 ? '.cp-flash--back' : '.cp-flash--fwd');
    el.querySelector('b').textContent = `${flashTotal} second${flashTotal === 1 ? '' : 's'}`;
    el.classList.remove('is-on');
    void el.offsetWidth;
    el.classList.add('is-on');
  }

  // ---------- idle / control visibility ----------
  function wake() {
    root.classList.remove('is-idle');
    clearTimeout(idleTimer);
    if (!video.paused && !dragging && menu.hidden && !overControls) {
      idleTimer = setTimeout(() => root.classList.add('is-idle'), IDLE_MS);
    }
  }
  function sleep() {
    if (video.paused || dragging || !menu.hidden) return;
    clearTimeout(idleTimer);
    root.classList.add('is-idle');
  }

  let lastMove = '';
  root.addEventListener('pointermove', e => {
    if (e.pointerType === 'touch') return;
    const key = `${e.screenX},${e.screenY}`;
    if (key !== lastMove) wake();
    lastMove = key;
  });
  root.addEventListener('pointerleave', e => {
    if (e.pointerType !== 'touch' && !video.paused) { clearTimeout(idleTimer); idleTimer = setTimeout(sleep, 700); }
  });
  controls.addEventListener('pointerenter', e => { if (e.pointerType !== 'touch') { overControls = true; wake(); } });
  controls.addEventListener('pointerleave', e => { if (e.pointerType !== 'touch') { overControls = false; wake(); } });
  root.addEventListener('focusin', () => { if (lastPointerType !== 'touch') wake(); });

  // ---------- segments (chapter-split timeline) ----------
  function buildSegments() {
    const d = duration();
    segDuration = d;
    const marks = arc?.chapters.length ? arc.chapters.map(c => c[0]).filter(t => t < d) : [0];
    if (marks[0] !== 0) marks.unshift(0);
    segments = marks.map((start, i) => ({ start, end: marks[i + 1] ?? d }));
    segsEl.innerHTML = '';
    for (const seg of segments) {
      const el = document.createElement('div');
      el.className = 'cp-seg';
      el.style.flexGrow = String(Math.max(0.001, seg.end - seg.start));
      el.innerHTML = '<div class="cp-seg-buf"></div><div class="cp-seg-fill"></div>';
      seg.buf = el.firstChild;
      seg.fill = el.lastChild;
      segsEl.append(el);
    }
  }

  function bufferedEnd(t) {
    const b = video.buffered;
    for (let i = 0; i < b.length; i++) if (b.start(i) <= t + 0.5 && t <= b.end(i)) return b.end(i);
    return t;
  }

  function renderTime() {
    const d = duration();
    if (Math.abs(d - segDuration) > 1) buildSegments();
    const t = dragging === 'time' ? dragTime : video.currentTime;
    const buf = bufferedEnd(video.currentTime);
    for (const s of segments) {
      const len = s.end - s.start || 1;
      s.fill.style.width = `${clamp((t - s.start) / len, 0, 1) * 100}%`;
      s.buf.style.width = `${clamp((buf - s.start) / len, 0, 1) * 100}%`;
    }
    thumb.style.left = `${d ? clamp(t / d, 0, 1) * 100 : 0}%`;
    timeSlider.setAttribute('aria-valuemax', String(Math.floor(d)));
    timeSlider.setAttribute('aria-valuenow', String(Math.floor(t)));
    timeSlider.setAttribute('aria-valuetext', `${format(t)} of ${format(d)}`);
    $('.cp-cur').textContent = showRemaining ? `-${format(d - t)}` : format(t);
    $('.cp-dur').textContent = format(d);
    const chapter = chapterAt(t);
    $('.cp-chapter-name').textContent = chapter ? chapter[1] : '';
    checkEnding(t);
    renderSubs(video.currentTime);
    skipBtn.hidden = !(arc?.introEnd > 0 && root.classList.contains('is-started') && t >= 0.5 && t < arc.introEnd - 1);
  }

  // ---------- subtitles (drawn by the player so they sit above the controls) ----------
  function renderSubs(t) {
    let html = '';
    if (subIndex >= 0) for (const c of subCues) if (t >= c.start && t < c.end) html += (html ? '<br>' : '') + `<span>${cueHTML(c.text)}</span>`;
    if (html !== subShown) { subsEl.innerHTML = html; subShown = html; }
  }
  async function setSubtitle(i, { remember = true } = {}) {
    const list = arc?.subtitles || [];
    subIndex = i >= 0 && i < list.length ? i : -1;
    subCues = [];
    subShown = '';
    subsEl.innerHTML = '';
    btn('cc').setAttribute('aria-pressed', String(subIndex >= 0));
    btn('cc').classList.toggle('is-on', subIndex >= 0);
    if (remember) prefs.set('subs', subIndex >= 0 ? list[subIndex].lang || 'on' : 'off');
    if (subIndex < 0) return;
    const token = loadToken;
    try {
      const cues = parseVtt(await (await fetch(list[subIndex].src)).text());
      if (token === loadToken) { subCues = cues; renderSubs(video.currentTime); }
    } catch { if (token === loadToken) showToast('Subtitles didn’t load', null, 2500); }
  }
  function toggleSubs() {
    if (!arc?.subtitles?.length) return;
    setSubtitle(subIndex >= 0 ? -1 : 0);
    showToast(subIndex >= 0 ? `Subtitles: ${arc.subtitles[0].label}` : 'Subtitles off', null, 1200);
  }

  // ---------- timeline thumbnails from a sprite .vtt ----------
  async function loadThumbs(url) {
    const token = loadToken;
    try {
      const base = new URL(url, location.href);
      const tiles = parseVtt(await (await fetch(base)).text()).map(c => {
        const [file, frag = ''] = c.text.trim().split('#xywh=');
        const [x, y, w, h] = frag.split(',').map(Number);
        return { start: c.start, end: c.end, url: new URL(file, base).href, x, y, w, h };
      });
      if (token === loadToken) { thumbs = tiles; preview.classList.toggle('has-image', tiles.length > 0); }
    } catch {}
  }

  function renderVolume() {
    const v = video.muted ? 0 : video.volume;
    $('.cp-vol-fill').style.width = `${v * 100}%`;
    $('.cp-vol-thumb').style.left = `${v * 100}%`;
    volSlider.setAttribute('aria-valuenow', String(Math.round(v * 100)));
    volSlider.setAttribute('aria-valuetext', `${Math.round(v * 100)}%`);
    const icon = v === 0 ? 'mute' : v < 0.5 ? 'volLow' : 'volHigh';
    setIcon(btn('mute'), v === 0 ? 'Unmute' : 'Mute', icon, v === 0 ? 'Unmute (m)' : 'Mute (m)');
  }

  function renderState() {
    const ended = video.ended;
    root.classList.toggle('is-paused', video.paused);
    root.classList.toggle('is-playing', !video.paused);
    root.classList.toggle('is-ended', ended);
    if (ended) setIcon(btn('play'), 'Replay', 'replay', 'Replay');
    else setIcon(btn('play'), video.paused ? 'Play' : 'Pause', video.paused ? 'play' : 'pause', video.paused ? 'Play (k)' : 'Pause (k)');
    big.innerHTML = ended ? icons.replay : icons.play;
    big.setAttribute('aria-label', ended ? 'Replay' : 'Play');
    const fs = isFullscreen();
    root.classList.toggle('is-fullscreen', fs);
    setIcon(btn('fullscreen'), fs ? 'Exit fullscreen' : 'Fullscreen', fs ? 'fsExit' : 'fsEnter', fs ? 'Exit fullscreen (f)' : 'Fullscreen (f)');
    const next = hooks.getNext?.(arc);
    btn('next').hidden = !next;
    if (next) { btn('next').setAttribute('aria-label', `Next: ${next.title}`); btn('next').dataset.tip = `Next: ${next.title}`; }
  }

  // ---------- media actions ----------
  async function play() {
    wantPlay = true;
    if (root.classList.contains('is-error')) return retry();
    if (video.ended) video.currentTime = 0;
    try { await video.play(); }
    catch (err) {
      if (err.name === 'NotAllowedError') { wantPlay = false; renderState(); }
    }
  }
  function pause() { wantPlay = false; stopCountdown(); if (!video.paused) video.pause(); }
  function toggle() { video.paused || video.ended ? play() : pause(); }

  function seekTo(t) {
    if (!canSeek()) return;
    video.currentTime = clamp(t, 0, Math.max(0, duration() - 0.05));
    renderTime();
  }
  function seekBy(delta) {
    if (!canSeek()) return;
    seekTo(video.currentTime + delta);
    flash(delta);
    wake();
  }
  function setVolume(v) {
    video.volume = clamp(v, 0, 1);
    video.muted = video.volume === 0;
  }
  function setRate(r) {
    video.playbackRate = r;
    video.defaultPlaybackRate = r;
    prefs.set('rate', r);
  }

  async function toggleFullscreen() {
    try {
      if (isFullscreen()) {
        if (document.exitFullscreen) await document.exitFullscreen();
        else document.webkitExitFullscreen?.();
      } else if (root.requestFullscreen) {
        await root.requestFullscreen({ navigationUI: 'hide' });
        screen.orientation?.lock?.('landscape').catch(() => {});
      } else if (root.webkitRequestFullscreen) {
        root.webkitRequestFullscreen();
      } else if (video.webkitEnterFullscreen) {
        video.webkitEnterFullscreen(); // iPhone: native fullscreen player
      }
    } catch {}
  }

  async function togglePip() {
    try {
      if (document.pictureInPictureElement === video) await document.exitPictureInPicture();
      else await video.requestPictureInPicture();
    } catch {}
  }

  // ---------- sources & loading ----------
  function destroyHls() {
    if (hls) { hls.destroy(); hls = null; }
  }
  function sourceFailed() {
    if (sourceIndex < sources.length - 1) {
      resumeAt = video.currentTime || resumeAt;
      sourceIndex += 1;
      setSource();
      return;
    }
    root.classList.add('is-error');
    root.classList.remove('is-waiting');
    errorBox.hidden = false;
    renderState();
  }
  async function setSource() {
    root.classList.remove('is-error');
    errorBox.hidden = true;
    destroyHls();
    const src = sources[sourceIndex];
    const token = loadToken;
    if (/\.m3u8(\?|$)/i.test(src) && !video.canPlayType('application/vnd.apple.mpegurl')) {
      let Hls;
      try { Hls = await loadHls(); } catch {}
      if (token !== loadToken) return;
      if (!Hls?.isSupported()) { sourceFailed(); return; }
      hls = new Hls({ maxBufferLength: 60, capLevelToPlayerSize: true });
      hls.on(Hls.Events.ERROR, (_, d) => {
        if (!d.fatal) return;
        if (d.type === Hls.ErrorTypes.MEDIA_ERROR) hls.recoverMediaError();
        else { destroyHls(); sourceFailed(); }
      });
      hls.on(Hls.Events.MANIFEST_PARSED, () => { if (!menu.hidden) renderMenu(); });
      hls.loadSource(src);
      hls.attachMedia(video);
    } else {
      video.src = src;
      video.load();
    }
    if (wantPlay) play();
  }

  function retry() {
    resumeAt = video.currentTime || resumeAt || getProgress(arc.id);
    sourceIndex = 0;
    wantPlay = true;
    setSource();
  }

  function store() {
    if (!arc || !video.readyState || !root.classList.contains('is-started')) return;
    const d = duration();
    if (video.ended || video.currentTime >= d - 0.5) return;
    if (video.currentTime > 1) saveProgress(arc.id, video.currentTime);
  }

  function load(next, { autoplay = false } = {}) {
    if (arc && arc.id !== next.id) store();
    stopCountdown();
    arc = next;
    wantPlay = autoplay;
    upnext.hidden = true;
    upnextDismissed = false;
    root.classList.remove('is-started', 'is-ended', 'is-error', 'is-waiting', 'is-idle');
    root.setAttribute('aria-label', `${arc.title} video player`);
    poster.style.backgroundImage = `url("${arc.poster}")`;
    $('.cp-top-eyebrow').textContent = `${arc.saga ? `${arc.saga} · ` : ''}No. ${arc.number}`;
    $('.cp-top-title').textContent = arc.title;
    loadToken += 1;
    thumbs = [];
    previewImg.style.backgroundImage = arc.preview ? `url("previews/${arc.id}.webp")` : '';
    previewImg.style.backgroundSize = '';
    preview.classList.toggle('has-image', Boolean(arc.preview));
    if (arc.thumbnails) loadThumbs(arc.thumbnails);
    // HLS first when the release has it, then the same-origin MP4 route, then the bucket.
    sources = [arc.hls, `/media/${arc.id}-sub.mp4`, arc.source].filter(Boolean);
    sourceIndex = 0;
    const saved = getProgress(arc.id);
    resumeAt = saved > 5 && saved < arc.duration - 8 ? saved : 0;
    segDuration = -1;
    closeMenu();
    btn('cc').hidden = !arc.subtitles?.length;
    const subPref = prefs.get('subs', 'on');
    const subPick = subPref === 'off' ? -1 : Math.max(0, (arc.subtitles || []).findIndex(s => s.lang === subPref));
    setSubtitle(arc.subtitles?.length ? subPick : -1, { remember: false });
    setSource();
    renderTime();
    renderState();
    updateMediaSession();
  }

  // ---------- up next / ending ----------
  function stopCountdown() {
    clearInterval(countdown);
    countdown = undefined;
    $('.cp-upnext-label').textContent = 'Up next';
    upnext.classList.remove('is-counting');
  }
  function showUpnext(withCountdown) {
    const next = hooks.getNext?.(arc);
    if (!next) return;
    $('.cp-upnext-title').textContent = next.title;
    upnext.querySelector('img').src = next.image;
    upnext.hidden = false;
    if (withCountdown && !countdown) {
      let left = 8;
      upnext.classList.add('is-counting');
      upnext.style.setProperty('--count', `${left}s`);
      $('.cp-upnext-label').textContent = `Up next in ${left}`;
      countdown = setInterval(() => {
        left -= 1;
        if (left <= 0) { stopCountdown(); hooks.playNext?.(next); }
        else $('.cp-upnext-label').textContent = `Up next in ${left}`;
      }, 1000);
    }
  }
  function checkEnding(t) {
    if (!arc || upnextDismissed || video.ended) return;
    const ending = arc.chapters.find(c => c[1] === 'Ending');
    const inEnding = ending && t >= ending[0];
    if (inEnding && upnext.hidden) showUpnext(false);
    if (!inEnding && !countdown && !video.ended) upnext.hidden = true;
  }

  press($('.cp-upnext-play'), () => {
    const next = hooks.getNext?.(arc);
    stopCountdown();
    if (next) hooks.playNext?.(next);
  });
  press($('.cp-upnext-cancel'), () => {
    stopCountdown();
    upnextDismissed = true;
    upnext.hidden = true;
  });

  // ---------- settings menu ----------
  function renderMenu() {
    const r = video.playbackRate;
    const chapter = chapterAt(video.currentTime);
    if (menuPanel === 'speed') {
      menu.innerHTML = `<button class="cp-mhead" type="button" data-go="main">${icons.left}<span>Playback speed</span></button>` +
        SPEEDS.map(s => `<button class="cp-mi" type="button" role="menuitemradio" aria-checked="${s === r}" data-speed="${s}"><span class="cp-mcheck">${s === r ? icons.check : ''}</span><span>${speedLabel(s)}</span></button>`).join('');
    } else if (menuPanel === 'chapters') {
      menu.innerHTML = `<button class="cp-mhead" type="button" data-go="main">${icons.left}<span>Chapters</span></button>` +
        arc.chapters.map(c => `<button class="cp-mi" type="button" role="menuitemradio" aria-checked="${chapter === c}" data-chapter="${c[0]}"><span class="cp-mcheck">${chapter === c ? icons.check : ''}</span><span>${c[1]}</span><span class="cp-mval">${format(c[0])}</span></button>`).join('');
    } else if (menuPanel === 'quality' && hls) {
      const auto = hls.autoLevelEnabled;
      const levels = hls.levels.map((l, i) => ({ l, i })).sort((a, b) => b.l.height - a.l.height);
      menu.innerHTML = `<button class="cp-mhead" type="button" data-go="main">${icons.left}<span>Quality</span></button>` +
        `<button class="cp-mi" type="button" role="menuitemradio" aria-checked="${auto}" data-level="-1"><span class="cp-mcheck">${auto ? icons.check : ''}</span><span>Auto</span><span class="cp-mval">${auto && hls.currentLevel >= 0 ? levelName(hls.currentLevel) : ''}</span></button>` +
        levels.map(({ i }) => { const on = !auto && hls.currentLevel === i; return `<button class="cp-mi" type="button" role="menuitemradio" aria-checked="${on}" data-level="${i}"><span class="cp-mcheck">${on ? icons.check : ''}</span><span>${levelName(i)}</span></button>`; }).join('');
    } else if (menuPanel === 'subs') {
      const list = arc.subtitles || [];
      const item = (i, label) => `<button class="cp-mi" type="button" role="menuitemradio" aria-checked="${subIndex === i}" data-sub="${i}"><span class="cp-mcheck">${subIndex === i ? icons.check : ''}</span><span>${label}</span></button>`;
      menu.innerHTML = `<button class="cp-mhead" type="button" data-go="main">${icons.left}<span>Subtitles</span></button>` +
        item(-1, 'Off') + list.map((s, i) => item(i, s.label || s.lang)).join('');
    } else if (menuPanel === 'keys') {
      const keys = [['Space / K', 'Play or pause'], ['J / L', 'Back or forward 10s'], ['← / →', 'Back or forward 5s'], ['↑ / ↓', 'Volume'], ['M', 'Mute'], ['F', 'Fullscreen'], ['T', 'Wide mode'], ['C', 'Subtitles on or off'], ['P', 'Picture-in-picture'], ['[ / ]', 'Previous or next chapter'], ['S', 'Skip intro'], [', / .', 'Frame step (paused)'], ['0–9', 'Jump to 0–90%'], ['< / >', 'Slower or faster'], ['Shift + N', 'Next release']];
      menu.innerHTML = `<button class="cp-mhead" type="button" data-go="main">${icons.left}<span>Keyboard shortcuts</span></button>` +
        `<dl class="cp-keys">${keys.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>`;
    } else {
      const auto = autoplayNext();
      menu.innerHTML =
        `<button class="cp-mi" type="button" role="menuitem" data-go="speed"><span>Playback speed</span><span class="cp-mval">${speedLabel(r)}</span>${icons.right}</button>` +
        (hls?.levels?.length > 1 ? `<button class="cp-mi" type="button" role="menuitem" data-go="quality"><span>Quality</span><span class="cp-mval">${hls.autoLevelEnabled ? 'Auto' : levelName(hls.currentLevel)}</span>${icons.right}</button>` : '') +
        (arc?.subtitles?.length ? `<button class="cp-mi" type="button" role="menuitem" data-go="subs"><span>Subtitles</span><span class="cp-mval">${subIndex >= 0 ? arc.subtitles[subIndex].label : 'Off'}</span>${icons.right}</button>` : '') +
        (arc?.chapters.length ? `<button class="cp-mi" type="button" role="menuitem" data-go="chapters"><span>Chapters</span><span class="cp-mval">${chapter ? chapter[1] : ''}</span>${icons.right}</button>` : '') +
        `<button class="cp-mi" type="button" role="menuitemcheckbox" aria-checked="${auto}" data-toggle="autoplay"><span>Autoplay next release</span><span class="cp-switch" aria-hidden="true"></span></button>` +
        `<button class="cp-mi cp-mi--hover" type="button" role="menuitem" data-go="keys"><span>Keyboard shortcuts</span>${icons.right}</button>`;
    }
  }
  function levelName(i) {
    const l = hls?.levels?.[i];
    return !l ? '' : l.height ? `${l.height}p` : `${Math.round(l.bitrate / 1000)} kbps`;
  }
  function openMenu(panel = 'main') {
    menuPanel = panel;
    renderMenu();
    menu.hidden = false;
    root.classList.add('is-menu');
    btn('settings').setAttribute('aria-expanded', 'true');
    wake();
    menu.querySelector('button')?.focus({ preventScroll: true });
  }
  function closeMenu(focusButton = false) {
    if (menu.hidden) return;
    menu.hidden = true;
    root.classList.remove('is-menu');
    btn('settings').setAttribute('aria-expanded', 'false');
    if (focusButton) btn('settings').focus({ preventScroll: true });
    wake();
  }
  press(menu, e => {
    const item = e.target.closest('button');
    if (!item) return;
    if (item.dataset.go) { menuPanel = item.dataset.go; renderMenu(); menu.querySelector('button')?.focus({ preventScroll: true }); }
    else if (item.dataset.speed) { setRate(Number(item.dataset.speed)); menuPanel = 'main'; renderMenu(); }
    else if (item.dataset.chapter) { seekTo(Number(item.dataset.chapter)); closeMenu(true); }
    else if (item.dataset.level && hls) { hls.currentLevel = Number(item.dataset.level); menuPanel = 'main'; renderMenu(); }
    else if (item.dataset.sub) { setSubtitle(Number(item.dataset.sub)); menuPanel = 'main'; renderMenu(); }
    else if (item.dataset.toggle === 'autoplay') { prefs.set('autoplay', !autoplayNext()); renderMenu(); }
  });
  menu.addEventListener('keydown', e => {
    const items = [...menu.querySelectorAll('button')];
    const i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown') { e.preventDefault(); items[(i + 1) % items.length]?.focus(); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); items[(i - 1 + items.length) % items.length]?.focus(); }
    else if (e.key === 'ArrowLeft' && menuPanel !== 'main') { e.preventDefault(); menuPanel = 'main'; renderMenu(); menu.querySelector('button')?.focus(); }
    else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); closeMenu(true); }
    e.stopPropagation();
  });
  document.addEventListener('pointerdown', e => {
    if (!menu.hidden && !menu.contains(e.target) && !btn('settings').contains(e.target)) closeMenu();
  });
  window.addEventListener('cp-prefs', e => { if (e.detail.name === 'autoplay' && !menu.hidden) renderMenu(); });

  // ---------- sliders ----------
  function slider(el, { start, move, end, hover, leave }) {
    const frac = e => { const r = el.getBoundingClientRect(); return clamp((e.clientX - r.left) / r.width, 0, 1); };
    let last = 0;
    el.addEventListener('pointerdown', e => {
      if (e.button !== 0) return;
      last = frac(e);
      if (start(last) === false) return;
      e.preventDefault();
      el.setPointerCapture(e.pointerId);
      el.classList.add('is-active');
      wake();
    });
    el.addEventListener('pointermove', e => {
      if (el.hasPointerCapture(e.pointerId)) { last = frac(e); move(last); }
      else if (e.pointerType !== 'touch') hover?.(frac(e));
    });
    const finish = e => {
      if (!el.hasPointerCapture(e.pointerId)) return;
      el.releasePointerCapture(e.pointerId);
      el.classList.remove('is-active');
      end(e.type === 'pointercancel' ? last : frac(e), false);
      wake();
    };
    el.addEventListener('pointerup', finish);
    el.addEventListener('pointercancel', finish);
    el.addEventListener('pointerleave', e => { if (!el.hasPointerCapture(e.pointerId)) leave?.(); });
  }

  function showPreview(f) {
    const d = duration();
    const t = f * d;
    const chapter = chapterAt(t);
    $('.cp-preview-time').textContent = format(t);
    $('.cp-preview-chapter').textContent = chapter ? chapter[1] : '';
    if (thumbs.length) {
      const tile = thumbs.find(s => t >= s.start && t < s.end) || thumbs[thumbs.length - 1];
      const scale = 160 / (tile.w || 160);
      previewImg.style.height = `${Math.round((tile.h || 90) * scale)}px`;
      previewImg.style.backgroundImage = `url("${tile.url}")`;
      previewImg.style.backgroundSize = tile.sheetW ? `${tile.sheetW * scale}px auto` : 'auto';
      previewImg.style.backgroundPosition = `${-tile.x * scale}px ${-tile.y * scale}px`;
      if (!tile.sheetW) measureSheet(tile);
    } else if (arc?.preview) {
      const tile = Math.min(179, Math.floor(t / 30));
      previewImg.style.height = '';
      previewImg.style.backgroundPosition = `${-160 * (tile % 10)}px ${-120 * Math.floor(tile / 10)}px`;
    }
    const w = timeSlider.clientWidth;
    const half = (preview.offsetWidth || 60) / 2;
    preview.style.left = `${clamp(f * w, half, w - half)}px`;
    preview.hidden = false;
  }

  // Sprite sheets are scaled to the 160px preview box, which needs each sheet's real width.
  const sheetWidths = new Map();
  function measureSheet(tile) {
    if (sheetWidths.has(tile.url)) { tile.sheetW = sheetWidths.get(tile.url); return; }
    sheetWidths.set(tile.url, 0);
    const img = new Image();
    img.onload = () => {
      sheetWidths.set(tile.url, img.naturalWidth);
      for (const s of thumbs) if (s.url === tile.url) s.sheetW = img.naturalWidth;
    };
    img.src = tile.url;
  }

  slider(timeSlider, {
    start(f) {
      if (!canSeek()) return false;
      dragging = 'time';
      root.classList.add('is-scrubbing');
      dragTime = f * duration();
      showPreview(f);
      renderTime();
    },
    move(f) { dragTime = f * duration(); showPreview(f); renderTime(); },
    end(f, cancelled) {
      dragging = null;
      root.classList.remove('is-scrubbing');
      if (!cancelled) seekTo(f * duration());
      preview.hidden = true;
      renderTime();
    },
    hover: f => { if (canSeek() || arc) showPreview(f); },
    leave: () => { if (!dragging) preview.hidden = true; },
  });

  slider(volSlider, {
    start(f) { dragging = 'volume'; setVolume(f); },
    move(f) { setVolume(f); },
    end() { dragging = null; },
  });

  timeSlider.addEventListener('keydown', e => {
    if (e.key === 'Home') { e.preventDefault(); seekTo(0); }
    if (e.key === 'End') { e.preventDefault(); seekTo(duration()); }
  });
  volSlider.addEventListener('keydown', e => {
    const step = { ArrowRight: 0.05, ArrowUp: 0.05, ArrowLeft: -0.05, ArrowDown: -0.05 }[e.key];
    if (step) { e.preventDefault(); e.stopPropagation(); setVolume((video.muted ? 0 : video.volume) + step); }
  });

  // ---------- buttons ----------
  press(big, () => { play(); });
  press(btn('play'), toggle);
  press(btn('mute'), () => {
    if (video.muted || video.volume === 0) { video.muted = false; if (video.volume === 0) video.volume = 0.6; }
    else video.muted = true;
  });
  press(btn('fullscreen'), toggleFullscreen);
  press(btn('pip'), togglePip);
  press(btn('cc'), toggleSubs);
  press(btn('theater'), () => toggleWide());
  press(skipBtn, () => { if (arc?.introEnd) { seekTo(arc.introEnd); skipBtn.hidden = true; root.focus({ preventScroll: true }); } });
  function toggleWide() {
    const on = hooks.toggleWide?.();
    if (on === undefined) return;
    btn('theater').setAttribute('aria-pressed', String(on));
    btn('theater').classList.toggle('is-on', on);
    showToast(on ? 'Wide mode' : 'Default view', null, 1000);
  }
  if (hooks.isWide?.()) { btn('theater').setAttribute('aria-pressed', 'true'); btn('theater').classList.add('is-on'); }
  press(btn('settings'), () => (menu.hidden ? openMenu() : closeMenu()));
  press(btn('next'), () => { const n = hooks.getNext?.(arc); if (n) hooks.playNext?.(n); });
  press($('.cp-time'), () => {
    showRemaining = !showRemaining;
    prefs.set('remaining', showRemaining);
    $('.cp-time').title = showRemaining ? 'Show elapsed time' : 'Show remaining time';
    renderTime();
  });
  press($('.cp-error-retry'), retry);

  // ---------- gestures on the picture ----------
  let tapTimer;
  let lastTap = null;
  root.addEventListener('pointerdown', e => { lastPointerType = e.pointerType === 'touch' ? 'touch' : 'mouse'; }, true);
  let mouseDown = null;
  let lastClick = null;
  gesture.addEventListener('pointerdown', e => {
    mouseDown = e.pointerType !== 'touch' && e.button === 0 ? { x: e.clientX, y: e.clientY } : null;
  });
  gesture.addEventListener('pointerup', e => {
    if (e.pointerType === 'touch' || !mouseDown) return;
    const moved = Math.hypot(e.clientX - mouseDown.x, e.clientY - mouseDown.y) > 12;
    mouseDown = null;
    if (moved) return;
    if (!menu.hidden) { closeMenu(); return; }
    const now = performance.now();
    if (lastClick && now - lastClick < 300) {
      lastClick = null;
      toggle(); // undo the first click's toggle
      toggleFullscreen();
      return;
    }
    lastClick = now;
    toggle();
    pop(video.paused ? 'pause' : 'play');
  });
  gesture.addEventListener('pointerup', e => {
    if (e.pointerType !== 'touch') return;
    if (!menu.hidden) { closeMenu(); return; }
    const r = gesture.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width;
    const side = x < 0.35 ? -1 : x > 0.65 ? 1 : 0;
    const now = performance.now();
    if (lastTap && now - lastTap.time < 320 && side && side === lastTap.side && root.classList.contains('is-started')) {
      clearTimeout(tapTimer);
      seekBy(side * 10);
      lastTap = { time: now, side };
      return;
    }
    lastTap = { time: now, side };
    clearTimeout(tapTimer);
    tapTimer = setTimeout(() => {
      if (!root.classList.contains('is-started')) { play(); return; }
      if (root.classList.contains('is-idle') || video.paused) wake();
      else sleep();
    }, 260);
  });

  // ---------- keyboard ----------
  document.addEventListener('keydown', e => {
    if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || !arc) return;
    const t = e.target;
    if (t.closest?.('input, textarea, select, [contenteditable]')) return;
    const inside = root.contains(t) || isFullscreen();
    const onPage = inside || t === document.body || t === document.documentElement;
    if (!onPage) return;
    if (t.tagName === 'BUTTON' && (e.key === ' ' || e.key === 'Enter') && t !== root) return;
    const pad = { GamepadA: ' ', GamepadLeftShoulder: 'j', GamepadRightShoulder: 'l', GamepadY: 'f', GamepadX: 'm' }[e.key];
    if (pad && !(t === root || isFullscreen())) return;
    if (pad === ' ' && t !== root) return;
    const key = pad || (e.key.length === 1 ? e.key.toLowerCase() : e.key);
    let handled = true;
    switch (key) {
      case ' ': case 'k': toggle(); pop(video.paused ? 'pause' : 'play'); break;
      case 'j': seekBy(-10); break;
      case 'l': seekBy(10); break;
      case 'ArrowLeft': if (t === volSlider) return; seekBy(-5); break;
      case 'ArrowRight': if (t === volSlider) return; seekBy(5); break;
      case 'ArrowUp': if (!inside) return; setVolume((video.muted ? 0 : video.volume) + 0.05); showToast(`Volume ${Math.round(video.volume * 100)}%`, null, 900); break;
      case 'ArrowDown': if (!inside) return; setVolume((video.muted ? 0 : video.volume) - 0.05); showToast(`Volume ${Math.round(video.volume * 100)}%`, null, 900); break;
      case 'm': btn('mute').click(); break;
      case 'f': toggleFullscreen(); break;
      case 'c': if (!arc.subtitles?.length) return; toggleSubs(); break;
      case 't': if (!hooks.toggleWide || isFullscreen()) return; toggleWide(); break;
      case 'p': if (btn('pip').hidden) return; togglePip(); break;
      case 's': if (skipBtn.hidden) return; skipBtn.click(); break;
      case '[': prevChapter(); break;
      case ']': nextChapter(); break;
      case 'n': if (!e.shiftKey) return; btn('next').hidden || btn('next').click(); break;
      case ',': if (e.shiftKey || !video.paused) return; seekTo(video.currentTime - 1 / 24); break;
      case '.': if (e.shiftKey || !video.paused) return; seekTo(video.currentTime + 1 / 24); break;
      case '<': { const i = SPEEDS.indexOf(video.playbackRate); setRate(SPEEDS[Math.max(0, i - 1)] ?? 1); showToast(`Speed ${speedLabel(video.playbackRate)}`, null, 900); } break;
      case '>': { const i = SPEEDS.indexOf(video.playbackRate); setRate(SPEEDS[Math.min(SPEEDS.length - 1, i + 1)] ?? 1); showToast(`Speed ${speedLabel(video.playbackRate)}`, null, 900); } break;
      case 'Escape': if (!menu.hidden) closeMenu(true); else handled = false; break;
      default:
        if (/^[0-9]$/.test(key) && canSeek()) seekTo(duration() * Number(key) / 10);
        else handled = false;
    }
    if (handled) { e.preventDefault(); wake(); }
  });

  // ---------- media events ----------
  video.addEventListener('loadedmetadata', () => {
    buildSegments();
    if (resumeAt > 0 && resumeAt < video.duration - 1) {
      const from = resumeAt;
      video.currentTime = from;
      if (!root.classList.contains('is-started') && from > 5) {
        showToast(`Resuming from ${format(from)}`, { label: 'Start over', run: () => seekTo(0) }, 6000);
      }
    }
    resumeAt = 0;
    renderTime();
  });
  video.addEventListener('play', () => {
    root.classList.add('is-started');
    upnext.hidden = true;
    stopCountdown();
    hooks.onPlay?.(arc);
    renderState();
    wake();
  });
  video.addEventListener('playing', () => { root.classList.remove('is-waiting'); markLastPlayed(arc.id); renderState(); wake(); });
  video.addEventListener('pause', () => { store(); renderState(); wake(); });
  video.addEventListener('waiting', () => { if (!video.paused) root.classList.add('is-waiting'); });
  for (const ev of ['canplay', 'seeked']) video.addEventListener(ev, () => root.classList.remove('is-waiting'));
  video.addEventListener('timeupdate', () => {
    if (dragging !== 'time') renderTime();
    if (Date.now() - savedAt > 3000) { store(); savedAt = Date.now(); }
    updatePosition();
  });
  video.addEventListener('progress', renderTime);
  video.addEventListener('durationchange', renderTime);
  video.addEventListener('volumechange', () => {
    renderVolume();
    prefs.set('volume', video.volume);
    prefs.set('muted', video.muted);
  });
  video.addEventListener('ratechange', () => { if (!menu.hidden) renderMenu(); });
  video.addEventListener('ended', () => {
    wantPlay = false;
    clearProgress(arc.id);
    markWatched(arc.id);
    renderState();
    wake();
    if (hooks.getNext?.(arc)) showUpnext(autoplayNext());
  });
  video.addEventListener('error', () => {
    if (!arc || hls) return; // hls.js reports its own errors
    sourceFailed();
  });
  video.addEventListener('enterpictureinpicture', () => root.classList.add('is-pip'));
  video.addEventListener('leavepictureinpicture', () => root.classList.remove('is-pip'));

  const onFs = () => { renderState(); wake(); if (!isFullscreen()) screen.orientation?.unlock?.(); };
  document.addEventListener('fullscreenchange', onFs);
  document.addEventListener('webkitfullscreenchange', onFs);
  window.addEventListener('pagehide', store);
  document.addEventListener('visibilitychange', () => { if (document.hidden) store(); });

  // ---------- media session (lock screen / headset keys) ----------
  function updateMediaSession() {
    if (!('mediaSession' in navigator) || !arc) return;
    try {
      navigator.mediaSession.metadata = new MediaMetadata({
        title: arc.title,
        artist: 'CanonPiece',
        album: arc.saga ? `${arc.saga} Saga` : 'CanonPiece',
        artwork: [{ src: new URL(arc.image, location.href).href, sizes: '960x720', type: 'image/webp' }],
      });
      const ms = navigator.mediaSession;
      ms.setActionHandler('play', () => play());
      ms.setActionHandler('pause', () => pause());
      ms.setActionHandler('seekbackward', d => seekBy(-(d.seekOffset || 10)));
      ms.setActionHandler('seekforward', d => seekBy(d.seekOffset || 10));
      ms.setActionHandler('seekto', d => seekTo(d.seekTime));
      const next = hooks.getNext?.(arc);
      ms.setActionHandler('nexttrack', next ? () => hooks.playNext?.(next) : null);
      ms.setActionHandler('previoustrack', arc.chapters.length ? () => prevChapter() : null);
    } catch {}
  }
  let positionAt = 0;
  function updatePosition() {
    if (!('mediaSession' in navigator) || Date.now() - positionAt < 5000) return;
    positionAt = Date.now();
    try { navigator.mediaSession.setPositionState({ duration: duration(), position: Math.min(video.currentTime, duration()), playbackRate: video.playbackRate }); } catch {}
  }

  renderVolume();
  renderState();

  return {
    el: root,
    video,
    load,
    play,
    seekTo,
    pause,
    get arc() { return arc; },
  };
}
