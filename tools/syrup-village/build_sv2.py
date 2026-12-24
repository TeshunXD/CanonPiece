"""Syrup Village = manga ch. 23 to 41, from anime eps 9 to 17. Sub release, but every edge is safe for the dub too (../arc-kit/dual.py).
Cut because the chapters don't have it or it plays twice: recaps, title cards, eyecatches and their replays, previews, ending song,
Jango's walk (ep 9), Usopp-meets-Kaya and goldfish flashbacks (eps 10, 11), Kuro's rally (ep 11), Kaya's nightmares (eps 12, 13), gate climbing (ep 13).
Put back from the manga: the night bandage scene (ep 11), Jango and Nami's swords (ep 13), the pepper trap (ep 16), Usopp's decision (ep 17)."""
W = '/home/user/work/sv2'; NAME = 'CanonPiece_Syrup_Village'; TITLE = 'CanonPiece Syrup Village'; FD = 1001 / 24000; SPF = 2002; SR = 48000; DIP = .35
SRCS = {e: f'{W}/src/d{e}.mkv' for e in range(9, 18)}; SUBS = {e: f'{W}/subs/{e}.full.ass' for e in SRCS}; LATE = {e: 0. for e in SRCS}
GAIN = {'j': {9: -0.4, 10: -0.1, 11: -0.6, 12: -1.2, 13: -1.1, 14: -1.2, 15: -1.5, 16: -1.0, 17: -1.3, 'op': 0.5}, 'e': {9: 7.0, 10: 8.3, 11: 7.4, 12: 5.8, 13: 6.3, 14: 5.8, 15: 5.5, 16: 5.3, 17: 5.5, 'op': 5.9}}  # dual.py encode adds 1.8 dB and a limiter
CARD = (17, 32920, 32991); HOLD = 48
# (episode, start, end, label, s of sound before, s after, fade in, fade out)
SEGS = [
    (9, 0, 2662, 'Opening', 0, 0, 0, 0),
    (9, 2662, 3907, 'The Honorable Liar', 0, 0.3, 0, 0),
    (9, 4124, 15221, 'The Honorable Liar', 0.3, 0, 0, 0.35),
    (9, 17090, 24557, 'Kaya', 0, 0.1, 0.35, 0),
    (9, 24895, 32431, 'Kaya', 0.3, 0.1, 0, 0.35),
    (10, 4450, 11064, 'Klahadore', 0.3, 0.1, 0.35, 0),
    (10, 11303, 12210, 'Klahadore', 0.4, 0.1, 0, 0),
    (10, 12275, 12830, 'Klahadore', 0.4, 0.1, 0, 0),
    (10, 12979, 13058, 'Klahadore', 0.4, 0.1, 0, 0),
    (10, 13395, 13844, 'Klahadore', 0.3, 0.1, 0, 0),
    (10, 13969, 15765, 'Klahadore', 0.4, 0.1, 0, 0),
    (10, 16089, 21387, 'Captain Kuro', 0.3, 0, 0, 0.35),
    (10, 21735, 30934, 'The plan', 0, 0.1, 0.35, 0.35),
    (11, 5482, 5673, 'Nobody believes him', 0.3, 0.1, 0.35, 0),
    (11, 5811, 11597, 'Nobody believes him', 0.4, 0.1, 0, 0),
    (11, 11749, 12667, 'Nobody believes him', 0.4, 0.1, 0, 0),
    (11, 12824, 13266, 'Nobody believes him', 0.4, 0.1, 0, 0),
    (11, 13488, 13679, 'Nobody believes him', 0.3, 0.1, 0, 0),
    (11, 13800, 16327, 'Nobody believes him', 0.4, 0, 0, 0.35),
    (11, 16677, 17797, 'Nobody believes him', 0, 0.1, 0.35, 0),
    (11, 17870, 18085, 'Nobody believes him', 0.4, 0.1, 0, 0),
    (11, 20172, 20729, 'Nobody believes him', 0.3, 0.1, 0, 0),
    (11, 21044, 22800, 'Nobody believes him', 0.3, 0.1, 0, 0),
    (11, 22871, 23598, 'Nobody believes him', 0.4, 0.1, 0, 0),
    (11, 24043, 24448, 'Nobody believes him', 0.3, 0.1, 0, 0),
    (11, 26327, 26512, 'This is my village', 0.3, 0.1, 0, 0),
    (11, 26636, 27650, 'This is my village', 0.4, 0.1, 0, 0),
    (11, 28079, 32920, 'This is my village', 0.3, 0.1, 0, 0.35),
    (12, 4228, 8382, 'Night before', 0.3, 0.1, 0.35, 0),
    (12, 10633, 13945, 'Night before', 0.3, 0.1, 0, 0),
    (12, 14190, 19614, 'The slope', 0.3, 0, 0, 0.35),
    (12, 19961, 32381, 'The slope', 0, 0.1, 0.35, 0),
    (12, 32703, 32918, 'The slope', 0.4, 0.1, 0, 0.35),
    (13, 5012, 14055, 'Hypnosis', 0.3, 0.1, 0.35, 0),
    (13, 15243, 15346, 'Merry', 0.1, 0.1, 0, 0),
    (13, 15504, 15659, 'Merry', 0.4, 0.1, 0, 0),
    (13, 15817, 20548, 'Merry', 0.3, 0, 0, 0.35),
    (13, 21482, 32920, 'Meowban Brothers', 0, 0.1, 0.35, 0),
    (14, 3914, 9930, 'Five minutes', 0.3, 0.1, 0, 0),
    (14, 10208, 10274, 'Five minutes', 0.3, 0.1, 0, 0),
    (14, 10342, 17959, 'Five minutes', 0.4, 0, 0, 0),
    (14, 18506, 32921, 'Luffy is back', 0, 0.1, 0, 0),
    (15, 4534, 7363, 'Usopp Pirates', 0.3, 0.1, 0, 0),
    (15, 7452, 15177, 'Usopp Pirates', 0.4, 0, 0, 0),
    (15, 15670, 17757, 'Usopp Pirates', 0, 0.1, 0, 0),
    (15, 18089, 28951, 'Kuro and Luffy', 0.3, 0.1, 0, 0),
    (15, 29113, 32921, 'Kuro and Luffy', 0.4, 0.1, 0, 0.35),
    (16, 5581, 12018, 'Protect Kaya', 0.3, 0.1, 0.35, 0),
    (16, 12102, 15377, 'Protect Kaya', 0.4, 0.1, 0, 0),
    (16, 15611, 18862, 'Out of the Bag', 0.3, 0.1, 0, 0),
    (16, 20079, 32920, 'Out of the Bag', 0.3, 0.1, 0, 0.35),
    (17, 3399, 14145, 'Kuro falls', 0.3, 0, 0.35, 0.35),
    (17, 14495, 22032, 'Usopp Pirates disband', 0, 0.1, 0.35, 0),
    (17, 22279, 32920, 'Going Merry', 0.3, 0.1, 0, 0),
    (17, 32920, 32991, 'To Be Continued', 0, 0, 0, 0),
]
FR = sum(s[2] - s[1] for s in SEGS) + HOLD
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
