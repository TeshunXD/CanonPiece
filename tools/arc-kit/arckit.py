#!/usr/bin/env python3
"""arc-kit: analysis tools for cutting a CanonPiece arc release (episodes -> one continuous video).

Subcommands (run with -h for options):
  scan     EP [--prev EP]           one-episode report: chapters, recap vs previous episode, scene cuts, frozen
                                    holds, long no-dialogue stretches, loudness, and the eng-jpn sync gap (D) map
  cutpoint EP T [--win S]           best frame to cut at near source time T: shot boundaries, speech, subtitles,
                                    audio level, ranked with reasons
  listen   EP T0 T1 [--offset MS]   "hear" a stretch: word timings (speech recognition), speech/music/silence,
                                    loudness, and a PNG with frames + spectrogram + subtitle/word bars
  joins    SEGMENTS.py [--png]      check every join of an edit as it will play (audio offsets applied):
                                    clipped words/lines, mid-shot cuts, level jumps, frozen frames; PNG card per join
  dups     SEGMENTS.py              footage that plays twice in the edit (recaps, reused flashbacks)
  sync     EP [--step S]            eng-jpn gap D over the episode (feeds jpn_offset = E_ENG + D)

SEGMENTS.py is an edit module like tools/orange-town/segments_ot.py: it defines E {source: path},
SUBS {source: [ass files]}, W (working dir holding subs/), SEGS [(source, start, end, label, fade_in, fade_out)],
and OFFSETS {segment index: ms} (the Japanese track is read from t - OFFSET for a frame at source time t).

Only ffmpeg, numpy and Pillow are required. faster-whisper (pip install faster-whisper) adds word timings;
without it, speech is estimated from the audio and the subtitles.
"""
import argparse, glob, importlib.util, json, os, re, subprocess, sys
import numpy as np

FD = 1001 / 24000                      # one frame at 23.976 fps
CACHE = os.environ.get('ARCKIT_CACHE', '/home/user/work/cache')
E_ENG = 1184.0                          # ms the English track runs early vs picture in these releases (see SKILL.md)


# ---------------------------------------------------------------- basics
def run(cmd, text=False):
    return subprocess.run(cmd, capture_output=True, check=True, text=text).stdout


def chapters(src):
    out = json.loads(run(['ffprobe', '-v', 'error', '-show_chapters', '-of', 'json', src], text=True))
    return [(float(c['start_time']), float(c['end_time']), c.get('tags', {}).get('title', '')) for c in out['chapters']]


def tracks(src):
    out = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', src], text=True))
    return [(s['index'], s['codec_type'], s.get('tags', {}).get('language', '?')) for s in out['streams']]


def audio(src, t0, dur, lang='jpn', sr=16000):
    """Mono float32 at sr, sample 0 = source time t0 (zeros before 0 s)."""
    pad = 0
    if t0 < 0:
        pad = int(round(-t0 * sr)); dur += t0; t0 = 0.0
    raw = run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.6f}', '-i', src, '-t', f'{max(dur, 0.01):.6f}', '-map',
               f'0:a:m:language:{lang}', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'])
    x = np.frombuffer(raw, np.float32)
    return np.concatenate([np.zeros(pad, np.float32), x]) if pad else x


def frames(src, t0, n, size=(160, 120)):
    raw = run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.6f}', '-i', src, '-frames:v', str(n), '-map', '0:v:0',
               '-vf', f'scale={size[0]}:{size[1]}', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'])
    return np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0], 3)


def thumbs(src):
    """16x12 grey thumbnail of every frame (cached). Row k = frame at k*FD."""
    os.makedirs(CACHE, exist_ok=True)
    key = re.sub(r'[^A-Za-z0-9]+', '_', os.path.basename(src))
    p = f'{CACHE}/{key}.thumbs.npy'
    if not os.path.exists(p) or os.path.getmtime(p) < os.path.getmtime(src):
        raw = run(['ffmpeg', '-v', 'error', '-i', src, '-map', '0:v:0', '-vf', 'scale=16:12:flags=area,format=gray',
                   '-f', 'rawvideo', '-'])
        np.save(p, np.frombuffer(raw, np.uint8).reshape(-1, 192))
    return np.load(p).astype(np.float32)


