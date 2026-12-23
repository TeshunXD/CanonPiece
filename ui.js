// Small pieces shared by every page, kept out of player.js so the home page stays light.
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

const pad = n => String(n).padStart(2, '0');
export function format(seconds) {
  const t = Math.max(0, Math.floor(seconds || 0));
  const h = Math.floor(t / 3600), m = Math.floor(t / 60) % 60, s = t % 60;
  return h ? `${h}:${pad(m)}:${pad(s)}` : `${m}:${pad(s)}`;
}

// Activate on click OR on pointer release. Some browsers (Edge on Xbox) send the
// press/release but drop the follow-up click, so neither may be relied on alone.
export function press(el, fn) {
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

// Arrow keys and D-pads move between links and buttons, for TV browsers and controllers.
// Only takes over once something is focused; the player keeps its own arrow keys.
const DIRS = {
  ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1],
  GamepadDPadLeft: [-1, 0], GamepadDPadRight: [1, 0], GamepadDPadUp: [0, -1], GamepadDPadDown: [0, 1],
};
const boxOf = el => (el.closest('.bounty, .switch') || el).getBoundingClientRect();
export function arrowNav() {
  document.addEventListener('keydown', e => {
    const dir = DIRS[e.key];
    if (!dir || e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
    const from = document.activeElement;
    if (!from?.matches('a, button, summary, input[type="checkbox"]') || from.closest('.cp')) return;
    const a = boxOf(from);
    const [dx, dy] = dir;
    let best = null, bestScore = Infinity;
    for (const el of document.querySelectorAll('a[href], button, summary, input[type="checkbox"], #player')) {
      if (el === from || (el.id !== 'player' && el.closest('.cp')) || el.matches('.skip-link')) continue;
      const b = boxOf(el);
      if (!b.width || !b.height) continue;
      // Distance along the pressed direction, and how far off to the side the target is.
      const ahead = dx ? (dx > 0 ? b.left - a.right : a.left - b.right) : (dy > 0 ? b.top - a.bottom : a.top - b.bottom);
      if (ahead < -8) continue;
      const side = dx ? Math.max(0, b.top - a.bottom, a.top - b.bottom) : Math.max(0, b.left - a.right, a.left - b.right);
      if (dx && side > 60) continue; // left and right stay in the same row
      const offset = dx ? Math.abs(b.top - a.top) : Math.abs(b.left - a.left);
      const score = Math.max(0, ahead) + side * 3 + offset * 0.2;
      if (score < bestScore) { bestScore = score; best = el; }
    }
    if (!best) return;
    e.preventDefault();
    best.focus({ preventScroll: true });
    (best.closest('.bounty') || best).scrollIntoView({ block: 'nearest' });
  });
}
