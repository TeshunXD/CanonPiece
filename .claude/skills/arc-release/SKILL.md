---
name: arc-release
description: Build a CanonPiece arc release (a One Pace-style cut of several anime episodes into one continuous subbed MP4 under 300 MB) and check its cuts, joins, pacing and Japanese-audio sync. Use when the owner hands over episodes for a new arc (Syrup Village, Baratie, …), asks to re-cut or fix an existing arc, or asks about cut points, transitions, recaps, runtime or audio sync.
---

# Arc release

You cannot hear the sound or feel a scene drag, and the owner can't always watch the whole cut for you. So nothing here is decided by "looks fine":
every edit passes measured gates first, and what the gates can't judge is said plainly in the hand-over.

## What the owner wants
- **Paced tighter than One Pace** over the same chapters, and manga accurate. Being in the manga is not a reason to keep a shot: the anime stretches one
  panel into ten seconds. WCI 03 was rejected at 1:48:40 for this and re-cut to 1:24:25.
- Japanese audio, English subs burned in, sync exact (0 ms aim, 100 ms is the limit). Never guess offsets.
- Opening once at the start. No recaps, title cards, eyecatches, previews or ending song. End on "To be continued" with "Edited by Teshun" at middle right.
- Smooth joins. The model to copy is WCI 02 at 6:37: the music ends by itself and the next scene starts quietly.
- Under 300 MB. Current format: AV1 10-bit 1080p (SVT preset 8, CRF about 57, 54 for fast fights against sky) and Opus 80k. Arcs before
  Whole Cake Island are H.264 720p with AAC; keep that only when fixing those.
- Right first time, and quick. Settle the edit completely before encoding; encoding is the slow part.

## Order of work
1. **Sources.** Drive files: `curl -L "https://drive.usercontent.google.com/download?id=ID&export=download&confirm=t"`. Then for each episode
   `python3 tools/arc-kit/pace.py prep WORK EP VIDEO SUBS.ass`.
2. **Manga plan.** Read the chapter pages and list the scenes. Mark what is anime-only.
3. **First edit.** Copy `build_wci03.py`, `subs_wci03.py`, `encode_wci03.py` and `verify_wci03.py` from `tools/whole-cake-island/`. SEGS rows are
   `(ep, start, end, label, sound before, sound after, fade-in, fade-out)` in decoded frames. Measure LATE for each episode.
4. **Pacing gate** (below), 5. **Join gate**, 6. **Story gate**. Repeat until all three pass.
7. **Encode**, then `verify_*.py`: frame count exact, picture shift 0, sound within 3 ms, no unexplained stray frames, under 300 MB, plays in Chromium.
8. **Ship:** copy to `dist/`, update `catalog.js` (duration, runtime, chapters, introEnd), bump `?v=`, rebuild the zip, commit, push, send both files.

## Pacing gate
Run from the folder that holds the build module: `python3 ../arc-kit/pace.py drag WORK MODULE`
- It ranks the slowest stretches by output time. `pace.py trims WORK MODULE 40` proposes whole-shot trims with clean joins and draws `trims.jpg`
  (green = what stays on each side). **Look at the sheet**, then `apply_edit.py WORK MODULE trims 1,2,5` for the good ones. Repeat until what is
  left is worth keeping.
- Drop: stares, reaction rows, scenery pans, running, crowds, a shot shown before. Keep: impacts, reveals, entrances, the shot a later line refers to,
  and anything drawn as its own panel.
- **Runtime:** find One Pace's runtime for the chapters and subtract its openings and endings. Ours must be shorter. If its files are available, match them
  (`tools/pacing/`) and review everything they drop. They also move scenes, which shows up as a false drop: check any drop over 20 s on the manga page.
- **How far to trust it:** the model learned from what One Pace trimmed in eps 792-798. On episodes it hadn't seen, it ranked a trimmed shot above a kept
  one about 66% of the time, and 42% of its worst 5% was footage One Pace trimmed (17% by chance). It is good at pointing, not at deciding: never cut
  from its score without looking. Retrain with new labels when there is another reference.

## Join gate
Render the sound first (`MODULE.py audio`), then `pace.py joins WORK MODULE master.wav`. It compares each join with the show's own shot changes, so a normal
quiet-to-loud scene change passes. Pass = close to the number it says chance alone would give (about 5% of joins).
- For the rest: `softjoins.py WORK MODULE`, then `apply_edit.py WORK MODULE soft`, render and run again. It changes sound only and never covers a line.
- Still rough? Move the edge to a shot change with quieter music, or put the footage back if it is under about 2.6 s.
- Accept a remaining flag only with a reason: new scene after silence, or a hit landing on purpose.
- `joinscore.py` is the older check. It flagged 79 joins on an edit where this one flagged 15; use it only for detail on one join.

