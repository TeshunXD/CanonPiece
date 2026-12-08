// CanonPiece player: a custom HTML5/HLS video player built for long, single-file arcs.
// Features: HLS (hls.js) + MP4, segmented timeline with episode markers, hover previews
// (thumbnail sprite VTT), quality / audio / subtitle / speed menus, resume, theater,
// fullscreen, PiP, keyboard shortcuts, double-tap seek, "skip to next part" and up-next.
class CanonPlayer {
  constructor(root, opts) {
    this.root = root;
    this.opts = opts;
    this.chapters = [];
    this.thumbs = [];
    this.hls = null;
    this.hideTimer = null;
    this.build();
    this.bind();
  }

  static icons = {
    play: '<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>',
    pause: '<svg viewBox="0 0 24 24"><path d="M6 5h4v14H6zm8 0h4v14h-4z"/></svg>',
    back: '<svg viewBox="0 0 24 24"><path d="M11.99 5V1l-5 5 5 5V7c3.31 0 6 2.69 6 6s-2.69 6-6 6-6-2.69-6-6h-2c0 4.42 3.58 8 8 8s8-3.58 8-8-3.58-8-8-8z"/><text x="12" y="16" font-size="7" text-anchor="middle" font-family="sans-serif" font-weight="700">10</text></svg>',
    fwd: '<svg viewBox="0 0 24 24"><path d="M12.01 5V1l5 5-5 5V7c-3.31 0-6 2.69-6 6s2.69 6 6 6 6-2.69 6-6h2c0 4.42-3.58 8-8 8s-8-3.58-8-8 3.58-8 8-8z"/><text x="12" y="16" font-size="7" text-anchor="middle" font-family="sans-serif" font-weight="700">10</text></svg>',
    next: '<svg viewBox="0 0 24 24"><path d="M6 18l8.5-6L6 6v12zM16 6v12h2V6h-2z"/></svg>',
    vol: '<svg viewBox="0 0 24 24"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0 0 14 8v8a4.47 4.47 0 0 0 2.5-4zM14 3.23v2.06a7 7 0 0 1 0 13.42v2.06A9 9 0 0 0 14 3.23z"/></svg>',
    mute: '<svg viewBox="0 0 24 24"><path d="M16.5 12A4.5 4.5 0 0 0 14 8v2.18l2.45 2.45c.03-.2.05-.41.05-.63zM19 12c0 .94-.2 1.82-.54 2.64l1.51 1.51A8.8 8.8 0 0 0 21 12a9 9 0 0 0-7-8.77v2.06A7 7 0 0 1 19 12zM4.27 3L3 4.27 7.73 9H3v6h4l5 5v-6.73l4.25 4.25c-.67.52-1.42.93-2.25 1.18v2.06a9 9 0 0 0 3.69-1.81L19.73 21 21 19.73l-9-9L4.27 3zM12 4L9.91 6.09 12 8.18V4z"/></svg>',
    cc: '<svg viewBox="0 0 24 24"><path d="M19 4H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2zm-8 7H9.5v-.5h-2v3h2V13H11v1a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1v-4a1 1 0 0 1 1-1h3a1 1 0 0 1 1 1v1zm7 0h-1.5v-.5h-2v3h2V13H18v1a1 1 0 0 1-1 1h-3a1 1 0 0 1-1-1v-4a1 1 0 0 1 1-1h3a1 1 0 0 1 1 1v1z"/></svg>',
    gear: '<svg viewBox="0 0 24 24"><path d="M19.14 12.94a7.07 7.07 0 0 0 0-1.88l2.03-1.58a.49.49 0 0 0 .12-.61l-1.92-3.32a.49.49 0 0 0-.59-.22l-2.39.96a7.03 7.03 0 0 0-1.62-.94l-.36-2.54a.48.48 0 0 0-.48-.41h-3.84a.48.48 0 0 0-.47.41l-.36 2.54c-.59.24-1.13.56-1.62.94l-2.39-.96a.48.48 0 0 0-.59.22L2.74 8.87a.47.47 0 0 0 .12.61l2.03 1.58a7.07 7.07 0 0 0 0 1.88l-2.03 1.58a.49.49 0 0 0-.12.61l1.92 3.32c.12.22.37.29.59.22l2.39-.96c.5.38 1.03.7 1.62.94l.36 2.54c.05.24.24.41.48.41h3.84c.24 0 .44-.17.47-.41l.36-2.54c.59-.24 1.13-.56 1.62-.94l2.39.96c.22.08.47 0 .59-.22l1.92-3.32a.47.47 0 0 0-.12-.61l-2.01-1.58zM12 15.6A3.6 3.6 0 1 1 12 8.4a3.6 3.6 0 0 1 0 7.2z"/></svg>',
    pip: '<svg viewBox="0 0 24 24"><path d="M19 7h-8v6h8V7zm2-4H3a2 2 0 0 0-2 2v14c0 1.1.9 1.98 2 1.98h18c1.1 0 2-.88 2-1.98V5a2 2 0 0 0-2-2zm0 16.01H3V4.98h18v14.03z"/></svg>',
    theater: '<svg viewBox="0 0 24 24"><path d="M19 6H5a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2zm0 10H5V8h14v8z"/></svg>',
    fs: '<svg viewBox="0 0 24 24"><path d="M7 14H5v5h5v-2H7v-3zm-2-4h2V7h3V5H5v5zm12 7h-3v2h5v-5h-2v3zM14 5v2h3v3h2V5h-5z"/></svg>',
    fsExit: '<svg viewBox="0 0 24 24"><path d="M5 16h3v3h2v-5H5v2zm3-8H5v2h5V5H8v3zm6 11h2v-3h3v-2h-5v5zm2-11V5h-2v5h5V8h-3z"/></svg>',
  };