def shot_cuts(th, a=0, b=None):
    """Frame-accurate scene cuts in [a, b): list of (time of first frame of new shot, strength)."""
    i0 = max(int(a / FD), 1); i1 = len(th) - 1 if b is None else min(int(b / FD), len(th) - 1)
    d = np.abs(np.diff(th[i0 - 1:i1 + 1], axis=0)).mean(1)
    out = []
    for k in range(1, len(d) - 1):
        if d[k] > 14 and d[k] > 2.5 * max(d[k - 1], d[k + 1]):
            out.append(((i0 + k) * FD, float(d[k])))
    return out


def edge(th, t):
    """How clean a cut at source time t is in the picture: (clean?, reason)."""
    k = int(round(t / FD))
    if k < 3 or k + 3 >= len(th): return True, 'file edge'
    d = np.abs(np.diff(th[k - 3:k + 3], axis=0)).mean(1)      # d[2] = change from frame k-1 to frame k
    if d[1:4].max() > 6: return True, 'on a shot change'
    if min(th[k - 1].std(), th[k].std()) < 6: return True, 'on a black/white/flat frame'
    if d.max() < 0.5: return True, 'inside a still hold (fine if trimming a freeze)'
    lum = th[k - 3:k + 3].mean(1)
    if abs(lum[-1] - lum[0]) > 12 and np.all(np.diff(lum) * np.sign(lum[-1] - lum[0]) >= -0.5): return True, 'in a fade'
    return False, 'mid-shot'


def holds(th, a, b, still=0.6, min_len=3.0):
    """Frozen/near-still stretches >= min_len s: (start, end)."""
    i0, i1 = int(a / FD), min(int(b / FD), len(th) - 1)
    d = np.abs(np.diff(th[i0:i1 + 1], axis=0)).mean(1) < still
    out, k = [], 0
    while k < len(d):
        if d[k]:
            j = k
            while j < len(d) and d[j]: j += 1
            if (j - k) * FD >= min_len: out.append(((i0 + k) * FD, (i0 + j + 1) * FD))
            k = j
        else:
            k += 1
    return out


def ass_lines(path):
    def ts(x):
        h, m, s = x.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
    out = []
    for L in open(path, encoding='utf-8-sig', errors='replace'):
        if L.startswith('Dialogue'):
            p = L.split(',', 9)
            txt = re.sub(r'{[^}]*}', '', p[9]).replace('\\N', ' ').strip()
            if txt and not re.match(r'^m \d', txt):
                out.append((ts(p[1]), ts(p[2]), p[3], txt))
    return out


def dialogue(sub_paths):
    """Spoken-line subtitles only (signs/songs/typesetting dropped)."""
    out = []
    for p in sub_paths:
        for a, b, style, txt in ass_lines(p):
            st = style.lower()
            if re.search(r'song|sign|tit+le|ending|opening|karaoke|note|op-|op -|top', st): continue
            if not re.search(r'sub|main|default|dialog|narrat|italic|flashback|thought', st): continue
            out.append((a, b, txt))
    return sorted(out)


def rms_db(x, sr, win=0.1):
    n = int(sr * win); m = len(x) // n
    if m == 0: return np.array([])
    return 20 * np.log10(np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1)) + 1e-6)


