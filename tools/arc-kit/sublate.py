"""sublate.py CUTS.npy SUBS.ass: how many frames an episode's own subtitles run late against its picture. Lines are often timed to end on a shot change, so the most common
distance (shot change - line end) is the error; a clear peak has 10+ times the usual count. Wano (Anime Time files): 3 to 12 frames, different in every episode."""
import sys, numpy as np
F = 1001 / 24000; T = lambda v: (lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s))(*v.split(':')); c = np.load(sys.argv[1]).ravel(); h = np.zeros(61)
for l in open(sys.argv[2], encoding='utf-8-sig', errors='replace'):
    if l.startswith('Dialogue'):
        d = c - T(l.split(',', 9)[2]) / F
        for x in d[np.abs(d) < 30]: h[int(round(x)) + 30] += 1
s = h + .6 * np.r_[h[1:], 0] + .6 * np.r_[0, h[:-1]]; k = int(s.argmax()); print('late by', 30 - k, 'frames; peak', round(s[k]), 'usual', round(float(np.median(s))))