  build() {
    const I = CanonPlayer.icons;
    this.root.classList.add("cp-player");
    this.root.tabIndex = 0;
    this.root.innerHTML = `
      <video playsinline preload="metadata" crossorigin="anonymous"></video>
      <div class="cp-tap l"></div><div class="cp-tap r"></div>
      <div class="cp-top"><span class="cp-title"></span><small class="cp-sub"></small></div>
      <div class="cp-center"><div class="cp-spinner"></div><button class="cp-bigplay" aria-label="Play">${I.play}</button></div>
      <div class="cp-subs" aria-live="off"></div>
      <div class="cp-osd"></div>
      <div class="cp-message"><div><strong></strong><span></span></div></div>
      <button class="cp-skip" type="button"></button>
      <div class="cp-next"><small>Up next</small><strong></strong><div class="row"><button class="go" type="button">Play now</button><button class="cancel" type="button">Cancel</button></div></div>
      <div class="cp-menu" role="menu"></div>
      <div class="cp-controls">
        <div class="cp-bar-wrap">
          <div class="cp-bar"></div>
          <div class="cp-knob"></div>
          <div class="cp-preview"><div class="img"></div><div class="title"></div><div class="time"></div></div>
        </div>
        <div class="cp-row">
          <button class="cp-btn" data-act="play" aria-label="Play">${I.play}</button>
          <button class="cp-btn cp-hide-sm" data-act="back" aria-label="Back 10 seconds">${I.back}</button>
          <button class="cp-btn cp-hide-sm" data-act="fwd" aria-label="Forward 10 seconds">${I.fwd}</button>
          <button class="cp-btn" data-act="nextch" aria-label="Next episode marker">${I.next}</button>
          <div class="cp-volume">
            <button class="cp-btn" data-act="mute" aria-label="Mute">${I.vol}</button>
            <input type="range" min="0" max="1" step="0.02" value="1" aria-label="Volume">
          </div>
          <span class="cp-time">0:00 / 0:00</span>
          <span class="cp-chapter-name cp-hide-sm"></span>
          <span class="cp-spacer"></span>
          <button class="cp-btn" data-act="cc" aria-label="Subtitles" hidden>${I.cc}</button>
          <button class="cp-btn" data-act="settings" aria-label="Settings">${I.gear}</button>
          <button class="cp-btn cp-hide-sm" data-act="pip" aria-label="Picture in picture">${I.pip}</button>
          <button class="cp-btn cp-hide-sm" data-act="theater" aria-label="Theater mode">${I.theater}</button>
          <button class="cp-btn" data-act="fs" aria-label="Fullscreen">${I.fs}</button>
        </div>
      </div>`;
    const $ = (s) => this.root.querySelector(s);
    this.v = $("video");
    this.el = {
      bar: $(".cp-bar"), wrap: $(".cp-bar-wrap"), knob: $(".cp-knob"),
      preview: $(".cp-preview"), pImg: $(".cp-preview .img"), pTitle: $(".cp-preview .title"), pTime: $(".cp-preview .time"),
      time: $(".cp-time"), chName: $(".cp-chapter-name"), osd: $(".cp-osd"), menu: $(".cp-menu"),
      vol: $(".cp-volume input"), msg: $(".cp-message"), skip: $(".cp-skip"), next: $(".cp-next"),
      title: $(".cp-title"), sub: $(".cp-sub"), subs: $(".cp-subs"),
    };
    this.btn = {};
    this.root.querySelectorAll("[data-act]").forEach((b) => (this.btn[b.dataset.act] = b));
    if (!document.pictureInPictureEnabled) this.btn.pip.hidden = true;
  }

