"""fix.py: corrections to the planned lists after looking at the joins (a line cut off, a manga beat missing). Works on plan/segs.json made by merge.py."""
FILL = [(517, 27793, 27793), (517, 14280, 14531), (518, 14596, 14977), (521, 13807, 14047), (521, 21316, 21520), (522, 10887, 11275)]
END = {(521, 15989): 15981, (517, 11675): 11671, (517, 27506): 27793, (518, 19349): 19337, (519, 31745): 31805, (521, 17194): 17142}
START = {(517, 23118): 23126}   # 8 frames of the overhead bar shot flashed before the hand on the table
def fix(O):
    R = []
    for o in O:
        o = o[:]; o[1] = START.get((o[0], o[1]), o[1]); o[2] = END.get((o[0], o[2]), o[2])
        if R and (o[0], R[-1][2], o[1]) in FILL: R[-1][2] = o[2]; R[-1][3] += '; ' + o[3]
        else: R.append(o)
    return R
