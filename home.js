import { arcs, sagas } from './catalog.js?v=28';
import { format } from './player.js?v=28';
import { getLastPlayed } from './watch-library.js?v=28';
import { esc, metaParts, status, sagasHTML, updateBounty } from './cards.js?v=28';

const watchUrl = (arc, play = false) => `/watch${play ? '?play' : ''}#${arc.id}`;
const $ = id => document.getElementById(id);

// ---------- wanted posters ----------
const grid = $('sagas');
grid.innerHTML = sagasHTML(arcs, sagas, arc => watchUrl(arc, true));

// ---------- voyage route ----------
const route = $('route');
route.innerHTML = arcs.map((arc, i) => `
  <li>
    <a class="route-stop" href="${watchUrl(arc, true)}" data-id="${arc.id}">
      <span class="route-node" aria-hidden="true"></span>
      <span class="route-no">No. ${arc.number}${i > 0 && arcs[i - 1].saga !== arc.saga ? ' · 2 yrs later' : ''}</span>
      <span class="route-name">${esc(arc.arc)}${arc.part ? ` <em>${arc.part.replace('Part ', 'Pt. ')}</em>` : ''}</span>
      <span class="route-state"></span>
    </a>
  </li>`).join('');

// ---------- hero: continue, start, or rewatch ----------
function pickHero() {
  const last = arcs.find(a => a.id === getLastPlayed());
  if (last && status(last).resumable) return { arc: last, mode: 'resume' };
  const resumable = arcs.find(a => status(a).resumable);
  if (resumable) return { arc: resumable, mode: 'resume' };
  const next = arcs.find(a => !status(a).watched);
  if (!next) return { arc: arcs[0], mode: 'done' };
  return { arc: next, mode: arcs.some(a => status(a).watched) ? 'next' : 'start' };
}

function render() {
  const { arc, mode } = pickHero();
  const s = status(arc);
  const watchedCount = arcs.filter(a => status(a).done).length;

  const copy = {
    resume: [`Continue the voyage`, esc(arc.title), arc.description, `Resume ${arc.arc}`],
    next: [`Up next · No. ${arc.number}`, esc(arc.title), arc.description, `Play ${arc.arc}${arc.part ? ` ${arc.part}` : ''}`],
    start: [`${arcs[0].saga} Saga`, 'One Piece, at the manga’s pace.', 'Every arc cut into one continuous release: no recaps, no filler detours, just the story.', `Start with ${arc.arc}`],
    done: ['All caught up', 'You’re caught up.', 'Every release is watched. Start again from Romance Dawn any time.', 'Watch again from the start'],
  }[mode];
  $('hero-eyebrow').textContent = copy[0];
  $('hero-title').innerHTML = copy[1];
  $('hero-lede').textContent = copy[2];
  $('hero-cta').querySelector('span').textContent = copy[3];
  $('hero-cta').href = watchUrl(arc, true);
  $('hero-frame').href = watchUrl(arc, true);
  $('hero-frame').setAttribute('aria-label', `Watch ${arc.title}`);
  $('hero-image').src = `/${arc.id === 'romance-dawn' ? 'romance-dawn.webp' : arc.image}`;
  $('hero-tag').textContent = `No. ${arc.number}`;
  $('hero-caption-title').textContent = arc.title;
  $('hero-caption-meta').textContent = metaParts(arc).join(' · ');

  $('hero-resume').hidden = mode !== 'resume';
  if (mode === 'resume') {
    $('hero-resume').querySelector('i').style.width = `${s.fraction * 100}%`;
    $('hero-resume').querySelector('span').textContent = `Stopped at ${format(s.time)} of ${arc.runtime.replace(',', '')}`;
  }

  $('voyage-count').textContent = `${watchedCount} of ${arcs.length} watched`;
  route.style.setProperty('--stops', arcs.length);
  route.style.setProperty('--sailed', arcs.length > 1 ? Math.max(0, lastReachedIndex()) / (arcs.length - 1) : 0);
  for (const a of arcs) {
    const st = status(a);
    const stop = route.querySelector(`[data-id="${a.id}"]`);
    stop.classList.toggle('is-done', st.done);
    stop.classList.toggle('is-here', a === arc && mode !== 'done');
    stop.querySelector('.route-state').textContent = st.resumable ? `Stopped at ${format(st.time)}` : st.done ? 'Watched' : a.runtime.replace(',', '');
  }
  for (const a of arcs) updateBounty(grid.querySelector(`.bounty[data-id="${a.id}"]`), a, null);
}

// How far along the route line is drawn: up to the furthest release you've reached.
function lastReachedIndex() {
  let idx = -1;
  arcs.forEach((a, i) => { const st = status(a); if (st.watched || st.resumable) idx = i; });
  return idx;
}

window.addEventListener('storage', render);
window.addEventListener('pageshow', render);
render();
