"""Baratie = manga ch. 42 to 68, from anime eps 19 to 30. Sub and Dub from one edit (../arc-kit/dual.py). Whole scenes play uncut: only recaps, break cards and a few whole scenes go (the owner's rule after the first cut's 7-20 s trims jumped). Zoro and Kuina's story (ep 19, ch. 5) is told at the end of the Mihawk duel, right before the vow."""
W = '/home/user/work/ba'; NAME = 'CanonPiece_Baratie'; TITLE = 'CanonPiece Baratie'; FD = 1001 / 24000
EPS = range(19, 31); SRCS = {e: f'{W}/src/{e}.mkv' for e in EPS}; SUBS = {e: f'{W}/subs/{e}.full.ass' for e in EPS}
GAIN = {'j': {19: -0.2, 20: -0.5, 21: -0.4, 22: -0.6, 23: -0.6, 24: -1.3, 25: -2.2, 26: -0.7, 27: -1.0, 28: -0.5, 29: -0.7, 30: 0.6, 'op': 0.5}, 'e': {19: 5.7, 20: 5.8, 21: 5.8, 22: 5.3, 23: 5.6, 24: 5.2, 25: 4.5, 26: 5.5, 27: 5.4, 28: 5.3, 29: 5.3, 30: 6.2, 'op': 5.9}}
OFF = {e: 182.4 for e in EPS}   # ms the placed sound sat late: from ep 27 the release holds its English track exactly 1 s later, i.e. at 0.0 as shipped, so the old 1184 ms (picked by eye on Romance Dawn) is 182.4 too much; mouths against voices agree (~210)
CARD = (30, 32921, 32992); HOLD = 48; OPENC = '8,42'
SEGS = [
    (19, 0, 2662, 'Opening', 0, 0, 0, 0),
    (19, 2662, 4006, 'Cannon practice on the Merry', 0, 0, 0, 0.5),
    (19, 29635, 32731, 'Usopp, a musician, Johnny attacks', 0, 0, 0.5, 0.5),
    (20, 5472, 18510, 'Johnny and Yosaku; the Baratie; chores; Sanji and Fullbody', 0, 0, 0.5, 0.5),
    (20, 18859, 32837, 'Johnny and Yosaku; the Baratie; chores; Sanji and Fullbody', 0, 0, 0.5, 0.5),
    (21, 4125, 16472, 'Patty; Gin; Sanji feeds him; the kitchen; Don Krieg', 0, 0, 0.5, 0.5),
    (21, 16822, 32921, 'Patty; Gin; Sanji feeds him; the kitchen; Don Krieg', 0, 0, 0.5, 0.5),
    (22, 4017, 7797, 'Krieg arrives, begs and strikes; Zeff gives the food', 0, 0, 0.5, 0.5),
    (22, 9034, 19638, 'Krieg arrives, begs and strikes; Zeff gives the food', 0, 0, 0.5, 0.5),
    (22, 19985, 21446, 'Krieg arrives, begs and strikes; Zeff gives the food', 0, 0, 0.5, 0.5),
    (22, 22714, 32918, 'Krieg arrives, begs and strikes; Zeff gives the food', 0, 0, 0.5, 0.5),
    (23, 5202, 14644, "Krieg's fleet; King of the Pirates; Hawk-Eye; Nami is gone", 0, 0, 0.5, 0.5),
    (23, 16231, 21147, "Krieg's fleet; King of the Pirates; Hawk-Eye; Nami is gone", 0, 0, 0.5, 0.5),
    (23, 21495, 32124, "Krieg's fleet; King of the Pirates; Hawk-Eye; Nami is gone", 0, 0, 0.5, 0.5),
    (24, 3461, 6219, 'Mihawk; the duel', 0, 0, 0.5, 0.5),
    (24, 7102, 17288, 'Mihawk; the duel', 0, 0, 0.5, 0.5),
    (24, 17636, 29440, 'Mihawk; the duel', 0, 0, 0.5, 0.5),
    (19, 10373, 10892, 'Zoro and Kuina', 0, 0, 0.5, 0.5),
    (19, 12295, 12655, 'Zoro and Kuina', 0, 0, 0.5, 0.5),
    (19, 14552, 15776, 'Zoro and Kuina', 0, 0, 0.5, 0.5),
    (19, 16126, 22180, 'Zoro and Kuina', 0, 0.5, 0.5, 0.5),
    (19, 26612, 27377, 'Zoro and Kuina', 0, 0, 0.5, 0.5),
    (24, 29440, 32802, 'The vow; the deal with Zeff', 0, 0, 0.5, 0.5),
    (25, 4094, 8192, 'The deal; the fins open; Patty and Carne; Pearl', 0, 0, 0.5, 0.5),
    (25, 9392, 16856, 'The deal; the fins open; Patty and Carne; Pearl', 0, 0, 0.5, 0.5),
    (25, 17204, 20013, 'The deal; the fins open; Patty and Carne; Pearl', 0, 0.5, 0.5, 0.5),
    (25, 21178, 32418, 'The deal; the fins open; Patty and Carne; Pearl', 0, 0, 0.5, 0.5),
    (26, 2902, 15704, 'Pearl and Gin; Sanji and Zeff on the rock', 0, 0, 0.5, 0.5),
    (26, 16054, 32906, 'Pearl and Gin; Sanji and Zeff on the rock', 0, 0, 0.5, 0.5),
    (27, 4500, 16784, 'Gin against Sanji; the poison gas', 0, 0, 0.5, 0.5),
    (27, 17132, 24248, 'Gin against Sanji; the poison gas', 0, 0, 0.5, 0.5),
    (27, 26035, 32658, 'Gin against Sanji; the poison gas', 0, 0, 0.5, 0.5),
    (28, 5723, 18175, 'Luffy against Krieg', 0, 0, 0.5, 0.5),
    (28, 18522, 32813, 'Luffy against Krieg', 0, 0, 0.5, 0.5),
    (29, 5480, 15752, 'The hammer; Krieg falls; Sanji saves Luffy', 0, 0, 0.5, 0.5),
    (29, 16102, 21739, 'The hammer; Krieg falls; Sanji saves Luffy', 0, 0, 0.5, 0.5),
    (29, 22681, 31462, 'The hammer; Krieg falls; Sanji saves Luffy', 0, 0, 0.5, 0.5),
    (30, 5965, 16328, 'The soup; farewell; set sail', 0, 0, 0.5, 0.5),
    (30, 16678, 32266, 'The soup; farewell; set sail', 0, 0, 0.5, 0),
    (30, 32921, 32992, 'To Be Continued', 2.1, 0, 0, 0),
]
FR = sum(s[2] - s[1] for s in SEGS) + HOLD
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
