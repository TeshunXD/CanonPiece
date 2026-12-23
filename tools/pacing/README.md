# Learning from a reference edit

Used once on Whole Cake Island 03 to see what One Pace trims, and to train `tools/arc-kit/pace_model.json`. The scripts read
`/home/user/work/wci3`; change that path and the episode numbers for another arc.

1. `1_match_reference.py`: match the reference's frames to the episodes
2. `2_what_they_drop.py` (loads `gapl.py`): the frames they drop that our edit keeps
3. `3_recut.py`: move those drops onto shot changes with the quietest join
4. `4_labels.py`: kept/dropped labels for `pace.py train` (`one_pace_792-798.npz` is the result). Add new arcs' labels to make the model better.
