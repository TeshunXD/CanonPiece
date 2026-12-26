# Baratie: small fixes at the joins (3:12:41 cut)

READY fixes are in `build_ba_fixed.py`: 3:12:40.5 -> 3:12:35.3 (277175 -> 277049 frames, -5.3 s). No footage is put back.
NEEDS SOURCE spots are comments in that file; doing them all adds about 2 s (hard limit about 5 s).
The sound was measured (levels, speech detection, rough word timings), not listened to. "sub"/"dub" = Japanese/English track.
Frames are source frames; the end frame is not included. "at" = where the join is in the 3:12:41 cut.

**10:10 - NEEDS SOURCE.** at 0:10:11.03, ep20 13345 | 13526. The picture lands on a shot change, but Luffy's shout is still going: in the dub speech runs from 0.4 s before to 0.3 s after the join, over the ship. Look at 13345-13380: end at about 13353 (where the shout ends), only if it is still his shot. +0.3 s.

**18:22 - NEEDS SOURCE.** at 0:18:23.39, ep20 27463 | 27780. Zeff's line ends 0.1-0.2 s before the cut to the quiet dining room: no breath. Look at 27463-27490: hold his face to about 27479, stop earlier if the shot changes or he speaks again. +0.7 s. If the shot ends at 27463: leave it.

**19:50 - NEEDS SOURCE.** at 0:19:51.32, ep20 29888 | 30208. Sanji's hand is already in the picture and moving on the first frame: the shot starts mid-gesture. In the dub his line also begins about 0.14 s before the join. Look at 30184-30208: start where the hand enters (or at the shot's first frame), about 30196. +0.5 s, at most 1 s.

**20:30 - NOTHING TO FIX.** No join here: one unbroken piece, ep20 30208-32837. The fade to black, the spinning kick and the fade out (31166-31240) are the original animation.

**21:39 - READY.** at 0:21:40.97, ep20 32837 | ep21 4125. Two things: the music fades for a second but the picture blinks out in 0.35 s, and the ep21 side opens with a 0.3 s burst of sound that stops dead (-22 dB to -45 dB, both languages). Fade out 0.35 -> 0.7 s; start 4125 -> 4133. -0.3 s. (That the burst is a leftover and not Patty's own sound effect is my reading.)

**36:16 - READY.** at 0:36:17.43, ep21 26604 | 27303. A stray 27-frame shot (a wok, 26577-26604) sits between Luffy's greeting and the cooks yelling at him. End 26604 -> 26577: greeting, then the yell. -1.1 s.

**48:08 - READY.** at 0:48:08.97, ep22 19062 | 19444. The Japanese track goes from -40 to -20 dB on the first frame: a word already under way, cut in half (not in the dub), over a 19-frame leftover of Sanji's face. Start 19444 -> 19463, lead-in sound 0.3 -> 0: Krieg's grin, then he rises and strikes; the new start is nearly silent on both tracks. -0.8 s. If Sanji's glance is missed: with the source, start at the beginning of his shot instead (look at 19420-19444).

**1:16:30 - NEEDS SOURCE.** at 1:16:31.05, ep24 13430 | 13772. The crowd's "What?!" (sub) runs 0.15 s past the cut onto Mihawk's face. The dub is quiet here. Look at 13430-13455: end at about 13438 when the word is over, only within the same shot. +0.3 s. (Zoro's challenge itself is in the cut; no line is missing.)

**1:19:45 - READY.** at 1:19:45.53, ep24 18783 | 19401. The odd sound: near silence, then a sharp hit 0.32 s before the join, chopped by the cut. It belongs to a fade to white that is also cut halfway (18767-18783). End 18783 -> 18767, before both start, with no sound tail; lead-in of the memory 0.3 -> 0.1. -0.7 s.

**1:19:58 - READY.** at 1:19:58.54, ep24 19713 | 20623. The tail of a removed sound bleeds in over Zoro's face and dies away in half a second (-26 to -43 dB). Start 20623 -> 20637, lead-in 0.3 -> 0. His line starts later and is untouched. -0.6 s.

**1:27:19 - READY.** at 1:27:17.07, ep19 15370 | 16518. Jump cut: Kuina's face straight to Kuina's face, now outdoors with a sword drawn. Sound is quiet on both sides. A 0.35 s dip to black marks the change of place. +0 s. The fast shots at 1:27:19 (eye, feet, sword) are the original animation. Optional with the source: a wide stand-off shot directly before 16518 (look at 16440-16518), at most 2 s, instead of the dip.

**1:27:28 - READY.** at 1:27:27.58, ep19 16770 | 17621. Zoro's face with one expression cuts to Zoro's face with another. End 16770 -> 16753, on Kuina's lunge: she strikes, his shocked face, the swords fly. No sound tail, so half a clang does not leak. -0.7 s.

**1:27:43 - READY.** at 1:27:42.84, ep19 17987 | 18414. The second sword drops into the picture in the last 6 frames and is cut in mid-air. End 17987 -> 17981, no sound tail. -0.25 s.

**1:29:22 - READY.** at 1:29:22.44, ep19 20802 | 21656. Zoro's shot opens with the end of a chopped sound (0.25 s sub, 0.55 s dub), then silence. Start 21656 -> 21670, lead-in 0.3 -> 0. "Kuina..." is untouched. -0.6 s.

**1:32:28 - READY.** at 1:32:28.63, ep24 32802 | ep25 4094. Same scene on both sides, but a dip to black interrupts it while the crew is still shouting "Yeah!". Remove the dip (hard cut) and let the shout ring 0.15 s over Luffy. +0 s. Check after the rebuild that the ring-out holds no word of Luffy's (ep24 32802-32806).

**1:37:40 - NOTHING CLEARLY WRONG.** at 1:37:37.64, ep25 14350 | 14854. Both sides are on shot changes, no speech is cut. The only finding: the sound sinks for half a second before the join and comes back 10-15 dB louder. The change at 1:37:40 itself (14921) is the original animation. Optional, NEEDS SOURCE: if ep25 14836-14854 holds only sea and boat sound, lengthen the lead-in from 0.3 to 0.6 s. +0 s.

**1:46:52 - NOTHING TO FIX.** No join here (one piece, ep25 22441-32418), original animation confirmed.

**1:54:34 - READY (small), better version NEEDS SOURCE.** at 1:54:35.12, ep26 12398 | 12577. Sanji tumbles past, 5 frames of empty floor remain, then he lies still; a loud crash tail rings over the join with no crash in the picture. READY: end 12398 -> 12393, cut while he is still moving. -0.2 s. This may be too little. Better: look at 12541-12577 for the crash itself; if it is one short shot, start there. At most +1.5 s.

**"The rock" - READY.** at 1:56:18.81, ep26 15597 | 16132. The eyecatch card is NOT in the cut: the kept rows stop at 15597 and resume at 16132, outside the card, and stills from 1:55:35 to 1:57:14 (one every 1.7 s, plus the frames at the join) show none. The gap is 22.3 s, but 14.6 s of it is the card (15704-16054); only 7.8 s of story is skipped (15597-15704 and 16054-16132). What is wrong: dark water cuts straight to a bright day, with a loud tail of removed sound at the join. Fix: fade to black 0.5 s out and 0.5 s in, no sound from the removed part. +0 s. Optional with the source: look at 15597-15704 for a closing shot of the rescue, at most 2 s.

Other eyecatches: ep22 (19638-19985) and ep25 (16856-17204) are also fully outside the kept rows.
