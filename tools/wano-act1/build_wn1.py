"""Wano Act 1, Part 1 = manga ch. 909 to 918, from anime eps 890-894, 897-906, 908. Sub only (../arc-kit/dual.py).
Each block is one run of footage and the pieces trimmed out of it (decoded frames). A trim marked 'd' dips the picture and sound for a moment (an eyecatch or a change of place was there)."""
W = '/home/user/work/wn'; NAME = 'CanonPiece_Wano_Act_1_Part_1'; TITLE = 'CanonPiece Wano Act 1 Part 1'; CROP = 'null'; LATE = 1; OFF = {}; LANGS = 'je'
EPS = [890, 891, 892, 893, 894, 897, 898, 899, 900, 901, 902, 903, 904, 905, 906, 908]; SRCS = {e: f'{W}/src/{e}.mkv' for e in EPS}; SUBS = {e: f'{W}/subs/{e}.ass' for e in EPS}
RMS = {890: -21.0, 891: -21.61, 892: -22.22, 893: -21.15, 894: -22.86, 897: -20.86, 898: -19.57, 899: -21.69, 900: -24.35, 901: -21.36, 902: -20.99, 903: -20.73, 904: -22.02, 905: -21.15, 906: -20.1, 908: -22.35}
RMSE = {890: -24.94, 891: -22.67, 892: -28.83, 893: -26.68, 894: -29.65, 897: -29.02, 898: -26.93, 899: -27.18, 900: -28.6, 901: -28.08, 902: -28.48, 903: -26.8, 904: -27.6, 905: -25.71, 906: -26.0, 908: -29.14}   # English track
CARD = (908, 33317, 33389); HOLD = 48; I, O = .3, .15; D = .35
BLOCKS = [   # ep, start, end, label, fade in, fade out, cuts
 (890, 5380, 32630, '909 Marco and Nekomamushi, Weevil', D, D, '5530-5968 6563-6773 7800-7905 8143-8256 8975-9022 9737-10030 10725-24278d 25164-25248 27481-27879 28016-28355 30462-31054'),
 (892, 6918, 29419, '909 Flower Capital, Zoro', D, D, '7098-8173 11573-11703 12121-12244 14495-18144 19245-20487 21181-22992 26094-28268'),
 (891, 3823, 32785, '910 the Sunny, carp, waterfall, octopus', D, D, '5674-5758 6958-7107 8091-8226 8526-8616 10067-14379 15537-15931 16470-16634 18871-19347d 19572-19829 20138-20246 20869-20973 21219-21283 22338-22489 23562-24018 24609-24678 25145-25310 25950-26174 26306-26370 26571-26694 28454-28616 28954-29026 29321-29476 30588-30697 30983-32379'),
 (892, 29419, 30823, '910 Luffy on the beach', D, 0, '29459-29937 30005-30079 30215-30656'),
 (893, 4357, 33250, '911 Komachiyo, Tama, headliner', 0, 0, '6277-6645 7039-7333 7998-8061 8331-8663 13419-15927 17965-18758d 21023-21130 22286-22429 23741-23914 25488-30175'),
 (894, 5038, 32962, '911-912 Tama, Ace, Hitetsu', 0, 0, '5533-5582 8957-9091 10276-10589 10660-11542 14630-15309 17775-18144 18684-18787 19922-20027 21736-22174d 23468-23811 24513-24676 31055-31263 31382-31515 32472-32554'),
 (897, 4671, 4809, '912 Hawkins', 0, 0, ''),   # taken from the recap: at the end of 894 the second line runs into the card
 (897, 6104, 33290, '912 Luffy and Zoro meet Hawkins', 0, 0, '7387-7438 13256-13431 14187-14307 14647-14700 17638-17908 18071-18189 18737-20940d 25576-25643 25813-26158'),
 (898, 5195, 31338, '913 Hawkins', 0, 0, '5357-5500 6398-6462 6851-6946 8754-8849 9401-15987 16693-17006 18660-18794 19314-19595 20494-20830 21018-21277 21484-21743 21942-22367 22498-24297 25443-25695 25972-26349 27817-28634 29924-30754'),
 (899, 5642, 32320, '913 strawman, Kiku', 0, D, '6331-6798 8185-13291 14056-14830 16722-17500 17727-18009 18747-19079 19185-19483 19563-19683 19822-20107 20999-21094 22652-22860 24539-24622 24695-24910 25159-25887 30012-30306 30676-30815 31650-31826'),
 (900, 7600, 33318, '914 Okobore teahouse', D, 0, '8856-9086 14637-14900 15525-15650 15900-16333 17109-17491 19049-19200 19295-19392 24086-24820 26500-26634 28299-28687 29161-30708'),
 (901, 5856, 14135, '914 Bakura town, sumo', 0, 0, '6070-6681 6803-6863 9091-10690 11935-12126 12393-12487 12880-12964'),
 (901, 18993, 19819, '914 "We\'ll charge!"', 0, D, ''),
 (901, 31051, 32429, '914 Law', D, D, ''),
 (901, 14200, 18924, '915 Bakura, Urashima', D, D, '14405-14787 14995-15046 18302-18641'),
 (901, 20750, 31036, '915 Holdem, Kiku', D, 0, '21899-22008 22311-22418 23406-23512 24249-24344 24445-24516 25934-25994 26533-26832 27678-27771 28990-29078 29901-30172'),
 (902, 6720, 32979, '915-916 Urashima match', 0, 0, '7855-7980 8475-8574 8677-8800 9079-9249 9430-9506 9931-10023 10605-10757 10935-11181 11910-12000 12274-12502 13141-14664 15132-15890 17489-17620 19151-19543d 20482-20569 22401-23134 23892-24162 24697-25152 25987-26226 26366-26455 26917-27291 28248-28333 28545-28665 30145-30262 30371-30649'),
 (903, 8918, 33231, '916 Luffy against Urashima', 0, 0, '9342-10025 10343-10516 11330-11438 12041-12214 12661-12762 12902-13058 13645-13822 13870-13933 14055-14271 14640-14778 14792-16804 17870-17953 18117-18465d 18920-19026 19332-19442 19868-20062 20940-21071 22000-22100 22453-22521 23756-23815 24420-24502 24589-24627 24754-24826 25275-25464 26195-26585 27856-27999 28096-28182 28470-28550 29031-29122 30946-31067 32245-32388 32672-33120'),
 (904, 7446, 12422, '916 the big slap', 0, 0, '7733-7909 9614-9880 9988-10069 10350-10800 11114-11274 11336-11449 11697-11808 11953-12071 12244-12370'),
 (904, 16684, 22711, '916-917 Holdem and Tama', 0, 0, '16773-17254 17770-17925 18316-18703 18809-18927 18996-19394 20710-20894 21173-21357 21760-22108d'),
 (904, 25600, 32704, '917 Holdem on the roof', 0, D, '25695-26082 26200-26331 26718-26847 27340-28374 28597-28750 29128-29194 30171-30272 30504-30671 30762-31013 31151-31250'),
 (904, 12687, 16528, '917 Okobore, Paradise Farm', D, 0, '12911-13029 13588-13733 14316-14748 15030-15210 15670-15750 15827-15910'),
 (904, 22817, 25541, '917 Speed and the treasure ship', 0, D, '22994-23103 23389-23432 24668-24750'),
 (905, 6138, 33061, '917 taking Tama back, Red Hawk', D, 0, '7035-7124 7455-7526 8124-8522 8852-8950 9964-10056 11400-11757 11950-12065 13094-13265 14170-14274 14820-15031 15196-15272 15690-15769 16060-16152 16420-16726 17464-17718 18066-18150 19020-19224 19771-20616d 23161-23254 23837-23899 24023-24511 25843-29577 30951-31023 31060-31142'),
 (906, 7619, 33083, '918 Speed tamed, Law and Hawkins', 0, 0, '7943-8043 9274-9395 9490-9637 10063-10229 11201-13900 17961-18211 18798-18939 19180-19319 19714-19914 20248-20340 20566-20804 21150-21272 21352-22115 22689-22742 24977-25097 25280-25437 25930-26027 26165-26282 27300-28399 28454-28545 29470-29489 32720-32832'),
 (908, 6529, 33317, '918 treasure ship at Okobore, the graves', 0, 0, '9990-10069 11042-11173 11289-11391 11822-11938 12521-12929 13214-13329 15574-15792 16343-16472 18480-18592 19738-20383d 20442-20851 20970-21113 21532-21980 22937-23254 23607-23859 24573-24712 25381-32197d'),
]
import os
TRIMS = [tuple(map(int, l.split()[:3])) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trims.txt')) if l[0].isdigit()]
RF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'restore.txt'); RESTORE = {tuple(map(int, l.split())) for l in open(RF)} if os.path.exists(RF) else set()   # trims put back (thin.py)
SHORT = 34   # a kept piece shorter than this between two cuts is dropped too
def merged(ep, a, b, C):
    """scene cuts and small trims of one block as one clean list"""
    C = sorted(C + [(x, y, False) for e, x, y in TRIMS if e == ep and a < x and y < b]); O = []
    for x, y, d in C:
        if O and x - O[-1][1] < SHORT: O[-1] = (O[-1][0], max(y, O[-1][1]), d or O[-1][2])
        else: O.append((x, y, d))
    return [o for o in O if (ep, *o[:2]) not in RESTORE]