def speech_band_ratio(x, sr, win=0.1):
    """Per-window share of energy in 300-3400 Hz with strong 4 Hz-ish modulation proxy: crude speech hint."""
    n = int(sr * win); m = len(x) // n
    if m == 0: return np.array([])
    f = np.fft.rfft(x[:m * n].reshape(m, n) * np.hanning(n), axis=1)
    p = np.abs(f) ** 2; fr = np.fft.rfftfreq(n, 1 / sr)
    band = p[:, (fr > 300) & (fr < 3400)].sum(1); tot = p.sum(1) + 1e-12
    return band / tot


_WHISPER = None


def words(src, t0, dur, lang='jpn'):
    """Word timings (source seconds) from speech recognition, or None if faster-whisper is not installed."""
    global _WHISPER
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    if _WHISPER is None:
        _WHISPER = WhisperModel(os.environ.get('ARCKIT_WHISPER', 'small'), device='cpu', compute_type='int8')
    x = audio(src, t0, dur, lang)
    segs, _ = _WHISPER.transcribe(x, language={'jpn': 'ja', 'eng': 'en'}.get(lang, None), word_timestamps=True,
                                  vad_filter=False, condition_on_previous_text=False, beam_size=1)
    out, lev = [], rms_db(x, 16000, 0.02)
    for s in segs:
        for w in (s.words or []):
            if not w.word.strip() or w.end - w.start > 1.5 or w.probability < 0.05: continue
            seg = lev[int(w.start / 0.02):max(int(w.end / 0.02), int(w.start / 0.02) + 1)]
            if len(seg) and seg.max() < -42: continue           # "heard" in silence: recogniser invention
            out.append((t0 + w.start, t0 + w.end, w.word.strip(), float(w.probability)))
    return out


