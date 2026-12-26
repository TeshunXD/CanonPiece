"""deflash.py FILE: no piece may start or end on a few stray frames of another shot. Moves the edges in build_wn1.py or a trims list onto the real change (at most 9 frames, only ever removing more)."""
import re, sys, numpy as np
W = __import__('os').environ.get('WORK', '/home/user/work/wn'); R = {}
def hard(e, k):
    r = R.setdefault(e, np.memmap(f'{W}/src{e}.raw', np.uint8, 'r')); x = np.asarray(r[(k - 1) * 768:(k + 1) * 768], float).reshape(2, 768); return np.abs(x[1] - x[0]).mean() > 25 and (min(x[0].std(), x[1].std()) < 3 or np.corrcoef(x[0], x[1])[0, 1] < .5)
def end(e, f): return next((k for k in range(f - 9, f) if hard(e, k)), f)
def start(e, f): return next((k for k in range(f + 9, f, -1) if hard(e, k)), f)
if __name__ == '__main__':
    L = open(sys.argv[1]).read().split('\n'); n = 0
    for i, l in enumerate(L):
        m = re.match(r' \((\d+), (\d+), (\d+), ', l)
        if m:
            e, a, b = map(int, m.groups()); j = l.rindex(", '"); o = []
            for c in l[j + 3:l.rindex("'")].split(): x, y = map(int, c.rstrip('d').split('-')); X, Y = end(e, x), start(e, y); n += (X != x) + (Y != y); o.append(f'{X}-{Y}' + 'd' * (c[-1] == 'd'))
            A, Z = start(e, a), end(e, b); n += (A != a) + (Z != b); L[i] = f' ({e}, {A}, {Z}, ' + l[m.end():j] + ", '" + ' '.join(o) + "'),"
        elif re.match(r'\d+ \d+ \d+', l): t = l.split(); e, x, y = map(int, t[:3]); X, Y = end(e, x), start(e, y); n += (X != x) + (Y != y); L[i] = ' '.join([str(e), str(X), str(Y), *t[3:]])
    open(sys.argv[1], 'w').write('\n'.join(L)); print(n, 'edges moved')