## Story gate
- Read the dialogue of everything removed. No manga line lost, no spoken line cut in half (`subs_*.py` prints clipped ones), nothing left that refers to a
  removed scene.
- Every manga scene in the plan is in the edit, or its absence is listed for the owner.

## Hand-over
Say: runtime next to One Pace's, how many stretches and joins are still flagged, what was left out, and the 3 to 5 timestamps most worth a look, so the
owner can check in two minutes instead of watching it all. Never say it was "watched" or "listened to". If they send a timestamp, treat it as the truth
over any score, fix it, and add what it taught to the pitfalls.

## Older tools (`tools/arc-kit/arckit.py`)
Needs `pip install faster-whisper` for word timings. Useful for finding recaps and for a close look at one spot.

| command | use it for |
|---|---|
| `scan EP --prev PREV_EP --subs EP.s4.ass` | first look at each episode: chapters, recap ranges, frozen holds, long silences |
| `sync EP` | eng−jpn gap D in 20 s windows; spot where it changes |
| `cutpoint EP T --side out\|in --offset MS --subs …` | choose the exact frame for a segment edge |
| `listen EP T0 T1 --offset MS --subs …` | "hear" a stretch: word timings, levels, PNG spectrogram + frames + subtitle bars |
| `joins SEGMENTS.py --png --suggest` | check every join as it will play; one PNG card per join |
| `dups SEGMENTS.py` | footage that plays twice in the edit |

Read the PNGs with the Read tool. The red line is the join, green bars are spoken words, the blue strip is loudness. The H.264 arcs were built with
`tools/orange-town/` (`segments_ot.py`, `encode_ot.sh`, `rebuild_audio_ot.py`, `verify_ot.py`). Those releases have a second audio track that runs 1184 ms early:
jpn_offset = 1184 + D, with D from `sync` for each part.

## Pitfalls already hit
- Aligning jpn to the English track instead of the picture moved the opening sound the wrong way (RD).
- Clips cut at non-frame-aligned times start a frame late on MP4s with negative CTS: snap to the frame grid.
- Mismatched clip audio/video lengths drift at concat joins: give each segment exactly frames × 2002 samples.
- Bookkeeping: OFFSETS/D lists must line up with SEGS indices; print the per-segment table before encoding.
- `listen`/`cutpoint --subs` take this episode's files only; pointing them at a whole folder mixes episodes.
- Orange Town ep 6 starts ~70 ms into the tail of the line "でかっぱなー!" (found afterwards by `joins`);
  start ≥ 148.98 would avoid it.
- Episode 17 (Syrup Village) puts full dialogue on subtitle track 3 and restyled signs on track 6, unlike
  episodes 9-16 (tracks 4 and 3). Pick tracks by their title or line count, not by index.
- `-map 0:m:language:jpn` also matches subtitle streams tagged jpn; select audio with `0:a:m:language:jpn`.
- Some cuts One Pace makes have no clean frame (every candidate splits a line or a word). Keep that material
  rather than force the cut; it costs seconds, not quality.
- 300 MB over a long arc is a thin budget: at 2 h 47 min only ~133 kbps is left for video, so Syrup Village ships
  at 960x540 (pillarboxed 720x540 picture). x264 overshot a 296 MB target by 2% at that rate; aim at 290 MB.
  verify's crop must match the output size (720:540:120:0 at 540p).
- verify can report errors in whole frames (126/166/251 ms) at single points inside still holds: that is the picture
  match landing on the wrong identical frame, not audio drift (the same segment reads ±2 ms everywhere else).

## Single episodes / newer releases (Whole Cake Island 01, `tools/whole-cake-island/`)
- [Anime Time] 1080p files have eng−jpn D ≈ 0 and do NOT need the 1184 ms offset. Sound trails the picture by
  ~95 ms (read it 80 ms later): compare the crew name cards in the opening (hard flash + hit) with the sound, then verify.
- The owner asked for AV1 here, smallest file at top quality: SVT-AV1 10-bit, preset 5, CRF 36, Opus 96k. Encode in
  parallel pieces cut on shot changes; preset 4 takes 2 h for 11 min.
- Find edges by decoding from frame 0: `-ss` seeks landed 1-3 frames off and put a 2-frame flash at every V1 cut.
- Crossfade the audio over each join with source handles (XF table) while the picture hard-cuts on a shot change.
- Chapter text: mangatextcom.wordpress.com (the Fandom wiki blocks fetches). Tell the owner early how much a cut
  removes: long flashbacks can halve an episode.
