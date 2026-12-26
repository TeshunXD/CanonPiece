---
name: arc-release
description: Build or repair a CanonPiece arc release (a One Pace-style cut of several anime episodes into one continuous Sub and Dub MP4) - cut points, joins, pacing, music at cuts, One Pace-style subtitles, translated on-screen text for the dub, audio sync, encoding and shipping. Use when the owner hands over episodes for a new arc, sends a list of timestamps to fix, or asks about cuts, transitions, runtime, subtitles, file size or sync.
---

# Arc release

## What the owner wants
- **Manga accurate and tighter than One Pace.** No recaps, title cards, eyecatches, previews or repeats. Opening once, at the start. No ending song. Ends on the "To be continued" card with "Edited by / Teshun" at the middle right.
- **Pace comes from snipping seconds, not from keeping or dropping whole scenes.** A fix is small: it moves an edge or gives back the half second that makes the action readable. A list of notes is a list of SMALL fixes. Never pad the runtime; report runtime before and after.
- **Sync is exact** (0.0 ms by measurement). **Right the first time**: every check below runs before the file is sent.
- **Files:** 1920x1080, AV1 10-bit, Opus, a single MP4 of at most 400 MB for a three-hour part (SendUserFile takes ~419 MB; a split file confused the owner). Sub = Japanese + burned English. Dub = English + burned translations of on-screen Japanese.
- Send each finished file straight away. If anything is wrong or unfinished, call it **V1** and say what is wrong. Short, direct status. Never claim to have watched or listened: say what was measured.

## Joins: what the notes keep saying
Learned from 54 notes on Wano Part 1. No single measurement separates a bad join from a good one, so every join is looked at with its removed footage (`seams.py`, `notesheet.py`).
1. **Finish the action.** Never leave during a kick, slash, run, fall or haki burst; cut on the shot change after it lands.
2. **Keep cause and result.** If somebody bleeds, is dead, is on a ship, has stopped running or has eaten, the viewer must have seen it happen. One short shot is enough.
3. **Finish the line**, and a beat after it. A question keeps its answer.
4. **No flashes.** An edge within 14 frames of a shot change moves onto the shot change.
5. **No scrap pieces.** Under 2.5 s between two cuts: drop it, or join it to its neighbour. The one simple fault clearly more common under notes (10% against 2%).
6. **One clean cut beats three trims.** Many tiny trims in one slow scene feel odd (2:02:33); take one longer block out.
7. **Same scene: hard cut.** Dips to black (`DIP`) only for a change of place or time, and as One Pace does it at an episode change.
8. **Music:** hide the change under a line, a hit or a quiet moment; let the old cue ring out, bring the new one in early (`soften.py`, `sound.txt`). A jump in the middle of a loud cue is always noticed.
9. **Look at One Pace before cutting** (`opref.py`): where they left a moment whole, do not go through it unless ours is just as clear.

## Tools (`tools/arc-kit`)
| step | command |
|---|---|
| fingerprints, shot cuts, small stills | `pace.py prep` |
| what One Pace kept, in source frames | `opref.py BUILD OUT.tsv FILES.ass` |
| how late the episode's own subtitles are | `sublate.py CUTS.npy SUBS.ass` - **do this first**; Wano's ran 3 to 12 frames late, a different amount in each episode. Correct the .ass before using any time from it |
| faults at joins, worst first | `joincheck.py BUILD` |
| joins with their removed footage | `seams.py`; `tools/wano-act1/notesheet.py` for the owner's notes |
| drags | `pace.py drag`, `pace.py trims` |
| subtitles in the One Pace look | `opsub.py BUILD CONFIG.json` (config example: `tools/wano-act1/opsub.json`) |
| subtitle faults / signs on their pictures | `subcheck.py BUILD` / `signlook.py BUILD OUT FONTS sign` |
| lines sitting on the wrong moment, or with nobody speaking | `subvoice.py BUILD` - run **before** encoding, and look at the end card; drop or move lines with `fix` in the opsub config |
| subtitle text changed after the encode | `subpatch.py BUILD sub 8,61 OLD_ASS_DIR` - remakes only the blocks touched |
| stills by exact frame number / steady picture shift per episode | `exact.py` / `ptsmap.py` |
| encode, verify | `dual.py BUILD encode sub\|dub N`, `dual.py BUILD verify sub\|dub` |