# patches.txt: the owner's notes, applied last. One change per line, '#' starts a remark:
#   EP cut A-B -> C-D [d]    the footage removed at A-B becomes C-D (d = dip the picture and sound there); 'none' instead of C-D puts it all back
#   EP cut + C-D [d]         a new cut
#   EP in A -> C  /  EP out B -> D    a block's first frame / its end (one past the last frame); add 'dip' for a dip on that side, 'nodip' for none
import re
PF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'patches.txt'); PC, PI, PO, USED = {}, {}, {}, set()
for l in (open(PF) if os.path.exists(PF) else ()):
    l = l.split('#')[0].strip()
    if not l: continue
    m = re.fullmatch(r'(\d+) cut (\+|(\d+)-(\d+) ->) ?(none|(\d+)-(\d+)( d)?)', l)
    if m: PC.setdefault(int(m[1]), []).append(((int(m[3]), int(m[4])) if m[3] else None, None if m[5] == 'none' else (int(m[6]), int(m[7]), bool(m[8])), l)); continue
    m = re.fullmatch(r'(\d+) (in|out) (\d+) -> (\d+)( dip| nodip)?', l); assert m, 'cannot read: ' + l
    (PI if m[2] == 'in' else PO)[int(m[1]), int(m[3])] = (int(m[4]), {None: None, ' dip': .35, ' nodip': 0}[m[5]], l)