def sync_gap(src, t, win=20.0):
    """D = English minus Japanese (ms) at source time t, by onset-envelope cross-correlation. Returns (D, z)."""
    SR, HOP = 8000, 16

    def env(lang, t0, d):
        a = audio(src, t0, d, lang, SR); n = len(a) // HOP
        e = np.log(np.sqrt((a[:n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1e-4)
        o = np.maximum(0, e[3:] - e[:-3]); o = np.concatenate([np.zeros(3), o])
        return (o - o.mean()) / (o.std() + 1e-9)
    j = env('jpn', t, win); e = env('eng', t - 1.6, win + 3.2)
    c = np.correlate(e, j, 'valid') / len(j); k = int(np.argmax(c)); z = (c[k] - c.mean()) / (c.std() + 1e-9)
    if 0 < k < len(c) - 1:
        y0, y1, y2 = c[k - 1], c[k], c[k + 1]; den = y0 - 2 * y1 + y2
        if den: k = k + 0.5 * (y0 - y2) / den
    return k * HOP / SR * 1000 - 1600, float(z)


def load_edit(path):
    spec = importlib.util.spec_from_file_location('edit', path)
    m = importlib.util.module_from_spec(spec); sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
    spec.loader.exec_module(m)
    return m


def offset_at(off, t):
    if isinstance(off, (list, tuple)):
        return [d for t0, d in off if t0 <= t + 1e-9][-1] if any(t0 <= t for t0, _ in off) else off[0][1]
    return float(off)


# ---------------------------------------------------------------- picture output (Pillow only)
def spectro_png(x, sr, path, marks=(), bars=(), strip=None, title='', t0=0.0):
    """Spectrogram (0-8 kHz, log) with vertical marks [(t, colour, label)], bars [(a, b, row, colour, text)]
    and an optional frame strip on top. Times are absolute; t0 = time of x[0]."""
    from PIL import Image, ImageDraw
    n, hop = 512, int(sr * 0.01)
    m = max(1, (len(x) - n) // hop)
    w = np.hanning(n)
    S = np.abs(np.fft.rfft(np.stack([x[i * hop:i * hop + n] * w for i in range(m)]), axis=1)).T
    S = 20 * np.log10(S + 1e-6); S = np.clip((S - (S.max() - 80)) / 80, 0, 1)[::-1]
    H = 200
    rows = np.linspace(0, S.shape[0] - 1, H).astype(int)
    S = S[rows]
    col = np.stack([S ** 0.8 * 255, S ** 2 * 200, (1 - S) * 90 * (S > 0.05)], -1).astype(np.uint8)
    spec = Image.fromarray(col).resize((max(m, 600), H))
    W = spec.width; px = lambda t: int((t - t0) / (len(x) / sr) * W)
    top = 0 if strip is None else strip.shape[1]
    img = Image.new('RGB', (W, top + H + 22 + 16 * (1 + max([b[2] for b in bars], default=0)) + 20), (18, 18, 18))
    if strip is not None:
        k = strip.shape[0]; fw = W // k
        for i in range(k):
            img.paste(Image.fromarray(strip[i]).resize((fw, strip.shape[1])), (i * fw, 0))
    img.paste(spec, (0, top)); d = ImageDraw.Draw(img)
    lev = rms_db(x, sr, 0.02); y0 = top + H + 20
    for i, v in enumerate(lev):
        h = int(np.clip((v + 60) / 60, 0, 1) * 18)
        d.line([(int(i * W / len(lev)), y0), (int(i * W / len(lev)), y0 - h)], fill=(90, 160, 220))
    span = len(x) / sr
    for s in np.arange(np.ceil(t0 * 2) / 2, t0 + span, 0.5):
        d.line([(px(s), top + H), (px(s), top + H + 3)], fill=(200, 200, 200))
        if abs(s - round(s)) < 1e-6: d.text((px(s) + 2, top + H + 2), f'{s:.0f}', fill=(160, 160, 160))
    for a, b, row, c, txt in bars:
        y = top + H + 24 + 16 * row
        d.rectangle([px(a), y, max(px(b), px(a) + 1), y + 12], fill=c)
        d.text((px(a) + 2, y), txt[:max(1, (px(b) - px(a)) // 6)], fill=(0, 0, 0))
    for t, c, lab in marks:
        d.line([(px(t), top), (px(t), img.height - 18)], fill=c, width=2)
        d.text((px(t) + 3, img.height - 16), lab, fill=c)
    if title: d.text((4, top + 2), title, fill=(255, 255, 255))
    img.save(path)
    return path


# ---------------------------------------------------------------- commands
def cmd_sync(a):
    ch = chapters(a.ep); end = ch[-1][1] if ch else 1440
    print(f'D = English - Japanese (ms), {a.step:.0f}s windows; jpn_offset = {E_ENG:.0f} + D. "?" = weak match')
    row = []
    for t in np.arange(5, end - 20, a.step):
        d, z = sync_gap(a.ep, t, min(20.0, a.step))
        row.append(f'{t:.0f}:{d:+.0f}{"" if z > 6 else "?"}')
    print(' '.join(row))


def cmd_scan(a):
    src = a.ep; th = thumbs(src); dur = len(th) * FD
    print(f'== {os.path.basename(src)}  {dur:.1f}s  ' + ' '.join(f'{k}:{t}/{l}' for k, t, l in tracks(src) if t != 'attachment'))
    ch = chapters(src)
    for s, e, t in ch: print(f'   chapter {s:8.3f}-{e:8.3f}  {t}')
    story = [(s, e) for s, e, t in ch if re.search(r'part|story', t, re.I)] or [(0, dur)]
    if a.prev:
        pv = thumbs(a.prev); pch = chapters(a.prev)
        ps = [(s, e) for s, e, t in pch if re.search(r'part', t, re.I)] or [(0, len(pv) * FD)]
        pidx = np.concatenate([np.arange(int(s / FD), min(int(e / FD), len(pv))) for s, e in ps])
        P = pv[pidx]; P = P - P.mean(1, keepdims=True); pn = (P ** 2).sum(1)
        print('   recap check vs previous episode (runs >= 1 s):')
        for s, e in story[:2]:
            Q = th[int(s / FD):int(e / FD)]; Q = Q - Q.mean(1, keepdims=True)
            best = np.empty(len(Q))
            for i in range(0, len(Q), 512):
                q = Q[i:i + 512]; dd = (q ** 2).sum(1)[:, None] + pn[None] - 2 * q @ P.T
                best[i:i + 512] = np.sqrt(np.maximum(dd.min(1), 0) / 192)
            m = (best < 6) & (Q.std(1) > 8)
            k = 0
            while k < len(m):
                j = k
                while j < len(m) and m[j] == m[k]: j += 1
                if (j - k) * FD >= 1: print(f'      {s + k * FD:8.2f}-{s + j * FD:8.2f}  {"RECAP" if m[k] else "new"}')
                k = j
    subs = a.subs or []
    dl = dialogue(subs) if subs else []
    for s, e in story:
        cuts = shot_cuts(th, s, e)
        print(f'   story {s:.1f}-{e:.1f}: {len(cuts)} shots, avg {((e - s) / max(1, len(cuts))):.1f}s')
        talky = 0
        for h0, h1 in holds(th, s, e):
            if any(x < h1 and y > h0 for x, y, _ in dl): talky += 1; continue   # talking head: lips move, fine
            print(f'      frozen, no dialogue {h0:8.2f}-{h1:8.2f} ({h1 - h0:.1f}s)  <- trim candidate')
        if talky: print(f'      ({talky} still shots with dialogue over them not listed)')
        if dl:
            cur = s
            for x, y, _ in [l for l in dl if l[1] > s and l[0] < e] + [(e, e, '')]:
                if x - cur >= 20: print(f'      no dialogue {cur:8.2f}-{x:8.2f} ({x - cur:.1f}s)')
                cur = max(cur, y)
    x = audio(src, 0, dur, 'jpn', 8000)
    print(f'   jpn level: mean {np.mean(rms_db(x, 8000, 1.0)):.1f} dB (1 s RMS); use ffmpeg ebur128 for LUFS gains')


def rank_cuts(src, t, win, subs, side, lang='jpn', off_ms=0.0, inward=False):
    """Candidate cut frames near t. side='out' = segment ends here, 'in' = segment starts here.
    off_ms = the segment's audio offset: audio heard at picture time p comes from source audio p - off."""
    th = thumbs(src)
    cuts = shot_cuts(th, t - win, t + win)
    dl = dialogue(subs) if subs else []
    ws = words(src, t - win - off_ms / 1000 - 4, 2 * win + 6, lang)
    x = audio(src, t - win - off_ms / 1000, 2 * win, lang, 16000); lev = rms_db(x, 16000, 0.05)
    cands = [(c, f'shot cut ({s:.0f})') for c, s in cuts] + [(round(t / FD) * FD, 'requested time')]
    if inward:                                   # only shorten the segment, never pull in material that was cut
        cands = [(c, w) for c, w in cands if (c <= t + FD / 2 if side == 'out' else c >= t - FD / 2)]
    if side == 'in':                             # also offer the frames just after each word ending
        for w0, w1, *_ in (words(src, t - off_ms / 1000 - 4, 2 * win + 6, lang) or []):
            c = np.ceil((w1 + off_ms / 1000 + 0.05) / FD) * FD
            if t - FD / 2 <= c <= t + win: cands.append((c, 'just after a word ends'))
    out = []
    for c, why in cands:
        a_t = c - off_ms / 1000                                    # source-audio time cut along with frame c
        pen, notes = 0.0, [why]
        ok, why2 = edge(th, c)
        if not ok: pen += 2; notes.append('mid-shot')
        elif not why.startswith('shot'): notes.append(why2)
        for x0, x1, txt in dl:
            if x0 < c - 0.05 < x1 - 0.05:
                pen += 5; notes.append(f'splits subtitle "{txt[:40]}"'); break
        if ws:
            for w0, w1, wd, p in ws:
                if w0 + 0.02 < a_t < w1 - 0.02:
                    pen += 6; notes.append(f'cuts word "{wd}"'); break
            near = min([abs(a_t - w1) for w0, w1, *_ in ws if w1 <= a_t + 0.02] + [9])
            if side == 'out' and near < 0.15: pen += 1.5; notes.append(f'speech ends only {near * 1000:.0f} ms before')
            nxt = min([abs(w0 - a_t) for w0, *_ in ws if w0 >= a_t - 0.02] + [9])
            if side == 'in' and nxt < 0.12: pen += 1.5; notes.append(f'speech starts {nxt * 1000:.0f} ms after')
        i = int((a_t - (t - win - off_ms / 1000)) / 0.05)
        if 0 <= i < len(lev):
            L = lev[max(0, i - 2):i + 2].mean(); pen += max(0, (L + 35) / 10); notes.append(f'audio {L:.0f} dB')
        pen += abs(c - t) * 1.5
        out.append((pen, c, notes))
    return sorted(out), ws


def cmd_cutpoint(a):
    subs = a.subs or []
    ranked, ws = rank_cuts(a.ep, a.t, a.win, subs, a.side, off_ms=a.offset)
    print(f'cut candidates near {a.t:.3f} ({a.side}); lower score = cleaner')
    for pen, c, notes in ranked[:8]:
        print(f'  {c:9.3f}  score {pen:5.1f}  ' + '; '.join(notes))
    if ws is None: print('  (install faster-whisper for word-level checks)')


def cmd_listen(a):
    src = a.ep; t0, t1 = a.t0, a.t1; off = a.offset / 1000
    x = audio(src, t0 - off, t1 - t0, a.lang, 16000)
    ws = words(src, t0 - off, t1 - t0, a.lang) or []
    lev = rms_db(x, 16000, 0.25); sp = speech_band_ratio(x, 16000, 0.25)
    print(f'listen {t0:.2f}-{t1:.2f} ({a.lang}, offset {a.offset:.0f} ms; times below are picture time)')
    print('  level (dB per 0.25 s): ' + ' '.join(f'{v:.0f}' for v in lev))
    for w0, w1, wd, p in ws:
        print(f'  {w0 + off:8.2f}-{w1 + off:8.2f}  {wd}  ({p:.2f})')
    subs = a.subs or []
    dl = [l for l in dialogue(subs) if l[1] > t0 and l[0] < t1] if subs else []
    for x0, x1, txt in dl: print(f'  sub {x0:8.2f}-{x1:8.2f}  {txt}')
    n = 8; fr = frames(src, t0, int((t1 - t0) / FD) + 1, (160, 120))
    strip = fr[np.linspace(0, len(fr) - 1, n).astype(int)]
    bars = [(x0, x1, 0, (230, 210, 90), txt) for x0, x1, txt in dl] + \
           [(w0 + off, w1 + off, 1, (120, 220, 140), '') for w0, w1, *_ in ws]
    cuts = [(c, (255, 80, 80), 'cut') for c, _ in shot_cuts(thumbs(src), t0, t1)]
    p = spectro_png(x, 16000, a.png or f'{CACHE}/listen_{t0:.0f}.png', cuts, bars, strip,
                    f'{os.path.basename(src)} {t0:.2f}-{t1:.2f}  yellow=subtitles green=spoken words', t0)
    print('  picture:', p)


def cmd_joins(a):
    ed = load_edit(a.segments); W = getattr(ed, 'W', os.path.dirname(a.segments))
    offs = getattr(ed, 'OFFSETS', {}); outdir = a.out or f'{CACHE}/joins'; os.makedirs(outdir, exist_ok=True)
    subs_of = lambda s: [os.path.join(W, 'subs', f) for f in ed.SUBS[s]]
    T = 0.0; issues = 0
    for i in range(len(ed.SEGS) - 1):
        sa, a0, a1, la, _, fo = ed.SEGS[i]; sb, b0, b1, lb, fi, _ = ed.SEGS[i + 1]
        T += a1 - a0
        oa = offset_at(offs.get(i, 0), a1); ob = offset_at(offs.get(i + 1, 0), b0)
        flags, notes = [], []
        tha, thb = thumbs(ed.E[sa]), thumbs(ed.E[sb])
        ca, ra = edge(tha, a1); cb, rb = edge(thb, b0)
        if not fo and not ca: flags.append('A ends mid-shot')
        elif not fo and 'still' in ra: notes.append('A ends ' + ra)
        if not fi and not cb: flags.append('B starts mid-shot')
        elif not fi and 'still' in rb: notes.append('B starts ' + rb)
        for x0, x1, txt in dialogue(subs_of(sa)):
            if x0 < a1 - 0.1 < x1 - 0.15: flags.append(f'A cuts subtitle "{txt[:40]}" ({x1 - a1:.2f}s left)')
        for x0, x1, txt in dialogue(subs_of(sb)):
            if x0 + 0.15 < b0 < x1 - 0.15: flags.append(f'B starts inside subtitle "{txt[:40]}"')
        ua, ub = a1 - oa / 1000, b0 - ob / 1000             # source-audio times cut along with the picture
        wa = words(ed.E[sa], ua - 5, 6.0) or []
        wb = words(ed.E[sb], ub - 5, 8.0) or []
        for w0, w1, wd, p in wa:
            if w0 < ua - 0.03 and w1 > ua + 0.03 and not fo: flags.append(f'A clips spoken word "{wd}" ({(w1 - ua) * 1000:.0f} ms of it lost)')
        for w0, w1, wd, p in wb:
            if w0 < ub - 0.03 and w1 > ub + 0.03 and not fi: flags.append(f'B starts mid-word "{wd}" (last {(w1 - ub) * 1000:.0f} ms of it heard)')
        xa = audio(ed.E[sa], ua - 3, 3, 'jpn', 16000); xb = audio(ed.E[sb], ub, 3, 'jpn', 16000)
        La, Lb = rms_db(xa[-4800:], 16000, 0.3).mean(), rms_db(xb[:4800], 16000, 0.3).mean()
        if not fo and La > -24: notes.append(f"A's sound is still going at the cut ({La:.0f} dB): look at the card")
        if not fi and Lb > -14 and Lb - La > 15: flags.append(f'B starts loud ({La:.0f} -> {Lb:.0f} dB)')
        if not fo:
            for h0, h1 in holds(tha, a1 - 8, a1 + 0.1):
                if h1 > a1 - 0.3 and a1 - h0 > 2.5: notes.append(f'A ends on a {a1 - h0:.1f}s frozen frame')
        if a.suggest:
            subs_a, subs_b = subs_of(sa), subs_of(sb)
            if any(f.startswith('A') for f in flags):
                r, _ = rank_cuts(ed.E[sa], a1, 1.5, subs_a, 'out', off_ms=oa, inward=True)
                notes.append(f'suggest A end {r[0][1]:.3f}: ' + '; '.join(r[0][2]))
            if any(f.startswith('B') for f in flags):
                r, _ = rank_cuts(ed.E[sb], b0, 1.5, subs_b, 'in', off_ms=ob, inward=True)
                notes.append(f'suggest B start {r[0][1]:.3f}: ' + '; '.join(r[0][2]))
        mm, ss = divmod(T, 60)
        print(f'join {i:02d}|{i + 1:02d} at {int(mm)}:{ss:05.2f}  {la} -> {lb}')
        for f in flags: print('     ! ' + f)
        for f in notes: print('     . ' + f)
        if not flags: print('     ok')
        issues += len(flags)
        if a.png:
            x = np.concatenate([xa, xb])
            fa = frames(ed.E[sa], a1 - 4 * FD * 6, 24, (160, 120))[::6]; fb = frames(ed.E[sb], b0, 24, (160, 120))[::6]
            bars = [(w0 - ua, min(w1 - ua, 0), 1, (120, 220, 140), '') for w0, w1, *_ in wa if w0 - ua > -3 and w0 < ua] + \
                   [(max(w0 - ub, 0), w1 - ub, 1, (120, 220, 140), '') for w0, w1, *_ in wb if w1 > ub and w0 - ub < 3]
            p = spectro_png(x, 16000, f'{outdir}/join{i:02d}.png', [(0.0, (255, 80, 80), 'JOIN')], bars,
                            np.concatenate([fa, fb]), f'join {i:02d}: {la} -> {lb}  (as heard, offsets applied)', -3.0)
            print('     card:', p)
    print(f'{issues} issue(s) flagged')


def cmd_dups(a):
    ed = load_edit(a.segments); rows, meta, T = [], [], 0.0
    for i, (s, a0, a1, l, *_) in enumerate(ed.SEGS):
        th = thumbs(ed.E[s])
        for k in range(int(a0 / FD), int(a1 / FD), 6): rows.append(th[k]); meta.append((i, s, k * FD, T + k * FD - a0))
        T += a1 - a0
    X = np.array(rows); X -= X.mean(1, keepdims=True); nrm = (X ** 2).sum(1); sd = X.std(1)
    runs = []
    for j in range(len(X)):
        lim = j - int(20 / FD / 6)
        if sd[j] < 8 or lim <= 0: continue
        d = nrm[j] + nrm[:lim] - 2 * X[:lim] @ X[j]; m = int(np.argmin(d))
        if np.sqrt(max(d[m], 0) / 192) < 5:
            if runs and j - runs[-1][1] <= 3: runs[-1][1] = j; runs[-1][3] += 1
            else: runs.append([j, j, m, 1])
    for j0, j1, m, c in runs:
        if c >= a.min_hits:
            A, B = meta[j0], meta[m]
            print(f'final {A[3]:8.1f}s ({A[1]} @{A[2]:7.1f}) ~{(j1 - j0 + 1) * 6 * FD:4.1f}s repeats final {B[3]:8.1f}s ({B[1]} @{B[2]:7.1f})')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('scan'); s.add_argument('ep'); s.add_argument('--prev'); s.add_argument('--subs', nargs='+', help='this episode\'s .ass files'); s.set_defaults(f=cmd_scan)
    s = sp.add_parser('sync'); s.add_argument('ep'); s.add_argument('--step', type=float, default=20); s.set_defaults(f=cmd_sync)
    s = sp.add_parser('cutpoint'); s.add_argument('ep'); s.add_argument('t', type=float); s.add_argument('--win', type=float, default=2.0)
    s.add_argument('--side', choices=['out', 'in'], default='out'); s.add_argument('--subs', nargs='+'); s.add_argument('--offset', type=float, default=0, help='segment audio offset, ms')
    s.set_defaults(f=cmd_cutpoint)
    s = sp.add_parser('listen'); s.add_argument('ep'); s.add_argument('t0', type=float); s.add_argument('t1', type=float)
    s.add_argument('--offset', type=float, default=0); s.add_argument('--lang', default='jpn'); s.add_argument('--subs', nargs='+'); s.add_argument('--png'); s.set_defaults(f=cmd_listen)
    s = sp.add_parser('joins'); s.add_argument('segments'); s.add_argument('--png', action='store_true'); s.add_argument('--suggest', action='store_true', help='propose a cleaner frame for each flagged side'); s.add_argument('--out'); s.set_defaults(f=cmd_joins)
    s = sp.add_parser('dups'); s.add_argument('segments'); s.add_argument('--min-hits', type=int, default=8); s.set_defaults(f=cmd_dups)
    a = p.parse_args(); a.f(a)


if __name__ == '__main__':
    main()
