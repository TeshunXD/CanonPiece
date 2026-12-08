import { format, icons } from './player.js?v=27';
import { getProgress, isWatched } from './watch-library.js?v=27';

export const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

export function metaParts(arc) {
  return [
    arc.manga && `Manga ${arc.manga}`,
    arc.anime && `${arc.anime.includes('–') ? 'Episodes' : 'Episode'} ${arc.anime}`,
    arc.runtime.replace(',', ''),
  ].filter(Boolean);
}

export function status(arc) {
  const t = getProgress(arc.id);
  const resumable = t > 5 && t < arc.duration - 8;
  const watched = isWatched(arc.id);
  return { time: t, resumable, watched, done: watched && !resumable, fraction: resumable ? t / arc.duration : 0 };
}

export function totalRuntime(arcs) {
  const total = arcs.reduce((s, a) => s + a.duration, 0);
  const h = Math.floor(total / 3600), m = Math.floor(total % 3600 / 60);
  return h ? `${h} hr ${m} min` : `${m} min`;
}

// Wanted-poster card. `href` decides where the card links (same page on /watch, /watch#id from home).
export function bountyHTML(arc, href) {
  return `
  <article class="bounty" data-id="${arc.id}">
    <header class="bounty-head"><span>No. ${arc.number}</span><span class="bounty-tag">${esc(arc.edition)}</span></header>
    <a class="bounty-art" href="${href}" data-id="${arc.id}" aria-label="Watch ${esc(arc.title)}">
      <img src="${arc.image}" alt="" loading="lazy" width="960" height="720">
      <span class="bounty-bar"><i></i></span>
    </a>
    <h3 class="bounty-title">${esc(arc.arc)}${arc.part ? `<small>${arc.part}</small>` : ''}</h3>
    <p class="bounty-meta">${metaParts(arc).map(esc).join('<i aria-hidden="true">·</i>')}</p>
    <p class="bounty-desc">${esc(arc.description)}</p>
    <footer class="bounty-foot">
      <a class="bounty-cta" href="${href}" data-id="${arc.id}">${icons.play}<span>Watch</span></a>
      <span class="bounty-state"></span>
    </footer>
  </article>`;
}

export function updateBounty(card, arc, current) {
  const s = status(arc);
  const isCurrent = current && arc.id === current.id;
  card.classList.toggle('is-current', Boolean(isCurrent));
  card.classList.toggle('is-watched', s.done);
  card.querySelector('.bounty-tag').textContent = isCurrent ? 'Now showing' : arc.edition;
  card.querySelector('.bounty-bar').hidden = !s.resumable;
  card.querySelector('.bounty-bar i').style.width = `${s.fraction * 100}%`;
  card.querySelector('.bounty-cta span').textContent = s.resumable ? `Resume ${format(s.time)}` : s.watched ? 'Watch again' : 'Watch';
  card.querySelector('.bounty-state').innerHTML = s.done ? `${icons.check}<span>Watched</span>` : '';
}

// One heading + poster grid per saga, in catalog order.
export function sagasHTML(arcs, sagas, href) {
  return sagas.map(saga => {
    const list = arcs.filter(a => a.saga === saga.name);
    if (!list.length) return '';
    return `
    <div class="saga">
      <div class="saga-head">
        <p class="saga-kicker">${esc(saga.kicker)}</p>
        <h2>${esc(saga.title)}</h2>
        <p class="saga-total">${list.length} release${list.length === 1 ? '' : 's'} · ${totalRuntime(list)} of story</p>
      </div>
      <div class="bounty-grid">${list.map(a => bountyHTML(a, href(a))).join('')}</div>
    </div>`;
  }).join('');
}
