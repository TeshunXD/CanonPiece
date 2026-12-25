"""Return to Sabaody = manga ch. 598 to 602, from anime eps 517 to 522. Sub and Dub from one edit (../arc-kit/dual.py).
Cut because the chapters don't have it or it plays twice: recaps, title cards, eyecatches and replays, previews, Zoro's early arrival at Shakky's (the manga keeps it a surprise),
the pirate brawl and roll-call (518), Sanji shopping, the alley and market filler (519), the "New World" song and Brook's escape run (520), solo fights and Caribou's swamp (521),
most of the training flashback and the navy reinforcements (522). The opening moved to the front. The files' own sound is in sync: no shift."""
W = '/home/user/work/rs'; NAME = 'CanonPiece_Return_to_Sabaody'; TITLE = 'CanonPiece Return to Sabaody'; CROP = 'null'; LATE = 1; OFF = {517: -8.2, 520: -82.8}   # ms the sound sits late against the picture (negative = early)
EPS = range(517, 523); SRCS = {e: f'{W}/src/{e}.mkv' for e in EPS}; SUBS = {e: f'{W}/subs/{e}.ass' for e in EPS}
GAIN = {'j': {517: -3.2, 518: -2.0, 519: -1.4, 520: -2.2, 521: -3.6, 522: -3.2, 'op': -3.0}, 'e': {517: -3.8, 518: -2.9, 519: -3.2, 520: -3.7, 521: -3.7, 522: -3.2, 'op': -3.0}}
CARD = (522, 33493, 33565); HOLD = 48
SEGS = [
    (517, 4196, 7791, 'Opening', 0, 0, 0, 0),
    (517, 520, 1677, 'Ruskaina, Luffy hears the call, 2 years', 0.3, 0, 0, 0.35),
    (517, 2244, 4196, 'Lion, "she is my friend", farewell feast, Hancock, Rayleigh left', 0, 0, 0.35, 0.35),
    (517, 9508, 11671, 'Tavern exterior with caption', 0, 0.15, 0.35, 0),
    (517, 12482, 22703, 'Sabaody Park, concert dome; Concert starts', 0.3, 0, 0, 0.35),
    (517, 23126, 29866, 'Threat, Usopp Devil plant, reunion, black clouds; Wrecked bar', 0, 0.15, 0.35, 0),
    (517, 30601, 33492, 'Fake Luffy shoots a couple; hunt; backpack bump, "Sorry! Bye!", "Wait a minute!"', 0.3, 0.15, 0, 0),
    (518, 7423, 9421, 'Stand-off; flashback on Kuja ship, disguise, luggage', 0.3, 0.15, 0, 0),
    (518, 9799, 15048, 'Kuja pledge, no goodbye, "proposal"; back to stand-off; Shakky\'s bar; Grove 47 caption', 0.3, 0.15, 0, 0),
    (518, 18995, 19337, 'Kidnappers target Nico Robin; real Robin hurries', 0.3, 0.15, 0, 0),
    (518, 19753, 20446, 'Fake Luffy threatens Luffy', 0.3, 0, 0, 0.35),
    (518, 21146, 27083, '"Apologize!", Luffy leaves, shot dodged', 0, 0.15, 0.35, 0),
    (518, 28276, 33495, 'Sanji and fisherman, Zoro story', 0.3, 0, 0, 0.35),
    (519, 5392, 6504, 'Robin finds the Sunny, Franky appears', 0, 0.15, 0.35, 0),
    (519, 7093, 10010, "Franky's new body", 0.3, 0.15, 0, 0),
    (519, 10134, 19851, "Brook's concert: want to be a pirate again?", 0.3, 0, 0, 0.35),
    (519, 23492, 31805, 'Chopper runs, meets Usopp and Nami', 0, 0.15, 0.35, 0),
    (519, 32117, 33191, 'Grove 46 captains, Caribou and Coribou', 0.3, 0.15, 0, 0),
    (520, 8051, 10465, 'Scout caught by Caribou', 0.3, 0.15, 0, 0),
    (520, 10758, 16703, "Caribou attacks, fake Luffy's speech", 0.3, 0.15, 0, 0),
    (520, 17079, 17371, 'Brook back on stage', 0.3, 0.15, 0, 0),
    (520, 17814, 19751, "Navy stops the show, manager's betrayal", 0.3, 0, 0, 0.35),
    (520, 20200, 27066, 'Chopper and Usopp love Franky', 0, 0, 0.35, 0.35),
    (520, 30592, 33395, "Shakky's news; Rayleigh sends off the crew", 0, 0, 0.35, 0.35),
    (521, 6533, 10699, 'Ship at Grove 17, Brook escapes, Zoro and Sanji call', 0, 0.15, 0.35, 0),
    (521, 11019, 15981, 'Fake Luffy shows Luffy to the crowd; Caribou refuses and shoots', 0.3, 0.15, 0, 0),
    (521, 16909, 17142, 'Caribou: smell of blood, bounty', 0.3, 0.15, 0, 0),
    (521, 18398, 22421, 'Pacifistas arrive; Fake Luffy boasts', 0.3, 0.03, 0, 0),
    (521, 23668, 33493, 'Axe falls, impostor exposed', 0.03, 0, 0, 0.35),
    (522, 7889, 8558, 'Farewell to Rayleigh', 0, 0.15, 0.35, 0),
    (522, 9181, 9394, 'Training memory: campfire', 0.3, 0.15, 0, 0),
    (522, 9781, 19851, 'Rayleigh draws the line, Sanji with bubbles; Surrounded, Perona, bird, Brook, reunion', 0.3, 0, 0, 0.35),
    (522, 20199, 28560, 'Hancock helps, Luffy knows her, Usopp wonders', 0, 0.15, 0.35, 0),
    (522, 29701, 33493, 'Okama, Set sail, Fish-Man Island', 0.3, 0.15, 0, 0),
    (522, 33493, 33565, 'To Be Continued', 0, 0, 0, 0),
]
FR = sum(s[2] - s[1] for s in SEGS) + HOLD
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