Newest full example: `tools/wano-act1/` (`build_wn1.py`, `mix.py`, `check.py`, `sound.py`). The older 720p H.264 arcs (Orange Town) are not a model any more.

## New arc
1. Sources from Drive (`https://drive.usercontent.google.com/download?id=ID&export=download&confirm=t`); prep every episode; `sublate`; `opref`.
2. Plan chapters to scenes. Mark anime-only material. Compare the runtime with One Pace's real length from their files, never from memory.
3. Edit list in source FRAMES (frame n = n*1001/24000 s, 2002 samples a frame at 48 kHz). Check the first real timestamp of each file (`truesync.py`): these MKVs start one frame late (`LATE = 1`).
4. Sound: mix Japanese and English masters from the same list; join by join, then measure every piece (0.0 ms) and read the English at the joins (`eng_words.py`).
5. Joins: `joincheck`, then look at ALL of them. Fix, repeat.
6. Subtitles, then encode, verify, send.

## A list of notes
1. One line a note in `notes.txt`; `notesheet.py` makes one picture and text a note, with the removed footage and what One Pace did there.
2. Write each repair as a line in `patches.txt` (syntax in the build module), sound-only repairs in `sound.txt`. The base list stays untouched, so every fix can be read and undone.
3. Look at the new join after each fix; run `joincheck` on it too.
4. Rebuild in this order: patches, `mix.py`, `opsub.py`, checks, encode. Finished pieces are reused when neither cut nor subtitles changed.

## Subtitles
- One Pace's files are free to use and ask for credit: credit "Subtitles: One Pace" on the About page. Look: Impress BT Pace 82 on 1080p, white, outline and soft shadow; fonts from their repository.
- Their lines and typeset signs are moved onto the source frames; where they have no line, the episode's own line is used in the same look. When two of their passages claim one moment, the stronger match wins, and a weak match must agree with the episode's own line.
- Names are spelled one way (`names` in the config): Nekomamushi, Inuarashi, Halcyon Farm, Traffy.
- **Dub:** every Japanese name card, place card, poster and the opening lyrics carry English (`sign<ep>.ass`, burned by `dual.py`).
- Opening lyrics: set `shift` by matching the karaoke syllable starts to the sound (one sharp peak), not from the first line by eye: that was 0.35 s off.
- Look at every sign at its first and last frame. A mask on the wrong shot means the time base is wrong, not the sign.

## Encoding
- `ENC=preset,crf AB=64k dual.py ... encode`. For 3 hours at 1080p, CRF 61 with 64k Opus is about 375 MB; CRF 53 with 96k was 692 MB, and stills looked almost the same.
- About 31 frames a second in total on 4 cores, so 2 to 2.3 hours a version. Background commands stop at 2 hours: run the same command again, finished pieces are kept.
- `verify` takes ~13 minutes: frame count, picture shift 0, sound 0.0 ms. Check lips on three scenes and the end card, and play it in the site player.

## Shipping
`catalog.js` (duration from the frame count, chapters, introEnd), `_worker.js` route, `DEPLOY.txt`, version bump, zip, phone and desktop check. Give the upload line: `rclone copy ~/Downloads/FILE.mp4 r2:anchorline-media --s3-no-check-bucket -P`. Commit and push the scripts; never commit manga pages, video or secrets.

## Pitfalls already hit
- Trusting subtitle times: they were up to half a second late, so edges set from them clipped or left scraps.
- Aligning the Japanese track to the English one instead of the picture.
- Reusing encoded pieces after changing subtitles: the piece key now covers the subtitle text.
- Guessing One Pace's length from memory (2:37 against a real 3:29).
- Flags are places to look, not verdicts: title cards over moving shots and original fast cuts are normal.
