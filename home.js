import { arcs, sagas } from './catalog.js?v=38';
import { arrowNav, format, icons } from './ui.js?v=38';
import { getLastPlayed } from './watch-library.js?v=38';
import { artHTML, esc, findArc, metaParts, runtime, status } from './cards.js?v=38';

const $ = id => document.getElementById(id);
const watchUrl = (arc, play = false) => `/watch${play ? '?play' : ''}#${arc.id}`;

// Old links like /#orange-town go straight to that release on the watch page.
function followOldLink() {
  const arc = findArc(location.hash.slice(1));
  if (arc) location.replace(watchUrl(arc));
}
followOldLink();
window.addEventListener('hashchange', followOldLink);

const newest = arcs[arcs.length - 1];
const groups = sagas
  .map(saga => ({ ...saga, id: `saga-${saga.name.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`, list: arcs.filter(a => a.saga === saga.name) }))
  .filter(g => g.list.length);
const count = n => `${n} release${n === 1 ? '' : 's'}`;

function totalRuntime(list) {
  // Added up from the runtimes shown on the posters, so the numbers agree.
  const part = (arc, unit) => Number(arc.runtime.match(new RegExp(`(\\d+) ${unit}`))?.[1] || 0);
  const total = list.reduce((s, a) => s + part(a, 'hr') * 60 + part(a, 'min'), 0);
  const h = Math.floor(total / 60), m = total % 60;
  return h ? `${h} hr ${m} min` : `${m} min`;
}

// ---------- your voyage: one stop per saga, one dot per release ----------
const route = $('route');
route.innerHTML = groups.map(g => `
  <li>
    <a class="route-stop" href="#${g.id}">
      <span class="route-dots" aria-hidden="true">${g.list.map(a => `<i data-id="${a.id}"></i>`).join('')}</span>
      <span class="route-name">${esc(g.title)}</span>
      <span class="route-state" data-saga="${g.id}"></span>
    </a>
  </li>`).join('');

// ---------- wanted posters, one section per saga ----------
function bountyHTML(arc) {
  return `
  <article class="bounty" data-id="${arc.id}">
    <p class="bounty-head"><span>No. ${arc.number}</span><span class="bounty-quality">${esc(arc.resolution || '720p')} · ${esc(arc.edition)}</span><span class="bounty-time">${runtime(arc)}</span></p>
    <div class="bounty-art">
      ${artHTML(arc, { large: true })}
      ${arc === newest ? '<span class="bounty-new">Newest</span>' : ''}
      <span class="bounty-stamp" hidden>Watched</span>
      <span class="bounty-bar" hidden><i></i></span>
    </div>
    <div class="bounty-body">
      <h3 class="bounty-title"><a href="${watchUrl(arc, true)}">${esc(arc.title)}</a></h3>
      <p class="bounty-meta">${metaParts(arc).map(p => `<span>${esc(p)}</span>`).join('')}</p>
      <p class="bounty-desc">${esc(arc.description)}</p>
      <p class="bounty-cta">${icons.play}<span></span></p>
    </div>
  </article>`;
}

const posters = $('sagas');
posters.innerHTML = groups.map(g => `
  <section class="saga" id="${g.id}" aria-labelledby="${g.id}-title">
    <header class="saga-head">
      <p class="saga-kicker">${esc(g.kicker)}</p>
      <h2 id="${g.id}-title">${esc(g.title)}</h2>
      <p class="saga-total">${count(g.list.length)} · ${totalRuntime(g.list)}</p>
    </header>
    <div class="bounty-grid">${g.list.map(bountyHTML).join('')}</div>
  </section>`).join('');

// ---------- newest release, under the hero picture ----------
$('newest').innerHTML = `
  <a class="newest-link" href="${watchUrl(newest, true)}">
    <span class="newest-art">${artHTML(newest, { lazy: false })}</span>
    <span class="newest-text">
      <span class="newest-label">Newest release · No. ${newest.number}</span>
      <span class="newest-title">${esc(newest.title)}</span>
      <span class="newest-meta">${metaParts(newest).map(p => `<span>${esc(p)}</span>`).join('')}</span>
    </span>
    ${icons.right}
  </a>`;

