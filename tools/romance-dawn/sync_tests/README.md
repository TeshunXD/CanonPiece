# Sync tests

The Japanese audio in the episode 1-3 source files plays early against the picture. The corrections were chosen by
eye from labelled test clips (same picture, sound at different timings):

| Part | Sound moved later by | Chosen from |
|---|---|---|
| Opening (episode 1 file, 0:00-1:51) | 0.70 s | Opening tests 1-3 (0.48, then 0.40-0.60, then 0.58-0.70 s) |
| Episodes 1-3 (everything after the opening, ending included) | 1.20 s | Episode tests 1-2 (0-1.05, then 1.00-1.20 s) |
| Flashback (episode 878) | 0 | in sync in its source |

The three episode files have an identical opening (picture and sound within 2 ms), so one opening value covers all.
Scene times used for the episode tests are in pick.json (final-file and source times, frame-aligned).
`verify_offsets.py` checks the finished file against these values (worst: 2.1 ms).
