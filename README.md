# CanonPiece

One Piece cut to the manga's pace: each arc is one continuous release. Static site for Cloudflare Pages
with a small worker (`_worker.js`) that streams videos from R2. No build step.

- `index.html` + `home.js` — home page · `watch.html` + `app.js` — watch page · `about.html`
- `catalog.js` — every release (titles, chapters, runtime, video URLs). Optional fields are documented at the top.
- `player.js` — the video player · `styles.css` — all styles · `watch-library.js` — saved progress and settings
- `tools/build-arc.sh` — joins episode files into one HLS release with chapters, subtitles and preview thumbnails
- `DEPLOY.txt` — how to deploy

## Player
MP4 or HLS (with quality menu), chapter-split timeline with hover previews, soft subtitles drawn above the controls,
"Skip intro", Up next with autoplay, wide mode, fullscreen, picture-in-picture, lock-screen controls,
resumes where you stopped (saved per device), gamepad/TV remote support.

Keys: Space/K play · J/L ±10s · ←/→ ±5s · ↑/↓ volume · M mute · F fullscreen · T wide · C subtitles ·
P picture-in-picture · [ / ] previous/next chapter · S skip intro · , / . frame step (paused) · 0–9 jump · < / > speed · Shift+N next release

## Run locally
`python3 -m http.server` works for the pages; `/media/…` routes need `npx wrangler pages dev .` to run the worker.
Bump `?v=27` in the HTML/JS imports when you change files so browsers pick up the new version.
