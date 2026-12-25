"""fix.py: corrections to the planned lists after looking at the joins. Works on plan/segs.json made by merge.py."""
FILL = []
END = {(886, 12488): 12487, (878, 32340): 32334, (888, 29439): 29437}
START = {(880, 7410): 7420, (888, 8601): 8608}   # flashes of the wrong shot
def fix(O):
    R = []
    for o in O:
        o = o[:]; o[1] = START.get((o[0], o[1]), o[1]); o[2] = END.get((o[0], o[2]), o[2])
        if R and (o[0], R[-1][2], o[1]) in FILL: R[-1][2] = o[2]; R[-1][3] += '; ' + o[3]
        else: R.append(o)
    return R
