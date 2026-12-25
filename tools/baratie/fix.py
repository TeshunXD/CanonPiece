"""corrections to the planned lists"""
CARD = (32921, 32992)
OPEN = set()   # (list, end) of short gaps that stay cut
DROP = {'24': [(18873, 19256)]}   # mid-duel Kuina: only the promise, her tears come back in the full story
END = {('30', 31670): 32266, ('24b', 32922): 32802}   # Luffy's question about the chores: ep 24 has Zeff's answer on the end card, ep 25 tells both
ADD = {'25': [[4094, 4495, 'The deal: no more chores']]}
FROM = {'28': 5723}   # before that it replays the end of ep 27
def keep(n, K):
    K = sorted([[a, END.get((n, b), b), l] for a, b, l in K if (a, b) not in DROP.get(n, [])] + ADD.get(n, [])); f = FROM.get(n, 0); return [[max(a, f), b, l] for a, b, l in K if b > f]
START = {(22, 17055): 17060, (23, 26757): 26765, (29, 17424): 17436}   # flashes of the shot before
def seg(s): return (s[0], START.get(s[:2], s[1]), *s[2:])
CLOSE = {('22', 10440), ('22', 32116), ('23', 10318), ('23', 27994), ('25', 30551), ('27', 9435), ('30', 28453)}   # shouting runs across these: footage put back
