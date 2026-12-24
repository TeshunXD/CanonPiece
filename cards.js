// Release helpers shared by the home and watch pages.
import { arcs } from './catalog.js?v=43';
import { getProgress, isWatched } from './watch-library.js?v=43';

export const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

// Ids that were used before a release was merged or renamed.
const aliases = { 'syrup-village-part-1': 'syrup-village', 'syrup-village-part-2': 'syrup-village' };
export const findArc = id => arcs.find(a => a.id === (aliases[id] || id)) || null;

export const runtime = arc => arc.runtime.replace(',', '');

export function metaParts(arc) {
  return [
    arc.manga && `Manga ${arc.manga}`,
    arc.anime && `${/[–,]/.test(arc.anime) ? 'Episodes' : 'Episode'} ${arc.anime}`,
    runtime(arc),
  ].filter(Boolean);
}

export function status(arc) {
  const t = getProgress(arc.id);
  const resumable = t > 5 && t < arc.duration - 8;
  const watched = isWatched(arc.id);
  return { time: t, resumable, watched, done: watched && !resumable, fraction: resumable ? t / arc.duration : 0 };
}

// Small picture for lists and cards. `large` adds the full-size image for sharper screens.
export function artHTML(arc, { large = false, lazy = true } = {}) {
  const small = arc.thumb || arc.image;
  const set = large && small !== arc.image ? ` srcset="${small} 1x, ${arc.image} 2x"` : '';
  const img = `<img src="${small}"${set} alt="" width="480" height="360" decoding="async"${lazy ? ' loading="lazy"' : ''}${arc.focus ? ` style="object-position:${arc.focus}"` : ''}>`;
  return set ? `<picture><source media="(max-width: 640px)" srcset="${small}">${img}</picture>` : img;
}