def patched(ep, a, b, C):
    for old, new, l in PC.get(ep, ()):
        if old:
            if not a < old[0] < b: continue
            k = [c for c in C if c[:2] == old]; assert k, f'no cut {old} in {ep}: ' + l; C.remove(k[0]); USED.add(l)
        elif not a < new[0] < b: continue
        if new: C.append(new); USED.add(l)
    C.sort(); assert all(x[1] <= y[0] for x, y in zip(C, C[1:])), f'cuts overlap in {ep}'; return C
SEGS = [(892, 0, 3131, 'Opening', 0, 0, 0, 0)]
for ep, a, b, lab, fi, fo, cuts in BLOCKS:
    P = [a]; C = []
    for c in cuts.split(): x, y = c.rstrip('d').split('-'); C.append((int(x), int(y), c[-1] == 'd'))
    C = merged(ep, a, b, C)
    if (ep, a) in PI: v = PI[ep, a]; USED.add(v[2]); a = v[0]; fi = fi if v[1] is None else v[1]
    if (ep, b) in PO: v = PO[ep, b]; USED.add(v[2]); b = v[0]; fo = fo if v[1] is None else v[1]
    C = patched(ep, a, b, [c for c in C if c[0] < b and c[1] > a]); prev = a; f = fi
    for n, (x, y, d) in enumerate(C + [(b, None, None)]):
        end = y is None; assert x > prev, (ep, x, prev)
        SEGS.append((ep, prev, x, lab, 0 if f else I, 0 if (fo if end else d) else O, f, fo if end else D * d)); prev, f = y, D * bool(d)
left = {l for p in PC.values() for *_, l in p} | {v[2] for p in (PI, PO) for v in p.values()} - USED; assert not left - USED, left - USED
SEGS.append((*CARD, 'To Be Continued', 0, 0, 0, 0))
GAIN = {'j': {**{e: round(-24.4 - v, 1) for e, v in RMS.items()}, 'op': -3.0}, 'e': {**{e: round(-24.4 - v, 1) for e, v in RMSE.items()}, 'op': 1.6}}
FR = sum(s[2] - s[1] for s in SEGS) + HOLD
def starts():
    p = 0
    for s in SEGS: yield p; p += s[2] - s[1]
