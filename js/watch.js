(async () => {
  const params = new URLSearchParams(location.search);
  const id = params.get("arc");
  const titleEl = document.getElementById("arc-title");

  let catalogue;
  try { catalogue = await CP.loadCatalogue(); }
  catch (e) { titleEl.textContent = e.message; return; }

  const idx = catalogue.arcs.findIndex((a) => a.id === id);
  if (idx < 0) { titleEl.textContent = "Arc not found"; return; }
  const arc = catalogue.arcs[idx];
  const findAvail = (from, step) => {
    for (let i = from; i >= 0 && i < catalogue.arcs.length; i += step) if (catalogue.arcs[i].src) return catalogue.arcs[i];
    return null;
  };
  const prev = findAvail(idx - 1, -1);
  const next = findAvail(idx + 1, 1);

  document.title = `${arc.title} · CanonPiece`;
  titleEl.textContent = arc.title;
  document.getElementById("arc-meta").textContent = [
    arc.saga + " Saga",
    arc.manga && "Manga ch. " + arc.manga,
    arc.anime && "Anime ep. " + arc.anime,
  ].filter(Boolean).join(" · ");
  document.getElementById("arc-desc").textContent = arc.description || "";

  const list = document.getElementById("chapter-list");
  const player = new CanonPlayer(document.getElementById("player"), {
    nextArc: next,
    onNext: (n) => (location.href = "/watch.html?arc=" + encodeURIComponent(n.id)),
    onEnded: () => CP.setDone(arc.id, true),
    onChapters: (chs) => {
      list.innerHTML = chs.length
        ? chs.map((c, i) => `<li data-i="${i}"><button type="button"><span>${CP.esc(c.title)}</span><time>${CP.fmt(c.start)}</time></button></li>`).join("")
        : `<li><button type="button" disabled><span>Single continuous episode</span></button></li>`;
    },
    onChapterChange: (i) => {
      list.querySelectorAll("li").forEach((li) => li.classList.toggle("active", +li.dataset.i === i));
    },
  });
  list.addEventListener("click", (e) => {
    const li = e.target.closest("li[data-i]");
    if (li) { player.seek(player.chapters[+li.dataset.i].start); player.v.play(); }
  });

  // Resume: ?t=123 in the URL wins, otherwise saved progress.
  const saved = CP.getProgress(arc.id);
  const startAt = params.has("t") ? parseFloat(params.get("t")) || 0 : saved && !saved.done ? saved.time : 0;
  await player.load(arc, { startAt });

  const markBtn = document.getElementById("mark-watched");
  const syncMark = () => (markBtn.textContent = CP.getProgress(arc.id)?.done ? "✓ Watched" : "Mark as watched");
  syncMark();
  markBtn.addEventListener("click", () => { CP.setDone(arc.id, !CP.getProgress(arc.id)?.done); syncMark(); });
  document.getElementById("restart").addEventListener("click", () => { player.seek(0); player.v.play(); });

  document.getElementById("nav-arcs").innerHTML = [
    prev && `<a href="/watch.html?arc=${encodeURIComponent(prev.id)}"><small>Previous arc</small>${CP.esc(prev.title)}</a>`,
    next && `<a href="/watch.html?arc=${encodeURIComponent(next.id)}"><small>Next arc</small>${CP.esc(next.title)}</a>`,
    `<a href="/"><small>Browse</small>All arcs</a>`,
  ].filter(Boolean).join("");
})();
