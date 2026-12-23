"""Whole Cake Island 03 = manga ch. 831 (end) to 837 (first half), from anime eps 792 to 798.

Paced tighter than One Pace over the same story (tools/pacing): what they drop is dropped, then more stares, pans and repeated running.
Music rings out under the next shot where nobody speaks (columns 5 to 8).
Cut because the chapters don't have it: recaps, title cards, eyecatches, previews, long silent stares and walks, Luffy chasing the fakes in the woods, apple juice with
Pound, the replayed starts after the ad breaks, Jimbei's flashback, the replay of Brulee's attack, Big Mom sending Cracker out, the Thriller Bark
flashback (the vivre card stays), and Urouge's fight with Cracker, which the manga only mentions.
Edges are decoded-frame numbers [start, end); decoded frame n is SHOWN at (n+1)*FD. LATE was measured per episode on the shared opening narration.
  build_wci03.py audio | list   (encode_wci03.py makes the picture)"""
import subprocess, sys, wave, numpy as np
W = '/home/user/work/wci3'; FD = 1001 / 24000; SR = 48000; SPF = 2002
EPS = range(792, 799); FONTS = '/home/user/work/wci3/fonts779'
SRCS = {e: f'{W}/src/ep{e}.mkv' for e in EPS}; SUBS = {e: (f'{W}/sub{e}.ass', FONTS) for e in EPS}   # restyled by subs_wci03.py
LATE = {e: FD + .080 - .1185 + d for e, d in zip(EPS, (.0042, .0024, .0139, .0296, .0177, .0261, -.0488))}
CARD = (798, 33086, 33206)
CREDIT = ''.join(f"drawtext=fontfile={FONTS}/OpenSans-Semibold.ttf:text='{t}':fontsize=60:fontcolor=0xF2F2F2:x=1746-tw/2:y={y}:enable='gte(n,{CARD[1]})'," for t, y in (('Edited by', 470), ('Teshun', 546)))
# (episode, start, end, label, s of sound before the cut, s after the end, s of fade-in inside the piece, s of fade-out inside it)
SEGS = [
    (792, 0, 3596, 'Opening', 0, 0, 0, 0),
    (792, 8433, 8969, 'The Seducing Woods; Randolph', 0.05, 1, 0.3, 0),
    (792, 9185, 9751, 'The Seducing Woods; Randolph', 0.8, 0.5, 0.3, 0),
    (792, 10038, 11761, 'The Seducing Woods; Randolph', 0.05, 0.5, 0, 0),
    (792, 11850, 12664, 'The Seducing Woods; Randolph', 0.4, 1, 0, 0),
    (792, 12915, 14571, 'The Seducing Woods; Randolph', 0.4, 1, 0, 0),
    (792, 14780, 14873, 'The Seducing Woods; Randolph', 0.8, 1, 0.3, 0),
    (792, 15339, 17800, 'The Seducing Woods; Randolph', 0.8, 0.5, 0.3, 0),
    (792, 17937, 18613, 'The Seducing Woods; Randolph', 0.4, 0.5, 0, 0),
    (792, 18725, 19038, 'The Seducing Woods; Randolph', 0.8, 0.1, 0.3, 0.3),
    (792, 23440, 24933, 'Yonji and Sanji; Brulee', 0.8, 0.5, 0.25, 0),
    (792, 25232, 25894, 'Yonji and Sanji; Brulee', 0.4, 0.5, 0, 0),
    (792, 25988, 28895, 'Yonji and Sanji; Brulee', 0.8, 0.5, 0.3, 0),
    (792, 29061, 31336, 'Yonji and Sanji; Brulee', 0.8, 0.5, 0.3, 0),
    (792, 31501, 33088, 'Yonji and Sanji; Brulee', 0.8, 1.6, 0.3, 0),
    (793, 7462, 8351, 'Judge', 0.05, 1, 0, 0),
    (793, 8537, 8931, 'Judge', 0.4, 1, 0, 0),
    (793, 9048, 10185, 'Judge', 0.8, 0.5, 0.2, 0),
    (793, 10334, 10423, 'Judge', 0.4, 1, 0, 0),
    (793, 11350, 11463, 'Judge', 0.8, 0.5, 0.3, 0),
    (793, 11640, 11776, 'Judge', 0.4, 0.5, 0, 0),
    (793, 11883, 12113, 'Judge', 0.4, 0.5, 0, 0),
    (793, 12171, 12503, 'Judge', 0.4, 1, 0, 0),
    (793, 12606, 12714, 'Judge', 0.8, 0.5, 0.3, 0),
    (793, 12939, 13157, 'Judge', 0.4, 0.5, 0, 0),
    (793, 14256, 15252, 'Judge', 0.8, 0.08, 0.3, 0),
    (793, 15310, 17050, 'Judge', 0.02, 0.03, 0, 0),
    (793, 17164, 17885, 'Judge', 0.8, 0.5, 0.3, 0),
    (793, 19739, 19985, 'The duel', 0.4, 0.03, 0, 0),
    (793, 20059, 21654, 'The duel', 0.02, 1, 0, 0),
    (793, 21893, 22290, 'The duel', 0.8, 1, 0.3, 0),
    (793, 22937, 23233, 'Father and son', 0.8, 0.5, 0.3, 0),
    (793, 23395, 25259, 'Father and son', 0.4, 0.03, 0, 0),
    (793, 26668, 27553, 'Father and son', 0.4, 0.5, 0, 0),
    (793, 27716, 27921, 'Father and son', 0.4, 1, 0, 0),
    (793, 28039, 28079, 'Father and son', 0.8, 0.5, 0.3, 0),
    (793, 28153, 28259, 'Father and son', 0.4, 0.5, 0, 0),
    (793, 28312, 28560, 'Father and son', 0.8, 0.5, 0.24, 0),
    (793, 28714, 28838, 'Father and son', 0.8, 0.5, 0.3, 0),
    (793, 28946, 29399, 'Father and son', 0.8, 0.5, 0.3, 0),
    (793, 29474, 29785, 'Father and son', 0.4, 1, 0, 0),
    (793, 29887, 30412, 'Father and son', 0.4, 0.5, 0, 0),
    (793, 30619, 30823, 'Father and son', 0.4, 0.03, 0, 0),
    (793, 30939, 31235, 'Father and son', 0.8, 0.3, 0.3, 0.6),
    (793, 31314, 31405, 'Father and son', 0.8, 0.5, 0.24, 0),
    (793, 31625, 31702, 'Father and son', 0.8, 0.5, 0.3, 0),
    (793, 31838, 32208, 'Father and son', 0.4, 0.5, 0, 0),
    (793, 32325, 32455, 'Father and son', 0.05, 0.5, 0.2, 0),
    (793, 32505, 32971, 'Father and son', 0.8, 0.5, 0.3, 0),
    (793, 33028, 33086, 'Father and son', 0.4, 0.1, 0, 0),
    (794, 7899, 8086, 'Reiju', 0.8, 0.03, 0.6, 0),
    (794, 8286, 10186, 'Reiju', 0.07, 1, 0, 0),
    (794, 10474, 10632, 'Reiju', 0.4, 0.5, 0, 0),
    (794, 11441, 12105, 'Zeff', 0.8, 0.3, 0.3, 0),
    (794, 12185, 14183, 'Zeff', 0.2, 0.4, 0.25, 0),
    (794, 23338, 23466, 'The bracelets', 0, 0.3, 0, 0),
    (794, 23539, 24059, 'The bracelets', 0.4, 0.5, 0, 0),
    (794, 24377, 28578, 'The bracelets', 0.8, 1, 0.08, 0),
    (794, 31409, 33102, "Zeff's hands", 0.4, 1.5, 0, 0),
    (794, 20001, 20468, 'Sweet City', 0.05, 1, 0.3, 0),
    (795, 6660, 7370, 'The paper: Jimbei', 0.1, 0.03, 0.15, 0),
    (795, 7496, 8354, 'The paper: Jimbei', 0.07, 0.05, 0, 0),
    (795, 9114, 9574, 'Pudding; Pekoms and Bege', 0.02, 0.45, 0.15, 0),
    (795, 9673, 11754, 'Pudding; Pekoms and Bege', 0.4, 0.5, 0, 0),
    (795, 11818, 14381, 'Pudding; Pekoms and Bege', 0.8, 0.41, 0.3, 0),
    (795, 14514, 15226, 'Pudding; Pekoms and Bege', 0.74, 0.03, 0, 0),
    (795, 15293, 16050, 'Pudding; Pekoms and Bege', 0.07, 0.5, 0.3, 0),
    (795, 16372, 16801, 'Pudding; Pekoms and Bege', 0.4, 0.5, 0, 0),
    (795, 16884, 17023, 'Pudding; Pekoms and Bege', 0.4, 0.5, 0, 0),
    (795, 17673, 17990, 'Bege shoots', 0.8, 0.5, 0.3, 0),
    (795, 18064, 18119, 'Bege shoots', 0.4, 0.5, 0, 0),
    (795, 18259, 18351, 'Bege shoots', 0.4, 0.5, 0, 0),
    (795, 20896, 21020, 'Big Mom and Caesar; the fakes', 0.8, 0.5, 0.3, 0),
    (795, 21089, 21483, 'Big Mom and Caesar; the fakes', 0.4, 0.5, 0, 0),
    (795, 21836, 22098, 'Big Mom and Caesar; the fakes', 0.4, 0.5, 0, 0),
    (795, 22280, 22770, 'Big Mom and Caesar; the fakes', 0.4, 0.5, 0, 0),
    (795, 22834, 24157, 'Big Mom and Caesar; the fakes', 0.4, 0.5, 0, 0),
    (795, 24435, 27484, 'Big Mom and Caesar; the fakes', 0.07, 0.5, 0.21, 0),
    (795, 27610, 29119, 'Big Mom and Caesar; the fakes', 0.8, 0.5, 0.3, 0),
    (795, 29200, 30654, 'Big Mom and Caesar; the fakes', 0.8, 0.5, 0.12, 0),
    (795, 30790, 30848, 'Big Mom and Caesar; the fakes', 0.8, 0.33, 0.3, 0),
    (795, 30998, 32337, 'Big Mom and Caesar; the fakes', 0.4, 0.5, 0, 0),
    (795, 32418, 32622, 'Big Mom and Caesar; the fakes', 0.4, 1, 0, 0),
    (795, 32771, 32883, 'Big Mom and Caesar; the fakes', 0.8, 1, 0.3, 0),
    (796, 5861, 5928, 'Leave or Life', 0.8, 1, 0.3, 0),
    (796, 6114, 6233, 'Leave or Life', 0.8, 1, 0, 0),
    (796, 6997, 7399, 'Leave or Life', 0.4, 0.5, 0, 0),
    (796, 7559, 8201, 'Leave or Life', 0.06, 1, 0.26, 0),
    (796, 8759, 11386, 'The giant woman', 0.06, 0.1, 0.19, 0.3),
    (796, 11956, 13362, 'Brulee', 0.02, 0.03, 0.5, 0),
    (796, 13428, 15047, 'Brulee', 0.05, 1, 0, 0),
    (796, 15162, 15279, 'Brulee', 0.4, 0.33, 0, 0),
    (796, 15353, 15917, 'Brulee', 0.05, 0.5, 0, 0),
    (796, 15983, 16729, 'Brulee', 0.4, 1, 0, 0),
    (796, 16809, 16958, 'Brulee', 0.8, 0.5, 0, 0),
    (796, 17048, 17405, 'Brulee', 0.8, 1, 0.13, 0),
    (796, 17609, 18379, 'Brulee', 0.8, 1, 0.3, 0),
    (796, 18645, 18740, 'Brulee', 0.8, 0.5, 0.3, 0),
    (796, 18946, 19158, 'Brulee', 0.8, 0.5, 0.3, 0),
    (796, 19506, 19800, 'Homies', 0.8, 0.5, 0.3, 0),
    (796, 19928, 20013, 'Homies', 0.05, 0.5, 0, 0),
    (796, 20094, 21237, 'Homies', 0.4, 0.5, 0, 0),
    (796, 21342, 22169, 'Homies', 0.8, 1, 0.3, 0),
    (796, 22818, 23772, 'Homies', 0.4, 0.5, 0, 0),
    (796, 25750, 26051, 'King Baum; Cracker', 0.03, 0.31, 0, 0),
    (796, 26148, 29017, 'King Baum; Cracker', 0.4, 0.67, 0, 0),
    (796, 29166, 31254, 'King Baum; Cracker', 0.02, 0.3, 0, 0.6),
    (796, 31729, 32373, 'King Baum; Cracker', 0.8, 1, 0.3, 0),
    (796, 32518, 33105, 'King Baum; Cracker', 0.8, 1.8, 0.3, 0),
    (797, 7722, 8136, 'Cracker', 0, 0.03, 0, 0),
    (797, 8662, 9890, 'Cracker', 0.4, 0.08, 0, 0),
    (797, 10269, 11036, 'Cracker', 0.07, 0.13, 0, 0),
    (797, 11185, 11652, 'Cracker', 0.03, 0.5, 0, 0),
    (797, 11717, 13547, 'Cracker', 0.4, 0.3, 0, 0),
    (797, 16307, 17358, "Lola's vivre card", 0.8, 0.5, 0.3, 0),
    (797, 17398, 17748, "Lola's vivre card", 0.4, 0.5, 0, 0),
    (797, 17820, 18721, "Lola's vivre card", 0.4, 0.5, 0, 0),
    (797, 18776, 18847, "Lola's vivre card", 0.4, 0.5, 0, 0),
    (797, 18919, 19456, "Lola's vivre card", 0.4, 0.5, 0, 0),
    (797, 19510, 19653, "Lola's vivre card", 0.4, 0.5, 0, 0),
    (797, 19763, 19877, "Lola's vivre card", 0.4, 1, 0, 0),
    (797, 20586, 20678, 'Noble Croc; the vivre card', 0.8, 1, 0.3, 0),
    (797, 20767, 21514, 'Noble Croc; the vivre card', 0.8, 0.5, 0.3, 0),
    (797, 21694, 22570, 'Noble Croc; the vivre card', 0.4, 0.29, 0, 0),
    (797, 22751, 22803, 'Noble Croc; the vivre card', 0.4, 0.5, 0, 0),
    (797, 22847, 25782, 'Noble Croc; the vivre card', 0.4, 1, 0, 0),
    (797, 25965, 26621, 'Noble Croc; the vivre card', 0.4, 1, 0, 0),
    (797, 26844, 27037, 'Noble Croc; the vivre card', 0.8, 0.03, 0, 0),
    (797, 27335, 29818, 'Noble Croc; the vivre card', 0.8, 0.5, 0, 0),
    (797, 30022, 30315, 'Noble Croc; the vivre card', 0.4, 0.03, 0, 0),
    (797, 30452, 31364, 'Noble Croc; the vivre card', 0.02, 1, 0, 0),
    (797, 31554, 32144, 'Noble Croc; the vivre card', 0.4, 0.5, 0, 0),
    (797, 32240, 32891, 'Noble Croc; the vivre card', 0.8, 1, 0.3, 0),
    (797, 33004, 33087, 'Noble Croc; the vivre card', 0.4, 1, 0, 0.3),
    (798, 11922, 11983, 'Gear Two', 0.8, 0.5, 0.25, 0),
    (798, 12159, 12351, 'Gear Two', 0.4, 0.5, 0, 0),
    (798, 12447, 14645, 'Gear Two', 0.4, 0.3, 0, 0),
    (798, 14975, 15549, 'Gear Two', 0.4, 0.03, 0, 0),
    (798, 15667, 16153, 'Gear Two', 0.4, 1, 0, 0),
    (798, 16278, 17273, 'Gear Two', 0.4, 0.5, 0, 0),
    (798, 17360, 17500, 'Gear Two', 0.4, 0.3, 0, 0.4),
    (798, 17808, 17937, 'Out of there', 0.1, 0.5, 0, 0),
    (798, 18008, 18385, 'Out of there', 0.8, 0.5, 0.3, 0),
    (798, 18446, 18520, 'Out of there', 0.4, 1, 0, 0),
    (798, 18643, 18907, 'Out of there', 0.4, 0.5, 0, 0),
    (798, 19093, 19544, 'Out of there', 0.8, 2.6, 0.25, 0),
    (798, 19962, 20057, 'The Worst Generation', 0, 0.5, 0, 0),
    (798, 20178, 21893, 'The Worst Generation', 0.8, 0.5, 0.29, 0),
    (798, 24121, 26378, 'Nami and the homies; Luffy vs Cracker; To be continued', 0.02, 0.03, 0, 0),
    (798, 27321, 27651, 'Nami and the homies; Luffy vs Cracker; To be continued', 0.4, 1, 0, 0),
    (798, 27830, 28671, 'Nami and the homies; Luffy vs Cracker; To be continued', 0.8, 1, 0.3, 0),
    (798, 28866, 29058, 'Nami and the homies; Luffy vs Cracker; To be continued', 0.4, 0.5, 0, 0),
    (798, 29489, 29642, 'Nami and the homies; Luffy vs Cracker; To be continued', 0.4, 0.5, 0, 0),
    (798, 29773, 30628, 'Nami and the homies; Luffy vs Cracker; To be continued', 0.07, 1, 0, 0),
    (798, 30776, 31279, 'Nami and the homies; Luffy vs Cracker; To be continued', 0.8, 0.5, 0.3, 0),
    (798, 31617, 33206, 'Nami and the homies; Luffy vs Cracker; To be continued', 0.4, 0, 0, 0),
]
FR = sum(s[2] - s[1] for s in SEGS)
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
def pcm(ep): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', SRCS[ep], '-map', '0:a:m:language:jpn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def audio():
    out = np.zeros((FR * SPF, 2), np.float32); have = None
    for i, ((ep, a, b, _, pre, post, fi, fo), p) in enumerate(zip(SEGS, starts())):
        if have != ep: X = None; X = {ep: pcm(ep)}; have = ep   # one episode at a time: all seven don't fit in memory
        n = (b - a) * SPF; s = a * SPF + int(LATE[ep] * SR); last = i + 1 == len(SEGS)
        A, B = int(pre * SR), int(post * SR); s0 = max(s - A, 0); A -= s0 - (s - A) if s - A < 0 else 0; y = X[ep][s0:s0 + A + n + B].copy()
        L = max(int((pre + fi) * SR), 240); y[:L] *= np.sin(np.linspace(0, np.pi / 2, L))[:, None]
        L = max(int((post + fo) * SR), 240) if not last else int(.6 * SR); y[-L:] *= np.cos(np.linspace(0, np.pi / 2, L))[:, None]
        q = p * SPF - A; d = max(-q, 0); q += d; y = y[d:]; e = min(q + len(y), len(out)); out[q:e] += y[:e - q]
    print('peak dBFS', round(20 * np.log10(np.abs(out).max()), 2))
    with wave.open(f'{W}/master.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); [w.writeframes((np.clip(out[k:k + SR * 60], -.97, .97) * 32767).astype('<i2').tobytes()) for k in range(0, len(out), SR * 60)]
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'list':
        for s, p in zip(SEGS, starts()): print(f'{p*FD:8.3f} frame {p:6d}  ep{s[0]} {(s[1]+1)*FD:8.2f}-{(s[2]+1)*FD:8.2f}  {s[3]}')
        print(f'total {FR*FD:.3f} s, {FR} frames')
    else: audio()
