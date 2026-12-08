// Storage keys are unchanged from the previous site so saved progress carries over.
export const progressKey = id => id.startsWith('syrup-village-part-')
  ? `canonpiece:syrup-v2:${id}`
  : `anchorline:dub:${id}:sub`;

const watchedKey = id => `anchorline:watched:${id}`;
const lastPlayedKey = 'anchorline:last-played';
const prefsKey = 'canonpiece:prefs';

function read(key) { try { return localStorage.getItem(key); } catch { return null; } }
function write(key, value) { try { localStorage.setItem(key, value); } catch {} }
function remove(key) { try { localStorage.removeItem(key); } catch {} }
const changed = () => window.dispatchEvent(new Event('cp-progress'));

export const getProgress = id => Number(read(progressKey(id))) || 0;
export function saveProgress(id, time) { write(progressKey(id), String(time)); changed(); }
export function clearProgress(id) { remove(progressKey(id)); changed(); }

export const isWatched = id => read(watchedKey(id)) === '1';
export function markWatched(id) { write(watchedKey(id), '1'); changed(); }

export const getLastPlayed = () => read(lastPlayedKey);
export function markLastPlayed(id) { write(lastPlayedKey, id); }

export const prefs = {
  get(name, fallback) {
    try { const all = JSON.parse(read(prefsKey) || '{}'); return name in all ? all[name] : fallback; }
    catch { return fallback; }
  },
  set(name, value) {
    let all = {};
    try { all = JSON.parse(read(prefsKey) || '{}'); } catch {}
    all[name] = value;
    write(prefsKey, JSON.stringify(all));
    window.dispatchEvent(new CustomEvent('cp-prefs', { detail: { name, value } }));
  },
};
