# CanonPiece

A static site (works on Cloudflare Pages, no build step) where every arc is **one continuous episode**
played in a custom player.

## What's in it

| Path | What it does |
|---|---|
| `index.html`, `js/home.js` | Arc browser grouped by saga, with search, "Continue watching", progress bars and watched badges |
| `watch.html`, `js/watch.js` | Watch page: player, episode list, previous/next arc |
| `js/player.js`, `css/player.css` | The player (see below) |
| `data/arcs.json` | The catalogue. **Fill in `src` etc. for each arc.** Arcs with no `src` show as "Coming soon" |
| `tools/build-arc.sh` | Joins an arc's parts into one HLS stream with episode markers, subtitles, hover thumbnails and a poster |

### Player features
- HLS (`.m3u8`, via hls.js) or plain MP4/WebM
- Timeline split into **episode segments**, with the current episode's name shown and an episode list beside the player
- Hover previews with **thumbnail** + episode name + time
- Settings menu: speed (0.5–2×), quality (for multi-bitrate HLS), audio track, subtitles, jump to episode, autoplay next arc
- **Resumes where you left off** (saved in the browser), marks arcs as watched, "Up next" countdown at the end
- Theater mode, fullscreen, picture-in-picture, lock-screen/headphone controls
- Keyboard: Space/K, J/L, arrows, M, F, T, C, P, Shift+N / Shift+B (next/prev episode), `<` `>` speed, `,` `.` frame step, 0–9 jump to %
- Mobile: double-tap the left or right side to seek ±10s
- Optional `"skip": true` on a chapter shows a "Skip …" button for that section
- `?t=SECONDS` in the URL starts at that time

## Adding an arc

Video files are far too large for Pages (25 MiB per file), so store them in **Cloudflare R2**
(free egress) and keep only the site on Pages.

1. **Build the arc** (needs `ffmpeg`):
   ```bash
   tools/build-arc.sh romance-dawn "parts/Romance Dawn 01.mkv" "parts/Romance Dawn 02.mkv" ...
   # add --encode if the parts aren't all H.264/AAC (e.g. HEVC), or have different resolutions
   ```
   This writes `out/romance-dawn/` with the stream, `chapters.json`, `subs.en.vtt`, `thumbs.vtt` + sprites and `poster.jpg`.
   Edit the titles in `chapters.json` if you like ("Part 1" → "Episode 1 – Romance Dawn").

2. **Upload to R2**: create a bucket, connect a custom domain or enable the r2.dev URL, then upload the folder, for example with rclone:
   ```bash
   rclone copy out/romance-dawn r2:canonpiece-media/romance-dawn
   ```

3. **Allow the site to read it (CORS)**. In R2 → bucket → Settings → CORS policy:
   ```json
   [{ "AllowedOrigins": ["https://canonpiece.pages.dev"], "AllowedMethods": ["GET", "HEAD"], "AllowedHeaders": ["*"], "MaxAgeSeconds": 86400 }]
   ```

4. **Fill in `data/arcs.json`** for that arc (the script prints these lines):
   ```json
   "src": "https://media.example.com/romance-dawn/index.m3u8",
   "poster": "https://media.example.com/romance-dawn/poster.jpg",
   "thumbnails": "https://media.example.com/romance-dawn/thumbs.vtt",
   "chapters": "https://media.example.com/romance-dawn/chapters.json",
   "subtitles": [{ "label": "English", "lang": "en", "src": "https://media.example.com/romance-dawn/subs.en.vtt" }]
   ```
   `chapters` can also be written straight into the JSON: `[{ "start": 0, "title": "Episode 1" }, ...]`.
   A single `.mp4` URL in `src` works too.

5. Commit and push. Pages redeploys on its own.

## Run locally
```bash
python3 -m http.server 8000   # then open http://localhost:8000
```

## Cloudflare Pages settings
Framework preset: *None*, build command: *(empty)*, output directory: `/`.
