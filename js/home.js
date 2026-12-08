(async () => {
  const sagasEl = document.getElementById("sagas");
  const search = document.getElementById("search");
  let catalogue;
  try {
    catalogue = await CP.loadCatalogue();
  } catch (e) {
    sagasEl.innerHTML = `<p class="empty">${CP.esc(e.message)}</p>`;
    return;
  }

  function card(arc) {
    const p = CP.getProgress(arc.id);
    const available = !!arc.src;
    const pct = p && p.duration ? Math.min(100, (p.time / p.duration) * 100) : 0;
    const badge = !available
      ? `<span class="badge soon">Coming soon</span>`
      : p?.done ? `<span class="badge done">✓ Watched</span>` : "";
    const thumb = arc.poster
      ? `style="background-image:url('${CP.esc(arc.poster)}')"`
      : "";
    const initials = arc.title.split(/\s+/).map((w) => w[0]).join("").slice(0, 3);
    const tag = available ? "a" : "div";
    return `<${tag} class="card${available ? "" : " unavailable"}" ${available ? `href="/watch.html?arc=${encodeURIComponent(arc.id)}"` : ""}>
      <div class="thumb" ${thumb}>${arc.poster ? "" : CP.esc(initials)}</div>
      ${badge}
      <div class="body">
        <h3>${CP.esc(arc.title)}</h3>
        <div class="meta">${arc.manga ? "Ch. " + CP.esc(arc.manga) : ""}${arc.anime ? " · Ep. " + CP.esc(arc.anime) : ""}${p?.duration ? " · " + CP.fmt(p.duration) : ""}</div>
      </div>
      ${pct > 0 && !p.done ? `<div class="progress"><i style="width:${pct}%"></i></div>` : ""}
    </${tag}>`;
  }

  function render(filter = "") {
    const q = filter.trim().toLowerCase();
    const html = catalogue.sagas.map((saga) => {
      const arcs = saga.arcs
        .map((a) => ({ ...a, saga: saga.name }))
        .filter((a) => !q || a.title.toLowerCase().includes(q) || saga.name.toLowerCase().includes(q));
      if (!arcs.length) return "";
      return `<section class="saga"><h2>${CP.esc(saga.name)} Saga</h2><div class="grid">${arcs.map(card).join("")}</div></section>`;
    }).join("");
    sagasEl.innerHTML = html || `<p class="empty">No arcs match “${CP.esc(filter)}”.</p>`;

    // Continue watching: in-progress arcs, most recent first.
    const prog = CP.allProgress();
    const inProgress = catalogue.arcs
      .filter((a) => a.src && prog[a.id] && prog[a.id].time > 30 && !prog[a.id].done)
      .sort((a, b) => prog[b.id].at - prog[a.id].at)
      .slice(0, 6);
    const cont = document.getElementById("continue");
    cont.hidden = !inProgress.length || !!q;
    document.getElementById("continue-grid").innerHTML = inProgress.map(card).join("");
  }

  render();
  search.addEventListener("input", () => render(search.value));
})();