  // ---------- Loading ----------
  async load(arc, { startAt = 0 } = {}) {
    this.arc = arc;
    this.el.title.textContent = arc.title;
    this.el.sub.textContent = arc.saga ? arc.saga + " Saga" : "";
    if (arc.poster) this.v.poster = arc.poster;
    this.cancelNext();

    if (!arc.src) {
      this.showMessage("Coming soon", "This arc hasn't been uploaded yet.");
      return;
    }

    // Subtitles
    this.v.querySelectorAll("track").forEach((t) => t.remove());
    (arc.subtitles || []).forEach((s, i) => {
      const t = document.createElement("track");
      t.kind = "subtitles"; t.label = s.label || s.lang; t.srclang = s.lang || "en"; t.src = s.src;
      if (s.default || i === 0) t.default = true;
      this.v.appendChild(t);
    });
    this.btn.cc.hidden = !(arc.subtitles || []).length;
    const savedCC = localStorage.getItem("cp:cc");
    requestAnimationFrame(() => this.setSubtitle(savedCC === "off" ? -1 : 0));

    // Source
    const isHls = /\.m3u8(\?|$)/i.test(arc.src);
    if (isHls && !this.v.canPlayType("application/vnd.apple.mpegurl") && window.Hls?.isSupported()) {
      this.hls = new Hls({ maxBufferLength: 60, startPosition: startAt || -1 });
      this.hls.loadSource(arc.src);
      this.hls.attachMedia(this.v);
      this.hls.on(Hls.Events.ERROR, (_, d) => {
        if (!d.fatal) return;
        if (d.type === Hls.ErrorTypes.NETWORK_ERROR) this.hls.startLoad();
        else if (d.type === Hls.ErrorTypes.MEDIA_ERROR) this.hls.recoverMediaError();
        else this.showMessage("Playback error", "The video couldn't be loaded.");
      });
    } else {
      this.v.src = arc.src;
      if (startAt) this.v.addEventListener("loadedmetadata", () => (this.v.currentTime = startAt), { once: true });
    }

    // Restore volume / speed
    const vol = parseFloat(localStorage.getItem("cp:vol") ?? "1");
    this.v.volume = isNaN(vol) ? 1 : vol;
    this.v.muted = localStorage.getItem("cp:muted") === "1";
    this.v.playbackRate = parseFloat(localStorage.getItem("cp:rate") || "1");

    // Chapters (episode markers) + thumbnails
    this.chapters = await this.resolveChapters(arc.chapters);
    this.thumbs = arc.thumbnails ? await this.loadThumbs(arc.thumbnails) : [];
    this.renderBar();
  }

  async resolveChapters(ch) {
    let list = ch;
    try {
      if (typeof ch === "string" && ch) list = await (await fetch(ch)).json();
    } catch { list = []; }
    return (Array.isArray(list) ? list : [])
      .map((c) => ({ start: +c.start || 0, title: c.title || "" , skip: !!c.skip }))
      .sort((a, b) => a.start - b.start);
  }

