# CanonPiece

One Piece cut to the manga's pace: each arc is one continuous release. Static site for Cloudflare Pages
with a small worker (`_worker.js`) that streams videos from R2. No build step.

- `index.html` + `home.js` — home page · `watch.html` + `app.js` — watch page · `about.html`
- `catalog.js` — every release (titles, chapters, runtime, video URLs). Optional fields are documented at the top.
- `player.js` + `player.css` — the video player (watch page only) · `styles.css` — everything else
- `cards.js` — release helpers · `ui.js` — icons, time format, arrow-key navigation · `watch-library.js` — saved progress and settings
- `fonts/` — self-hosted fonts · `thumbs/` — small copies of the release art · `_headers` — font caching
- `tools/build-arc.sh` — joins episode files into one HLS release with chapters, subtitles and preview thumbnails
- `storage.html` + `storage.js` + `storage.css` — private file storage (1 TB limit) · login and storage API are in `_worker.js`
- `DEPLOY.txt` — how to deploy

## Player
MP4 or HLS (with quality menu), chapter-split timeline with hover previews, soft subtitles drawn above the controls,
"Skip intro", Up next with autoplay, wide mode, fullscreen, picture-in-picture, lock-screen controls,
resumes where you stopped (saved per device), gamepad/TV remote support.

Keys: Space/K play · J/L ±10s · ←/→ ±5s · ↑/↓ volume · M mute · F fullscreen · T wide · C subtitles ·
P picture-in-picture · [ / ] previous/next chapter · S skip intro · , / . frame step (paused) · 0–9 jump · < / > speed · Shift+N next release

## Adding a release
Add it to `catalog.js`; the last entry is shown as the newest release, and links, saga counts and layout follow.
Make its small picture from the full-size one: `ffmpeg -i <image>.webp -vf scale=-2:360 -quality 76 thumbs/<id>.webp`.
The release notes in `about.html` are written by hand.

## Run locally
`python3 -m http.server` works for the pages; `/media/…` routes and `/storage` need `npx wrangler pages dev . --r2 MEDIA --binding SITE_PASSWORD=local-test-password`.
Bump `?v=34` in the HTML/JS imports when you change files so browsers pick up the new version.