- Encoder speed vs size, measured here on a motion-heavy 32 s 1080p sample (4 cores): x264 medium 24-37 fps, SVT-AV1
  preset 8 22 fps, preset 5 ~8 fps. x264 at ~300 kbps (the 40 MB range for 11 min) is visibly blocky at 1080p; AV1 preset 8
  CRF 50 is clean at ~840 kbps. Use preset 8 for drafts/previews and never run two encodes at once.
- A chapter can be split over two episodes with the scenes reordered: Whole Cake Island 01 follows ch. 823's order by weaving
  ep 778 scenes into the middle of ep 777 (SEGS rows carry the episode; `encode_wci01.py` caches pieces per cut).
- Dialogue may run over the "To be continued" card: hold the last story frame under it (HOLD) and never leave the card in.
  Look at the last seconds of every render. Also look for leftovers of dissolves (globe, titles) at the first frames of a shot.
- Measure sync for EVERY episode: cross-correlate the shared crew-introduction clip against ep 777 (picture frame + sound).
  Ep 779 matched; ep 783's sound sat 89 ms earlier, so LATE in `build_wci01.py` is per episode.
- The next episode often replays the previous cliffhanger in full: use that copy instead of freezing a frame at the join.
- Render a card per join (3 frames each side + spectrogram + subtitle bars) before encoding; it showed a chopped shout, the
  "To be continued" jingle starting 0.5 s early and the next scene's birds under the closing fade.
- WCI 03: loading every episode at once ran out of memory; load one episode's sound at a time.
- WCI 03: one encode per piece re-read the episode from the start each time. Group neighbouring pieces into one pass (`encode_wci03.py` does).
- WCI 03: the encode was started before the pacing was settled and had to be thrown away. Gates first.

## Sub and Dub together (Romance Dawn, `tools/romance-dawn/*_rd.py`)
One edit list serves both: a cut must miss speech in **both** languages (`speech_rd.py` + `build_rd.py list`). Measure each track's offset separately; the
Japanese one can differ per episode. Run `snap.py` and draw frames b, b+1, b+3, b+8 of every join before encoding: shot lists can be up to 8 frames early.
Encode with SVT preset 10, CRF 54 (1.6x faster than preset 8; 65 min came to 176-195 MB): `encode_rd.py sub 2` and `encode_rd.py dub 2` side by side took 47 min.

### What the owner's Romance Dawn notes taught (use `dual.py` and `seams.py` for every new arc)
- **Never shave a scene's first or last beat to save seconds.** Six of seven notes were this: the threat after a hit, the start of a cry, someone walking into the room.
  Trim inside a scene, or drop a whole scene. After a cut to a new place, keep the shot that shows the place.
- `arc-kit/seams.py WORK MODULE out.jpg` draws, for each join, what is kept AND what was removed on both sides. Read it before encoding.
- `arc-kit/dual.py MODULE flags` lists speech running over an edge, loud sound leaking in from removed footage, and subtitles shown for part of their time.
- A 0.5 s sound tail next to a removed eyecatch plays the start of its jingle. `dual.py audio` now drops such tails.
- Where an eyecatch was removed, use a 0.35 s dip (`DIP`) out and in, not a hard cut. The last word stays at full level.
- `dual.py` does list, audio, subs, flags, encode and verify for any arc; only the build module (SEGS and tables) is new per arc.

## Current spec and lessons (Orange Town fixes, Syrup Village 1080p); this overrides older lines above
- Video is AV1 10-bit 1080p + Opus, built with `tools/arc-kit/dual.py` (example edit: `tools/syrup-village/build_sv2.py`).
  Encode in pieces, about 4 at once; if the projected size is over the limit, raise CRF early.
- **Music at joins:** run `tools/arc-kit/soften.py` over the finished sound at every join. Music that is still
  playing must fade or ring out. Fade the picture too only at real scene or episode breaks.
- **Removing a flashback:** remove the gag or line that leads into it and the reaction after it, or the scene
  reads as half told.
- **View a frame strip of every join before the full encode.** Look for a shot under ~0.5 s next to the join, a single
  flash frame, and a jump between two near-identical shots. Move the edge to the next shot change.
- `verify` can report about +/-200 ms on near-silent stretches. Re-measure a few seconds either side before believing it.
- Run memory-heavy sound jobs one at a time: two together ran out of memory and one died with no output file.
  Check frame count and modification time of each output, not just that a file exists.
- Raw `.ivf` joins need the header rate 24000/1001. Small picture fixes only need the affected keyframe groups redone.
- A "Sub" source file may also hold the English track; check every audio track before ruling out a Dub.
- Files over 300 MB cannot use the Cloudflare site: use rclone. Debian's rclone may print "NotImplemented" after a
  successful upload; compare the R2 size and a few byte ranges with `dist/` before asking for a re-upload.
