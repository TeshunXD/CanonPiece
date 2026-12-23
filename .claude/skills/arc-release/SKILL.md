---
name: arc-release
description: Build a CanonPiece arc release (a One Pace-style cut of several anime episodes into one continuous subbed MP4 under 300 MB) and check its cuts, joins, pacing and Japanese-audio sync. Use when the owner hands over episodes for a new arc (Syrup Village, Baratie, …), asks to re-cut or fix an existing arc, or asks about cut points, transitions, recaps, runtime or audio sync.
---

# Arc release

The owner's standards, learned the hard way (Romance Dawn, Orange Town):
- **Manga accurate, One Pace pacing.** Aim at One Pace's runtime for the arc (ask or look it up). Cut recaps,
  title cards, eyecatches, previews, anime-only scenes and repeats. Keep the opening at the start only; no
  ending song (Orange Town was trimmed from 1:30 to 1:28:43 by dropping it).
- **Sync must be exact** ("0.01 s or 0 s"). Never guess offsets; measure them (below).
- **Under 300 MB**, H.264 High 720p (4:3 sources pillarboxed to 1280x720), AAC 96k, no AV1. Two-pass to ~296 MB.
- **Get it right first time**: run the checks here before handing anything over, not after.

## Tools
`tools/arc-kit/arckit.py` (ffmpeg + numpy + Pillow; `pip install faster-whisper` for word timings, the model
downloads from huggingface.co on first use). Thumbnails cache in `$ARCKIT_CACHE` (default /home/user/work/cache).

| command | use it for |
|---|---|
| `scan EP --prev PREV_EP --subs EP.s4.ass` | first look at each episode: chapters, recap ranges, frozen holds, long silences |
| `sync EP` | eng−jpn gap D in 20 s windows; spot where it changes |
| `cutpoint EP T --side out\|in --offset MS --subs …` | choose the exact frame for a segment edge |
| `listen EP T0 T1 --offset MS --subs …` | "hear" a stretch: word timings, levels, PNG spectrogram + frames + subtitle bars |
| `joins SEGMENTS.py --png --suggest` | check every join as it will play; one PNG card per join |
| `dups SEGMENTS.py` | footage that plays twice in the edit |

Read the PNGs with the Read tool: that is how you see the sound. In a card the red line is the join; green bars are
spoken words; the blue strip is loudness; a vertical silence band right after a join is a scene starting quietly
(normal), a hard edge in a loud band means music or an effect is chopped.

Treat flags as prompts to look, not verdicts. Known benign cases: a title card drawn over a moving shot (every cut
there is "mid-shot"), deliberate freeze trims ("inside a still hold"), music running under a cliffhanger.

## Workflow
1. **Get sources.** Drive folders: `curl -L "https://drive.usercontent.google.com/download?id=ID&export=download&confirm=t"`
   (gdown is blocked by the proxy). Put episodes in `/home/user/work/<arc>/src`, extract subtitle tracks and
   fonts (`ffmpeg -dump_attachment:t ""`) into `subs/` and `fonts/`. Note which .ass track is full dialogue and
   which is signs; burn both.
2. **Scan** every episode (`scan --prev`). Recap = the "Part A" runs flagged RECAP; drop them. Check the first
   seconds of each Part B against the previous episode's end too.
3. **Plan against the manga.** List chapters → scenes; mark anime-only material. Write the edit module from the
   template `tools/orange-town/segments_ot.py` (SEGS rows `(ep, start, end, label, fade_in, fade_out)`). Joins at
   part boundaries are hard cuts; use a short fade (0.4 s) only where skipping a flashback inside a scene.