// ---------- hero: continue, next, start, or rewatch ----------
function pickHero() {
  const last = findArc(getLastPlayed());
  if (last && status(last).resumable) return { arc: last, mode: 'resume' };
  const resumable = arcs.find(a => status(a).resumable);
  if (resumable) return { arc: resumable, mode: 'resume' };
  // After finishing a release, carry on from there before going back to anything skipped.
  const unwatched = a => !status(a).watched;
  const next = (last && arcs.slice(arcs.indexOf(last) + 1).find(unwatched)) || arcs.find(unwatched);
  if (!next) return { arc: arcs[0], mode: 'done' };
  return { arc: next, mode: arcs.some(a => status(a).watched) ? 'next' : 'start' };
}

const firstVisit = ['hero-eyebrow', 'hero-title', 'hero-lede'].map(id => $(id).textContent);
let shown = '';
function renderHero() {
  const { arc, mode } = pickHero();
  const s = status(arc);
  $('newest').hidden = arc === newest;

  const key = `${mode} ${arc.id} ${s.time}`;
  if (key === shown) return arc;
  shown = key;

  const copy = {
    resume: ['Continue watching', arc.title, arc.description, `Resume ${arc.title}`],
    next: ['Up next for you', arc.title, arc.description, `Play ${arc.title}`],
    start: [...firstVisit, `Start with ${arc.title}`],
    done: ['All caught up', 'You’ve watched every release.', `Start again from ${arc.title} any time.`, `Watch ${arc.title} again`],
  }[mode];
  $('hero-eyebrow').textContent = copy[0];
  $('hero-title').textContent = copy[1];
  $('hero-lede').textContent = copy[2];
  $('hero-cta').querySelector('span').textContent = copy[3];
  $('hero-cta').href = $('hero-frame').href = watchUrl(arc, true);
  $('hero-frame').setAttribute('aria-label', `Watch ${arc.title}`);
  if (!$('hero-image').src.endsWith(`/${arc.poster}`)) $('hero-image').src = arc.poster;
  $('hero-image').style.objectPosition = (arc.poster === arc.image && arc.focus) || '';
  $('hero-tag').textContent = `No. ${arc.number}`;
  $('hero-caption-title').textContent = arc.title;
  $('hero-caption-meta').textContent = metaParts(arc).join(' · ');

  $('hero-resume').hidden = mode !== 'resume';
  if (mode === 'resume') {
    $('hero-resume').querySelector('i').style.width = `${s.fraction * 100}%`;
    $('hero-resume').querySelector('span').textContent = `Stopped at ${format(s.time)} of ${runtime(arc)}`;
  }
  return arc;
}

function render() {
  const heroArc = renderHero();

  $('voyage-count').textContent = `${arcs.filter(a => status(a).done).length} of ${arcs.length} watched`;
  for (const g of groups) {
    const done = g.list.filter(a => status(a).done).length;
    route.querySelector(`[data-saga="${g.id}"]`).textContent = done ? `${done} of ${g.list.length} watched` : count(g.list.length);
  }

  for (const arc of arcs) {
    const s = status(arc);
    const dot = route.querySelector(`[data-id="${arc.id}"]`);
    dot.classList.toggle('is-done', s.done);
    dot.classList.toggle('is-here', arc === heroArc);

    const card = posters.querySelector(`.bounty[data-id="${arc.id}"]`);
    if (!card) continue;
    card.classList.toggle('is-watched', s.done);
    card.classList.toggle('is-started', s.resumable);
    card.querySelector('.bounty-stamp').hidden = !s.done;
    card.querySelector('.bounty-bar').hidden = !s.resumable;
    card.querySelector('.bounty-bar i').style.width = `${s.fraction * 100}%`;
    card.querySelector('.bounty-cta span').textContent = s.resumable ? `Resume at ${format(s.time)}` : s.watched ? 'Watch again' : 'Watch';
  }
}

window.addEventListener('storage', render);
window.addEventListener('pageshow', render);
render();
document.documentElement.classList.remove('returning');
arrowNav();

// The saga sections are added by this script, so a link to one has to be followed by hand.
if (location.hash.startsWith('#saga-')) document.getElementById(location.hash.slice(1))?.scrollIntoView();