  async loadThumbs(url) {
    try {
      const text = await (await fetch(url)).text();
      const base = url.replace(/[^/]*$/, "");
      const out = [];
      const re = /([\d:.]+)\s+-->\s+([\d:.]+)\s*\n([^\n]+)/g;
      let m;
      while ((m = re.exec(text))) {
        const [file, frag] = m[3].trim().split("#xywh=");
        const [x, y, w, h] = (frag || "0,0,0,0").split(",").map(Number);
        out.push({ start: this.parseTs(m[1]), end: this.parseTs(m[2]), url: /^https?:|^\//.test(file) ? file : base + file, x, y, w, h });
      }
      return out;
    } catch { return []; }
  }
  parseTs(ts) {
    return ts.split(":").reduce((acc, p) => acc * 60 + parseFloat(p), 0);
  }

  // ---------- Timeline ----------
  get duration() { return this.v.duration || 0; }

  renderBar() {
    const d = this.duration;
    this.el.bar.innerHTML = "";
    const starts = this.chapters.length && d ? this.chapters.map((c) => c.start) : [0];
    if (starts[0] !== 0) starts.unshift(0);
    this.segs = starts.map((s, i) => {
      const end = i + 1 < starts.length ? starts[i + 1] : d || 1;
      const div = document.createElement("div");
      div.className = "cp-seg";
      div.style.flex = `${Math.max(end - s, 0.0001)} 1 0`;
      div.innerHTML = '<div class="buf"></div><div class="hover"></div><div class="played"></div>';
      this.el.bar.appendChild(div);
      return { start: s, end, el: div, buf: div.firstChild, hover: div.children[1], played: div.lastChild };
    });
    this.updateProgress();
    this.opts.onChapters?.(this.chapters);
  }

  fillSegs(time, key) {
    if (!this.segs) return;
    for (const s of this.segs) {
      const pct = time <= s.start ? 0 : time >= s.end ? 100 : ((time - s.start) / (s.end - s.start)) * 100;
      s[key].style.width = pct + "%";
    }
  }

  updateProgress() {
    const t = this.v.currentTime, d = this.duration;
    this.fillSegs(t, "played");
    this.el.knob.style.left = d ? (t / d) * 100 + "%" : "0";
    this.el.time.textContent = `${CP.fmt(t)} / ${CP.fmt(d)}`;
    const ch = this.currentChapter(t);
    if (ch !== this._lastCh) {
      this._lastCh = ch;
      this.el.chName.textContent = ch ? "• " + ch.title : "";
      this.opts.onChapterChange?.(ch ? this.chapters.indexOf(ch) : -1);
    }
    // "Skip" button for chapters flagged skip (e.g. an opening/recap someone left in)
    if (ch?.skip) {
      this.el.skip.textContent = `Skip ${ch.title} ›`;
      this.el.skip.classList.add("show");
    } else this.el.skip.classList.remove("show");
  }

  updateBuffered() {
    const b = this.v.buffered;
    let end = 0;
    for (let i = 0; i < b.length; i++) if (b.start(i) <= this.v.currentTime + 1) end = Math.max(end, b.end(i));
    this.fillSegs(end, "buf");
  }

  currentChapter(t) {
    let cur = null;
    for (const c of this.chapters) if (c.start <= t + 0.25) cur = c;
    return cur;
  }

  timeFromEvent(e) {
    const r = this.el.bar.getBoundingClientRect();
    const x = (e.touches ? e.touches[0].clientX : e.clientX) - r.left;
    return { t: Math.min(Math.max(x / r.width, 0), 1) * this.duration, x: Math.min(Math.max(x, 0), r.width), w: r.width };
  }

  showPreview(e) {
    const { t, x, w } = this.timeFromEvent(e);
    const half = this.thumbs.length ? 90 : 60;
    this.el.preview.style.left = Math.min(Math.max(x, half), w - half) + "px";
    this.el.pTime.textContent = CP.fmt(t);
    this.el.pTitle.textContent = this.currentChapter(t)?.title || "";
    this.fillSegs(t, "hover");
    const th = this.thumbs.find((s) => t >= s.start && t < s.end);
    this.el.preview.classList.toggle("has-img", !!th);
    if (th) {
      const scale = 176 / (th.w || 176);
      this.el.pImg.style.backgroundImage = `url("${th.url}")`;
      this.el.pImg.style.backgroundPosition = `-${th.x * scale}px -${th.y * scale}px`;
      this.el.pImg.style.backgroundSize = th.sheetW ? `${th.sheetW * scale}px auto` : "";
      if (!th.sheetW) this.measureSheet(th, scale);
      this.el.pImg.style.height = (th.h || 99) * scale + "px";
    }
  }
  measureSheet(th, scale) {
    // Sprite sheets need their natural width to scale correctly; measure once per sheet.
    this._sheets ||= {};
    if (this._sheets[th.url]) { th.sheetW = this._sheets[th.url]; return; }
    const img = new Image();
    img.onload = () => {
      this._sheets[th.url] = img.naturalWidth;
      this.thumbs.forEach((s) => s.url === th.url && (s.sheetW = img.naturalWidth));
    };
    img.src = th.url;
  }

  // ---------- Controls ----------
  togglePlay() { this.v.paused || this.v.ended ? this.v.play() : this.v.pause(); }
  seek(t) {
    this.v.currentTime = Math.min(Math.max(t, 0), this.duration || 0);
    this.updateProgress();
  }
  seekBy(dt) { this.seek(this.v.currentTime + dt); this.osd((dt > 0 ? "+" : "−") + Math.abs(dt) + "s"); }
  nextChapter() {
    const n = this.chapters.find((c) => c.start > this.v.currentTime + 0.5);
    if (n) { this.seek(n.start); this.osd(n.title); }
  }
  prevChapter() {
    const t = this.v.currentTime;
    const prev = [...this.chapters].reverse().find((c) => c.start < t - 3);
    this.seek(prev ? prev.start : 0);
    if (prev) this.osd(prev.title);
  }
  setVolume(v) {
    this.v.volume = Math.min(Math.max(v, 0), 1);
    this.v.muted = this.v.volume === 0;
    this.osd("Volume " + Math.round(this.v.volume * 100) + "%");
  }
  setRate(r) {
    this.v.playbackRate = r;
    localStorage.setItem("cp:rate", r);
    this.osd(r + "×");
  }
  subtitleTracks() { return [...this.v.textTracks].filter((t) => t.kind === "subtitles" || t.kind === "captions"); }
  setSubtitle(idx) {
    this.subtitleTracks().forEach((t, i) => {
      // "hidden" = cues load and fire events but the browser doesn't draw them; we draw them ourselves.
      t.mode = i === idx ? "hidden" : "disabled";
      if (!t._cpBound) {
        t._cpBound = true;
        t.addEventListener("cuechange", () => t.mode === "hidden" && this.renderCues(t));
      }
    });
    this.el.subs.innerHTML = "";
    this.activeSub = idx;
    this.btn.cc.classList.toggle("on", idx >= 0);
    localStorage.setItem("cp:cc", idx >= 0 ? "on" : "off");
  }
  renderCues(t) {
    this.el.subs.innerHTML = [...(t.activeCues || [])]
      .map((c) => `<span>${CP.esc(c.text).replace(/&lt;(\/?)(i|b|u)&gt;/g, "<$1$2>").replace(/\n/g, "<br>")}</span>`)
      .join("<br>");
  }
  toggleSubs() {
    const tracks = this.subtitleTracks();
    if (!tracks.length) return;
    const on = this.activeSub >= 0;
    this.setSubtitle(on ? -1 : 0);
    this.osd(on ? "Subtitles off" : "Subtitles on");
  }
  toggleFullscreen() {
    if (document.fullscreenElement) document.exitFullscreen();
    else if (this.root.requestFullscreen) this.root.requestFullscreen();
    else if (this.v.webkitEnterFullscreen) this.v.webkitEnterFullscreen(); // iOS
  }
  async togglePip() {
    try {
      if (document.pictureInPictureElement) await document.exitPictureInPicture();
      else await this.v.requestPictureInPicture();
    } catch {}
  }
  toggleTheater() {
    const on = document.body.classList.toggle("theater");
    this.btn.theater.classList.toggle("on", on);
    localStorage.setItem("cp:theater", on ? "1" : "0");
  }

  osd(text) {
    this.el.osd.textContent = text;
    this.el.osd.classList.add("show");
    clearTimeout(this._osdT);
    this._osdT = setTimeout(() => this.el.osd.classList.remove("show"), 700);
  }
  showMessage(title, body) {
    this.el.msg.querySelector("strong").textContent = title;
    this.el.msg.querySelector("span").textContent = body;
    this.el.msg.classList.add("show");
  }

  // ---------- Settings menu ----------
  openMenu(page = "root") {
    const m = this.el.menu;
    const item = (label, value, act, sel) =>
      `<button type="button" data-m="${act}" class="${sel ? "sel" : ""}"><span>${CP.esc(label)}</span><span>${CP.esc(value ?? "")}</span></button>`;
    let html = "";
    if (page === "root") {
      const lvl = this.hls ? (this.hls.autoLevelEnabled ? "Auto" : this.levelName(this.hls.currentLevel)) : "Source";
      const sub = this.subtitleTracks()[this.activeSub];
      html += item("Speed", this.v.playbackRate === 1 ? "Normal" : this.v.playbackRate + "×", "page:speed");
      if (this.hls?.levels?.length > 1) html += item("Quality", lvl, "page:quality");
      if (this.hls?.audioTracks?.length > 1) html += item("Audio", this.hls.audioTracks[this.hls.audioTrack]?.name, "page:audio");
      if (this.subtitleTracks().length) html += item("Subtitles", sub ? sub.label : "Off", "page:subs");
      if (this.chapters.length) html += item("Episodes", this.chapters.length, "page:chapters");
      html += item("Autoplay next arc", this.autoNext ? "On" : "Off", "autonext");
    } else {
      html += `<button type="button" class="head" data-m="page:root"><span>‹ Back</span><span></span></button>`;
      if (page === "speed")
        [0.5, 0.75, 1, 1.25, 1.5, 1.75, 2].forEach((r) => (html += item(r === 1 ? "Normal" : r + "×", "", "rate:" + r, this.v.playbackRate === r)));
      if (page === "quality") {
        html += item("Auto", "", "level:-1", this.hls.autoLevelEnabled);
        this.hls.levels
          .map((l, i) => ({ l, i }))
          .sort((a, b) => b.l.height - a.l.height)
          .forEach(({ i }) => (html += item(this.levelName(i), "", "level:" + i, !this.hls.autoLevelEnabled && this.hls.currentLevel === i)));
      }
      if (page === "audio")
        this.hls.audioTracks.forEach((a, i) => (html += item(a.name || a.lang || "Track " + (i + 1), "", "audio:" + i, this.hls.audioTrack === i)));
      if (page === "subs") {
        const tracks = this.subtitleTracks();
        html += item("Off", "", "sub:-1", this.activeSub < 0);
        tracks.forEach((t, i) => (html += item(t.label || t.language, "", "sub:" + i, this.activeSub === i)));
      }
      if (page === "chapters")
        this.chapters.forEach((c, i) => (html += item(c.title, CP.fmt(c.start), "ch:" + i, this.currentChapter(this.v.currentTime) === c)));
    }
    m.innerHTML = html;
    m.classList.add("show");
  }
  closeMenu() { this.el.menu.classList.remove("show"); }
  levelName(i) {
    const l = this.hls?.levels?.[i];
    return l ? (l.height ? l.height + "p" : Math.round(l.bitrate / 1000) + " kbps") : "Auto";
  }
  menuAction(act) {
    const [k, v] = act.split(":");
    if (k === "page") return this.openMenu(v);
    if (k === "rate") this.setRate(parseFloat(v));
    if (k === "level") this.hls.currentLevel = parseInt(v, 10);
    if (k === "audio") this.hls.audioTrack = parseInt(v, 10);
    if (k === "sub") this.setSubtitle(parseInt(v, 10));
    if (k === "ch") this.seek(this.chapters[+v].start);
    if (k === "autonext") {
      this.autoNext = !this.autoNext;
      localStorage.setItem("cp:autonext", this.autoNext ? "1" : "0");
      return this.openMenu("root");
    }
    this.closeMenu();
  }

  // ---------- Up next ----------
  showNext() {
    const next = this.opts.nextArc;
    if (!next) return;
    this.el.next.querySelector("strong").textContent = next.title;
    this.el.next.classList.add("show");
    if (!this.autoNext) return;
    let n = 10;
    const go = this.el.next.querySelector(".go");
    go.textContent = `Play now (${n})`;
    this._nextT = setInterval(() => {
      n--;
      go.textContent = `Play now (${n})`;
      if (n <= 0) { this.cancelNext(); this.opts.onNext?.(next); }
    }, 1000);
  }
  cancelNext() {
    clearInterval(this._nextT);
    this.el.next.classList.remove("show");
    this.el.next.querySelector(".go").textContent = "Play now";
  }

  // ---------- UI visibility ----------
  poke() {
    this.root.classList.remove("hide-ui");
    clearTimeout(this.hideTimer);
    if (!this.v.paused && !this.el.menu.classList.contains("show"))
      this.hideTimer = setTimeout(() => this.root.classList.add("hide-ui"), 2800);
  }

  // ---------- Events ----------
  bind() {
    const v = this.v, I = CanonPlayer.icons;
    this.autoNext = localStorage.getItem("cp:autonext") !== "0";
    if (localStorage.getItem("cp:theater") === "1") { document.body.classList.add("theater"); this.btn.theater.classList.add("on"); }

    const setPlayIcon = () => {
      this.btn.play.innerHTML = v.paused ? I.play : I.pause;
      this.btn.play.setAttribute("aria-label", v.paused ? "Play" : "Pause");
    };
    v.addEventListener("play", () => { this.root.classList.add("started"); this.el.msg.classList.remove("show"); setPlayIcon(); this.poke(); });
    v.addEventListener("pause", () => { setPlayIcon(); this.poke(); this.save(true); });
    v.addEventListener("timeupdate", () => { this.updateProgress(); this.save(); });
    v.addEventListener("progress", () => this.updateBuffered());
    v.addEventListener("loadedmetadata", () => this.renderBar());
    v.addEventListener("durationchange", () => this.renderBar());
    v.addEventListener("waiting", () => this.root.classList.add("loading"));
    v.addEventListener("seeking", () => this.root.classList.add("loading"));
    ["playing", "seeked", "canplay"].forEach((e) => v.addEventListener(e, () => this.root.classList.remove("loading")));
    v.addEventListener("ended", () => { this.save(true); this.opts.onEnded?.(); this.showNext(); });
    v.addEventListener("volumechange", () => {
      this.btn.mute.innerHTML = v.muted || v.volume === 0 ? I.mute : I.vol;
      this.el.vol.value = v.muted ? 0 : v.volume;
      localStorage.setItem("cp:vol", v.volume);
      localStorage.setItem("cp:muted", v.muted ? "1" : "0");
    });
    v.addEventListener("error", () => this.showMessage("Playback error", "The video couldn't be loaded."));
    window.addEventListener("pagehide", () => this.save(true));
    document.addEventListener("visibilitychange", () => document.hidden && this.save(true));

    // Buttons
    const actions = {
      play: () => this.togglePlay(), back: () => this.seekBy(-10), fwd: () => this.seekBy(10),
      nextch: () => this.nextChapter(), mute: () => (v.muted = !v.muted), cc: () => this.toggleSubs(),
      settings: () => (this.el.menu.classList.contains("show") ? this.closeMenu() : this.openMenu()),
      pip: () => this.togglePip(), theater: () => this.toggleTheater(), fs: () => this.toggleFullscreen(),
    };
    Object.entries(this.btn).forEach(([k, b]) => b.addEventListener("click", (e) => { e.stopPropagation(); actions[k]?.(); }));
    this.root.querySelector(".cp-bigplay").addEventListener("click", () => v.play());
    this.el.chName.addEventListener("click", () => this.openMenu("chapters"));
    this.el.vol.addEventListener("input", () => { v.volume = +this.el.vol.value; v.muted = v.volume === 0; });
    this.el.menu.addEventListener("click", (e) => {
      e.stopPropagation();
      const b = e.target.closest("[data-m]");
      if (b) this.menuAction(b.dataset.m);
    });
    this.el.skip.addEventListener("click", (e) => { e.stopPropagation(); this.nextChapter(); });
    this.el.next.querySelector(".go").addEventListener("click", (e) => { e.stopPropagation(); this.cancelNext(); this.opts.onNext?.(this.opts.nextArc); });
    this.el.next.querySelector(".cancel").addEventListener("click", (e) => { e.stopPropagation(); this.cancelNext(); });

    document.addEventListener("fullscreenchange", () => {
      this.btn.fs.innerHTML = document.fullscreenElement ? I.fsExit : I.fs;
    });

    // Click video to play/pause, double-click for fullscreen (desktop)
    let clickT;
    v.addEventListener("click", () => {
      if (this.el.menu.classList.contains("show")) return this.closeMenu();
      clearTimeout(clickT);
      clickT = setTimeout(() => this.togglePlay(), 200);
    });
    v.addEventListener("dblclick", () => { clearTimeout(clickT); this.toggleFullscreen(); });

    // Mobile: double-tap left/right edges to seek, single tap toggles UI
    this.root.querySelectorAll(".cp-tap").forEach((zone) => {
      let last = 0, single;
      zone.addEventListener("pointerup", (e) => {
        if (e.pointerType === "mouse") { // mouse behaves like a video click
          clearTimeout(clickT);
          clickT = setTimeout(() => this.togglePlay(), 200);
          if (performance.now() - last < 300) { clearTimeout(clickT); this.toggleFullscreen(); }
          last = performance.now();
          return;
        }
        const now = performance.now();
        if (now - last < 300) { clearTimeout(single); this.seekBy(zone.classList.contains("l") ? -10 : 10); }
        else single = setTimeout(() => (this.root.classList.contains("hide-ui") ? this.poke() : this.root.classList.add("hide-ui")), 300);
        last = now;
      });
    });

    // Scrubbing
    const wrap = this.el.wrap;
    let dragging = false, wasPaused = true;
    const move = (e) => { this.showPreview(e); if (dragging) this.seek(this.timeFromEvent(e).t); };
    wrap.addEventListener("pointermove", move);
    wrap.addEventListener("pointerleave", () => !dragging && this.fillSegs(0, "hover"));
    wrap.addEventListener("pointerdown", (e) => {
      dragging = true; wasPaused = v.paused; v.pause();
      wrap.classList.add("dragging"); wrap.setPointerCapture(e.pointerId); move(e);
    });
    const end = (e) => {
      if (!dragging) return;
      dragging = false; wrap.classList.remove("dragging"); this.fillSegs(0, "hover");
      this.seek(this.timeFromEvent(e).t);
      if (!wasPaused) v.play();
    };
    wrap.addEventListener("pointerup", end);
    wrap.addEventListener("pointercancel", end);

    // Auto-hide
    this.root.addEventListener("pointermove", () => this.poke());
    this.root.addEventListener("mouseleave", () => !v.paused && this.root.classList.add("hide-ui"));

    // Keyboard (works anywhere on the page unless typing in a field)
    document.addEventListener("keydown", (e) => {
      if (e.target.closest("input, textarea, select, [contenteditable]") || e.ctrlKey || e.metaKey || e.altKey) return;
      const k = e.key;
      const map = {
        " ": () => this.togglePlay(), k: () => this.togglePlay(), K: () => this.togglePlay(),
        j: () => this.seekBy(-10), l: () => this.seekBy(10), J: () => this.seekBy(-10), L: () => this.seekBy(10),
        ArrowLeft: () => this.seekBy(-5), ArrowRight: () => this.seekBy(5),
        ArrowUp: () => this.setVolume(v.volume + 0.05), ArrowDown: () => this.setVolume(v.volume - 0.05),
        m: () => (v.muted = !v.muted), M: () => (v.muted = !v.muted),
        f: () => this.toggleFullscreen(), F: () => this.toggleFullscreen(),
        t: () => this.toggleTheater(), T: () => this.toggleTheater(),
        c: () => this.toggleSubs(), C: () => this.toggleSubs(),
        p: () => this.togglePip(), P: () => this.togglePip(),
        N: () => this.nextChapter(), B: () => this.prevChapter(),
        ">": () => this.setRate(Math.min(+(v.playbackRate + 0.25).toFixed(2), 2)),
        "<": () => this.setRate(Math.max(+(v.playbackRate - 0.25).toFixed(2), 0.25)),
        ",": () => v.paused && this.seek(v.currentTime - 1 / 24),
        ".": () => v.paused && this.seek(v.currentTime + 1 / 24),
        Home: () => this.seek(0), End: () => this.seek(this.duration - 1),
        Escape: () => this.closeMenu(),
      };
      if (/^[0-9]$/.test(k)) { this.seek((this.duration * +k) / 10); e.preventDefault(); this.poke(); return; }
      if (map[k]) { map[k](); e.preventDefault(); this.poke(); }
    });

    // Media Session (lock screen / headphone controls)
    if ("mediaSession" in navigator) {
      navigator.mediaSession.setActionHandler("seekbackward", () => this.seekBy(-10));
      navigator.mediaSession.setActionHandler("seekforward", () => this.seekBy(10));
      navigator.mediaSession.setActionHandler("nexttrack", () => this.nextChapter());
      navigator.mediaSession.setActionHandler("previoustrack", () => this.prevChapter());
    }
    v.addEventListener("play", () => {
      if ("mediaSession" in navigator && this.arc)
        navigator.mediaSession.metadata = new MediaMetadata({
          title: this.arc.title, artist: "CanonPiece", album: (this.arc.saga || "") + " Saga",
          artwork: this.arc.poster ? [{ src: this.arc.poster }] : [],
        });
    });
  }

  save(force = false) {
    if (!this.arc?.src || !this.duration) return;
    const now = Date.now();
    if (!force && now - (this._saved || 0) < 5000) return;
    this._saved = now;
    CP.setProgress(this.arc.id, this.v.currentTime, this.duration);
  }
}