4. **Place every edge** with `cutpoint` (pass the segment's offset). Prefer a shot change; never split a
   subtitle line or a spoken word; an "in" edge must start after the previous line's last word *as heard*
   (audio is offset, so a picture cut lands earlier in the sound).
5. **Sync offsets.** In these releases the English track runs early by a constant **E = 1184 ms** (derived from the
   owner's by-eye Romance Dawn picks: opening 700, bodies 1200). For each part: `jpn_offset = 1184 + D`, with D from
   `sync`. D is very stable within a part (±2 ms) but can step between parts (Orange Town ep 7: −22 then −89)
   and differs for the opening (≈ −464) and ending. Put per-segment values in OFFSETS; a list
   `[[source_t, ms], …]` switches mid-segment. Re-derive E only if a new source group (different release) is used:
   then make 3–5 labelled test clips and let the owner pick.
6. **Loudness.** Match Romance Dawn: bodies ≈ −18 LUFS, opening ≈ −16.3 (ffmpeg `ebur128` on the jpn track).
7. **Check before rendering:** `joins --png --suggest`, read every card that has a `!` or a `.` about sound, fix,
   rerun until clean; `dups`; `python3 segments_x.py list` for runtime vs target.
8. **Render / encode / rebuild audio / verify** with the Orange Town scripts (`encode_ot.sh`,
   `rebuild_audio_ot.py`, `verify_ot.py`): segments at crf 10, two-pass to 296 MB, audio rebuilt sample-locked
   (2002 samples/frame), AAC priming removed, no edit lists. verify must report worst error ≤ 3 ms.
9. **Ship:** copy to `dist/`, update `catalog.js` (duration from frame counts, chapters, introEnd, runtime),
   rebuild `dist/canonpiece.zip`, commit scripts under `tools/<arc>/`, push, send both files. After the owner
   uploads to R2, compare size + a few byte ranges with the local file.

## Finding One Pace's cuts (Syrup Village)
One Pace's subtitles use the same English translation as these episodes, and subtitlecat.com has them
(search "One Pace <arc>"; download links need `urllib.parse.quote`). Text-match every One Pace cue to the
episodes' dialogue lines (story ranges only, difflib ratio >= 0.84). Then group the matches into runs of
constant (source - One Pace) offset. That gives their edit list: offset jumps inside a run are cuts with their
size, and runs out of order are scenes they moved. Before cutting a line as "unmatched", check that it isn't
found elsewhere in their subs (a moved scene, or the same line in a replay). Working copies are in
`tools/syrup-village/` (`optext.py`, `opedl.py`, `snap.py`).
One Pace's own runtime includes about 2 minutes of title and credits per part; the owner's target figure is the one to hit.

## Choosing cuts so they don't sound cut (lesson from Whole Cake Island 01)
The owner heard three misses in 01, all where loud music was chopped or burst in. What fixed it in 02 (19 joins in 90 min, 01 had 50+ in 63):
- **Fewer, bigger cuts.** Drop whole blocks (raids, repeated battles, ad-break replays) instead of trimming lines.
- **Pick edges from a music map before editing**: for every shot change, level and tonal bed 0.1-1.2 s before and after. Leave where the
  bed is under -40 dB, enter where it is under -40 dB. Two "no music" spots joined together are inaudible.
- Where the source's music is ringing out (reverb after a sting), let that tail run 1-2 s over the next scene (`post`).
- Where nothing quiet exists, fade inside the shot (fade-in / fade-out columns of `build_wci02.py`), never a hard stop.
- **Ad breaks replay the shot before them.** Look at both sides of every eyecatch; cut before the first showing.
- Render only the sound first and run `tools/whole-cake-island/joinscore.py MODULE FILE`; fix, then encode the picture.
- Name captions go to the top; speech under a Japanese name plate goes below the plate.

## Pacing pass (required before any encode)
Being in the manga is not enough: the anime stretches one panel into ten seconds. The owner rejected WCI 03 at 1:48:40 for this; the target is
**tighter than One Pace over the same chapters**, not equal to it.
1. **Measure against One Pace.** Get its version of the chapters, make 48x16 gray fingerprints and match them to the sources (`tools/pacing/`, steps 1 and 2).
   Compare runtimes with openings and endings removed.
2. **Cut what they drop**, inside scenes too. One Pace also reorders scenes, so the matcher reports moved ones as dropped (it did for Zeff's hands,
   Leave or Life, and Pound the ex-husband). Check every drop over 20 s, and any with dialogue, against the manga pages before accepting it.
3. **List every wordless stretch over about 4 s** (step 4) and look at the contact sheets. Drop stares, reaction rows, scenery pans, repeated running and
   crowd shots. Keep impacts, reveals, entrances and the shot a later line refers to.
4. **Cut whole shots**, never through a spoken line. Skip a trim under about 2.6 s if the music jumps there: it costs more than it gains.
5. **Let music ring out** under the next shot where nobody speaks (steps 5 and 6), then run joinscore.
6. Tell the owner the new runtime next to One Pace's before encoding. Scores and stills can't feel drag: ask for timestamps and treat them as the final word.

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
