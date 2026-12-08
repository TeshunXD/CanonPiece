// Shared helpers: catalogue loading and watch-progress storage.
const CP = (() => {
  const PROGRESS_KEY = "cp:progress";

  async function loadCatalogue() {
    const res = await fetch("/data/arcs.json", { cache: "no-cache" });
    if (!res.ok) throw new Error("Could not load arc list");
    const data = await res.json();
    const flat = [];
    data.sagas.forEach((saga) => saga.arcs.forEach((arc) => flat.push({ ...arc, saga: saga.name })));
    return { sagas: data.sagas, arcs: flat };
  }

  function allProgress() {
    try { return JSON.parse(localStorage.getItem(PROGRESS_KEY)) || {}; } catch { return {}; }
  }
  function getProgress(id) { return allProgress()[id] || null; }
  function setProgress(id, time, duration) {
    const all = allProgress();
    const done = duration > 0 && time / duration > 0.97;
    all[id] = { time: done ? 0 : time, duration, done: done || all[id]?.done || false, at: Date.now() };
    localStorage.setItem(PROGRESS_KEY, JSON.stringify(all));
  }
  function setDone(id, done) {
    const all = allProgress();
    all[id] = { ...(all[id] || { time: 0, duration: 0 }), done, at: Date.now() };
    localStorage.setItem(PROGRESS_KEY, JSON.stringify(all));
  }

  function fmt(sec) {
    if (!isFinite(sec) || sec < 0) sec = 0;
    sec = Math.floor(sec);
    const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60;
    return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(s).padStart(2, "0");
  }

  function esc(str) {
    return String(str ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  return { loadCatalogue, allProgress, getProgress, setProgress, setDone, fmt, esc };
})();
