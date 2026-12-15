# Independent audit of the rendered league report.
#
# Recomputes the report's numbers straight from the raw pulls (raw/*.json and the
# raw season files in ../tjt_work) and compares them with the text of the final
# PDFs (pdftotext). It deliberately does not import or read build_facts.py,
# build_text.py, facts.json, data_*.js or text_*.js: club names, formats and
# rankings are re-derived here so that a pipeline bug cannot hide itself.
#
# Three kinds of check, per page and language:
#   row   – a table row (label + values) must appear as one line of the PDF
#   claim – a club/value pair computed here (e.g. the leader of a metric) must be
#           written together in the page's insight text
#   text  – every number in the insight text must be explainable: either it is
#           attached to a club and equals one of that club's values on the page,
#           or it is a league-level value computed here for that page
#
# Usage:  python3 audit.py EN.pdf ZH.pdf      (exit code 1 if anything fails)
import re as _re
PREP_DAY = _re.search(r'Prepared (\d+) December 2026', open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'text_en.js'), encoding='utf8').read()).group(1)
import json, re, sys, subprocess, collections, os
from decimal import Decimal, ROUND_HALF_UP

B = os.path.dirname(os.path.abspath(__file__))
TJ = os.path.join(os.path.dirname(B), 'tjt_work')
R = lambda f: json.load(open(f'{B}/raw/{f}.json'))
L1, L2, L3, L4, L5, L6 = R('L1_team'), R('L2_team'), R('L3_flow'), R('L4_players'), R('L5_ptot'), R('L6_matches')
L7, L8, L9, L10 = R('L7_profiles'), R('L8_team_extra'), R('L9_psxg'), R('L10_pens')
SNAP = json.load(open(f'{TJ}/lg_snap_1213.json'))
REDS = json.load(open(f'{TJ}/lg_reds.json'))

# ------------------------------------------------------------------ full precision (raw/L11_precision.json)
# L1/L2/L4/L5 and the style snapshot hold values rounded to 2-4 dp. L11 is the same Impect read without rounding.
# Every stored number must lie within half a stored unit of its L11 value; the audit then recomputes from L11 so that a
# displayed number is one half-up rounding of Impect's value (not of an already rounded copy).
L11 = R('L11_precision')
PREC_FAIL = []
def _same(tag, stored, full, unit):
    if isinstance(stored, (str, dict, list)) or stored is None:
        if isinstance(stored, dict):
            if sorted(stored) != sorted(full): PREC_FAIL.append((tag, stored, full))
            for k in stored: _same(f'{tag}.{k}', stored[k], full[k], unit)
        elif stored != full: PREC_FAIL.append((tag, stored, full))
    elif not abs(Decimal(repr(float(stored))) - Decimal(repr(float(full)))) <= Decimal(repr(unit)) / 2:
        PREC_FAIL.append((tag, stored, full))
def _swap(tag, rows, full, unit, skip=()):
    by_id = {r[0]: r for r in full}
    if len(rows) != len(full): PREC_FAIL.append((tag, 'row count', len(rows), len(full)))
    for r in rows:
        for j, (a, b) in enumerate(zip(r, by_id[r[0]])):
            if j not in skip: _same(f'{tag}[{r[0]}][{j}]', a, b, unit)
    return [by_id[r[0]] for r in rows]
assert L1['T_cols'] == L11['T_cols'] and L1['phase_cols'] == L11['phase_cols']
assert L2['su_cols'] == L11['su_cols'] and L2['sc_cols'] == L11['sc_cols']
L1['T'] = _swap('L1.T', L1['T'], L11['T'], 0.001)
L1['phase'] = _swap('L1.phase', L1['phase'], L11['phase'], 0.0001)
L2['su'] = _swap('L2.su', L2['su'], L11['su'], 0.0001)
L2['sc'] = _swap('L2.sc', L2['sc'], L11['sc'], 0.0001)
L2['corner_types'] = _swap('L2.corner_types', L2['corner_types'], L11['corner_types'], 0.01)
SNAP['style'] = _swap('style', SNAP['style'], L11['style'], 0.0001)
for g in ('overall', 'CB', 'FB', 'CM', 'OM', 'ST', 'GK'):
    assert L4[g + '_cols'] == L11[g + '_cols']
    pos = L4[g + '_cols'].index('pos')
    for k, r in enumerate(L4[g]):
        for j, (a, b) in enumerate(zip(r, L11[g][k])):
            if j != pos: _same(f'L4.{g}[{k}][{j}]', a, b, 0.0001)
    L4[g] = L11[g]
assert L5['cols'] == L11['p5']['cols']
_p5 = {(r[0], r[1]): r for r in L11['p5']['rows']}
_whole = {L5['cols'].index(c) for c in ('GOALS', 'ASSISTS', 'SHOT_AT_GOAL_NUMBER', 'GOALS_BY_ACTION_PENALTY_KICK')}
_new5 = []
for r in L5['rows']:
    full = _p5[(r[0], r[1])]
    for j in range(2, len(r)):
        _same(f'L5[{r[1]}][{j}]', r[j], full[j], 0.01 if j == len(r) - 1 else 0.001)
    row = list(full)
    for j in _whole:   # season counts recovered as per-90 x share: must be whole up to float noise
        if abs(row[j] - round(row[j])) >= 0.01: PREC_FAIL.append((f'L5[{r[1]}][{j}] not whole', row[j]))
        row[j] = round(row[j])
    _new5.append(row)
if len(_p5) != len(L5['rows']): PREC_FAIL.append(('L5 row count', len(_p5), len(L5['rows'])))
L5['rows'] = _new5

# ------------------------------------------------------------------ names (presentation only)
EN_FULL = {int(r[0]): r[1] for r in L2['su']}
EN_S = {1881: "Port", 1882: "Guoan", 1884: "Taishan", 1885: "Henan", 1889: "Tianjin", 1890: "Shenhua", 2938: "Zhejiang",
        3513: "Chengdu", 3514: "Wuhan", 5056: "Hainiu", 6278: "West Coast", 6279: "Shenzhen", 10046: "Yunnan",
        10047: "Dalian", 15234: "Liaoning", 15235: "Chongqing"}
ZH_FULL = {1881: "上海海港", 1882: "北京国安", 1884: "山东泰山", 1885: "河南队", 1889: "天津津门虎", 1890: "上海申花",
           2938: "浙江队", 3513: "成都蓉城", 3514: "武汉三镇", 5056: "青岛海牛", 6278: "青岛西海岸", 6279: "深圳新鹏城",
           10046: "云南玉昆", 10047: "大连英博", 15234: "辽宁铁人", 15235: "重庆铜梁龙"}
ZH_S = {1881: "海港", 1882: "国安", 1884: "泰山", 1885: "河南", 1889: "天津", 1890: "申花", 2938: "浙江", 3513: "成都",
        3514: "武汉", 5056: "海牛", 6278: "西海岸", 6279: "深圳", 10046: "云南", 10047: "大连", 15234: "辽宁", 15235: "重庆"}
IDS = sorted(EN_FULL)
assert len(IDS) == 16

def nm(i, lang, full=False):
    return (EN_FULL if full else EN_S)[i] if lang == 'en' else (ZH_FULL if full else ZH_S)[i]

# ------------------------------------------------------------------ formatting (half-up, as printed)
def rnd(v, d):
    return (v if isinstance(v, Decimal) else Decimal(repr(float(v)))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)

AMBIG = set()
def ambiguous(v, d):
    """value exactly on a half-unit boundary at display precision d. With the L11 full-precision values these are
    exact halves (e.g. 3.175 = 762 goals / 240 matches), rounded half-up; listed for information."""
    if isinstance(v, Decimal):
        x = v
    else:
        x = Decimal(repr(float(v)))
    tail = (abs(x) * Decimal(10) ** d) % 1
    if tail == Decimal('0.5') and x == x.quantize(Decimal(1).scaleb(-(d + 1))) and len(repr(float(v)).split('.')[-1]) <= 6:
        import traceback
        fr = [f for f in traceback.extract_stack()[:-2] if f.name.startswith(('page', 'fn', '<lambda>', 'rk_cols', 'xg_phase', 'ranked3', 'poslab'))]
        AMBIG.add((repr(float(v)), d, fr[-1].name if fr else '?', fr[-1].lineno if fr else 0))

def f(v, d=1):
    ambiguous(v, d)
    s = str(rnd(v, d))
    return '0' + s[2:] if s.startswith('-0') and set(s[1:]) <= set('0.') else s  # no "-0.0"

def sg(v, d=1):
    s = f(v, d)
    return s if s.startswith('-') or set(s) <= set('0.') else '+' + s

def pct(v, d=0):
    x = Decimal(repr(float(v))) * 100
    s = f(x, d) + '%'
    return s

def norm(t):
    t = t.replace('−', '-').replace('（', '(').replace('）', ')').strip('，。；：,;:')
    t = t.strip('()') if re.fullmatch(r'\(?[+\-]?[\d.]+%?\)?', t) else t
    return t[1:] if t.startswith('+') else t

def D(x):
    return Decimal(norm(str(x)).rstrip('%'))

def comp_rank(vals, high=True):
    """competition ranking (1,2,2,4) on displayed values."""
    out = {}
    for k, v in vals.items():
        out[k] = 1 + sum(1 for x in vals.values() if (D(x) > D(v) if high else D(x) < D(v)))
    return out

# ------------------------------------------------------------------ PDF access
class Page:
    def __init__(self, pdf, n):
        out = subprocess.run(['pdftotext', '-f', str(n), '-l', str(n), '-bbox', pdf, '-'], capture_output=True, text=True).stdout
        self.words = [(float(a), float(b), float(c), float(d), html_unescape(w)) for a, b, c, d, w in
                      re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', out)]
        self.pdf, self.n = pdf, n

    def lines(self, x0=0, x1=1e9, y0=0, y1=1e9):
        ws = sorted([w for w in self.words if x0 <= w[0] < x1 and y0 <= (w[1] + w[3]) / 2 < y1], key=lambda w: (w[1] + w[3]) / 2)
        groups, cur, cy = [], [], None
        for w in ws:
            c = (w[1] + w[3]) / 2
            if cur and c - cy > 5:
                groups.append(cur); cur = []
            if not cur:
                cy = c
            cur.append(w)
        if cur:
            groups.append(cur)
        return [sorted(g, key=lambda w: w[0]) for g in groups]

    def text(self, x0=0, x1=1e9, y0=0, y1=1e9):
        out = subprocess.run(['pdftotext', '-f', str(self.n), '-l', str(self.n), '-raw', '-x', str(int(x0)), '-y', str(int(y0)),
                              '-W', str(int(min(x1, 1440) - x0)), '-H', str(int(min(y1, 810) - y0)), self.pdf, '-'],
                             capture_output=True, text=True).stdout
        return out

def html_unescape(s):
    return s.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&apos;', "'").replace('&quot;', '"')

# ------------------------------------------------------------------ results
RES = collections.Counter()
FAILS = []
WARN = []

def ok(cond, page, lang, what):
    RES['checks'] += 1
    if not cond:
        FAILS.append(f'p{page} {lang}: {what}')

def find_seq(words, seq, tol=6):
    """seq must appear left-to-right as consecutive words on one visual line (centres within 6pt)."""
    seq = [norm(s) for s in seq]
    n = len(seq)
    for w0 in words:
        if norm(w0[4]) != seq[0]:
            continue
        c = (w0[1] + w0[3]) / 2
        ln = sorted([w for w in words if abs((w[1] + w[3]) / 2 - c) < tol and w[0] >= w0[0] - 1], key=lambda w: w[0])
        toks = [norm(w[4]) for w in ln]
        if toks[:n] == seq:
            return True
    return False

def row(pg, lang, seq, region=None, tol=6):
    seq = [t for s in seq for t in str(s).split()]
    x0, x1, y0, y1 = region or (0, 1e9, 0, 1e9)
    ws = [w for w in pg.words if x0 <= w[0] < x1 and y0 <= (w[1] + w[3]) / 2 < y1]
    ok(find_seq(ws, seq, tol), pg.n, lang, 'row not found: ' + ' '.join(seq))

def heat(pg, lang, label, ranks, vals):
    """label at the left; the rank line and the value line beside it (ranks above values)."""
    lw = label.split()
    found = False
    for w in [w for w in pg.words if w[4] == lw[0] and w[0] < 300]:
        c = (w[1] + w[3]) / 2
        near = sorted([x for x in pg.words if x[0] > w[2] + 4 and abs((x[1] + x[3]) / 2 - c) < 18], key=lambda x: (x[1] + x[3]) / 2)
        cl, cur = [], []
        for x in near:
            if cur and (x[1] + x[3]) / 2 - (cur[-1][1] + cur[-1][3]) / 2 > 4:
                cl.append(cur); cur = []
            cur.append(x)
        cl += [cur] if cur else []
        ra = [k for k, g in enumerate(cl) if find_seq(g, ranks, 99)]
        va = [k for k, g in enumerate(cl) if find_seq(g, vals, 99)]
        if any(r < v for r in ra for v in va):
            found = True
    ok(found, pg.n, lang, f'heat row not found: {label} {ranks} {vals}')

def join_lines(t, lang):
    """join wrapped lines; never glue two numbers together."""
    t = re.sub(r'(?<=[\d.%])\s*\n\s*(?=[\d+\-−])', ' ', t)
    return re.sub(r'\s*\n\s*', '', t) if lang == 'zh' else re.sub(r'\s+', ' ', t)

NUM = re.compile(r'(?<![A-Za-z0-9.])[+\-−]?\d+(?:\.\d+)?%?')

class Ins:
    """Number provenance and club/value claims in a page's insight text."""
    def __init__(self, pg, lang, region, names_full=False):
        self.pg, self.lang = pg, lang
        t = pg.text(*region)
        t = join_lines(t, lang)
        self.raw = t
        t = re.sub(r'(?<![\d-])\d-\d(?:-\d){1,3}(?![\d-])(?: ?\((?:flat|diamond)\)|（(?:平行|菱形)）)?', ' FORM ', t)
        self.t = t
        names = {}
        for i in IDS:
            for full in (False, True):
                names[nm(i, lang, full)] = i
        names.update(EXTRA_NAMES.get(lang, {}))
        self.names = names
        alt = '|'.join(re.escape(k) for k in sorted(names, key=len, reverse=True))
        self.name_re = re.compile(alt)
        self.pairs = []   # (set(club ids), token)
        last, subj = 0, set()
        for m in NUM.finditer(t):
            seg = t[last:m.start()]
            if re.search(r'[.;。；!?！？]\s|[。；]', seg):
                subj = set()
                seg = re.split(r'[.;。；]\s|[。；]', seg)[-1]
            ids = {names[x] for x in self.name_re.findall(seg)}
            if ids:
                subj = ids
            after = re.match(r'[^\d(（]{0,12}[(（]([^)）\d]*)[)）]', t[m.end():])
            extra = {names[x] for x in self.name_re.findall(after.group(1))} if after else set()
            self.pairs.append((subj | extra, norm(m.group())))
            last = m.end()

    def check(self, facts, league, claims=(), page_refs=()):
        allowed_league = {norm(x) for x in league} | {str(x) for x in page_refs}
        for ids, tok in self.pairs:
            good = tok in allowed_league or any(tok in facts.get(i, ()) for i in ids)
            ok(good, self.pg.n, self.lang, f'unexplained number {tok!r}' + (f' with {[nm(i, "en") for i in ids]}' if ids else '') +
               f' in: …{self.context(tok)}…')
        got = {(i, tok) for ids, tok in self.pairs for i in ids}
        for i, v in claims:
            ok((i, norm(v)) in got, self.pg.n, self.lang, f'claim missing: {nm(i, "en")} {v}')
        if re.search(r'(?<![\w\d])-\d', self.raw):
            WARN.append(f'p{self.pg.n} {self.lang}: ASCII hyphen used as minus in insight text: …{self.raw[max(0, re.search(r"(?<![\w\d])-[0-9]", self.raw).start() - 30):][:60]}…')

    def context(self, tok):
        i = self.t.find(tok)
        return self.t[max(0, i - 50):i + 20] if i >= 0 else self.t[:60]

EXTRA_NAMES = {}
SIDE = (950, 1440, 150, 770)          # right-hand insight column
BOTTOM = lambda y: (0, 1440, y, 770)   # insight strip under a full-width table

def facts_from(cols):
    """cols: list of {club: display string} -> {club: set(normalised strings)}."""
    out = collections.defaultdict(set)
    for c in cols:
        for i, s in c.items():
            out[i].add(norm(s))
    return out

def top(d, high=True, k=1):
    """clubs holding the k-th best displayed value (ties together)."""
    vals = sorted({D(v) for v in d.values()}, reverse=high)
    v = vals[k - 1]
    ids = [i for i in d if D(d[i]) == v]
    return ids, d[ids[0]]

def claim_top(d, high=True, k=1):
    ids, v = top(d, high, k)
    return [(i, v) for i in ids]

# ================================================================== independent recomputation
M = L6['matches']
T1 = {int(r[0]): dict(zip(L1['T_cols'], r)) for r in L1['T']}
SU = {int(r[0]): dict(zip(L2['su_cols'], r)) for r in L2['su']}
SC = {int(r[0]): dict(zip(L2['sc_cols'], r)) for r in L2['sc']}
SP = {int(r[0]): dict(zip(L2['sp_cols'], r)) for r in L2['sp']}
TB = {i: collections.Counter() for i in IDS}
for m in M:
    h, a, hg, ag, md = m[3], m[4], int(m[5]), int(m[6]), m[2]
    for t, gf, ga, home in ((h, hg, ag, 1), (a, ag, hg, 0)):
        p = 3 if gf > ga else 1 if gf == ga else 0
        r = TB[t]
        r['P'] += 1; r['GF'] += gf; r['GA'] += ga; r['pts'] += p
        r['WDL'[[3, 1, 0].index(p)]] += 1
        r['ph' if home else 'pa'] += p
        r['h1' if md < 15 else 'h2'] += p
SIM = {r[0]: r for r in L6['sim']}
DED = {i: TB[i]['pts'] - SIM[i][2] for i in IDS}
FINAL = {i: SIM[i][2] for i in IDS}

def h2h_pts(i, group):
    return sum(3 if (m[3] == i and m[5] > m[6]) or (m[4] == i and m[6] > m[5]) else 1 if m[5] == m[6] else 0
               for m in M if i in (m[3], m[4]) and {m[3], m[4]} <= set(group))

def order_table():
    by = collections.defaultdict(list)
    for i in IDS:
        by[FINAL[i]].append(i)
    out = []
    for p in sorted(by, reverse=True):
        g = by[p]
        out += sorted(g, key=lambda i: (-h2h_pts(i, g), -(TB[i]['GF'] - TB[i]['GA']), -TB[i]['GF']))
    return out
ORDER = order_table()
P = {i: TB[i]['P'] for i in IDS}

# ================================================================== pages
def page3(pg, lang):
    for k, i in enumerate(ORDER):
        r = TB[i]
        row(pg, lang, [f'{k + 1}.'] + nm(i, lang, True).split() +
            [str(r['P']), str(r['W']), str(r['D']), str(r['L']), str(r['GF']), str(r['GA']), sg(r['GF'] - r['GA'], 0),
             str(r['pts']), '–' if DED[i] == 0 else str(-DED[i]), str(FINAL[i])])
    facts = facts_from([{i: str(TB[i]['pts']) for i in IDS}, {i: str(FINAL[i]) for i in IDS}, {i: str(DED[i]) for i in IDS}])
    h2h = sorted([m for m in M if {m[3], m[4]} == {ORDER[0], ORDER[1]}], key=lambda m: m[1])
    lg = {str(sum(1 for i in IDS if DED[i])), str(sum(DED.values())), str(max(DED.values()))}
    for m in h2h:
        lg |= {str(int(m[5])), str(int(m[6])), str(int(m[1][8:])), str(int(m[1][5:7]))}
    ded_max = [i for i in IDS if DED[i] == max(DED.values())]
    pitch = {i: str(TB[i]['pts']) for i in IDS}
    claims = [(ORDER[0], str(FINAL[ORDER[0]])), (ORDER[1], str(FINAL[ORDER[1]]))] + [(i, str(DED[i])) for i in ded_max] + \
             claim_top(pitch) + claim_top(pitch, k=2)
    Ins(pg, lang, SIDE).check(facts, lg, claims)
    ok(FINAL[ORDER[0]] == FINAL[ORDER[1]] and h2h_pts(ORDER[0], ORDER[:2]) == 6, pg.n, lang, 'top-two tie broken by head-to-head')

def page4(pg, lang):
    xg = {i: f(T1[i]['SHOT_XG'] / P[i], 2) for i in IDS}
    xga = {i: f(T1[i]['A_SHOT_XG'] / P[i], 2) for i in IDS}
    xp = {i: f(T1[i]['xPts'], 1) for i in IDS}
    pts = {i: str(TB[i]['pts']) for i in IDS}
    dif = {i: sg(Decimal(pts[i]) - Decimal(xp[i]), 1) for i in IDS}
    for i in IDS:
        row(pg, lang, [nm(i, lang), pts[i], xp[i]])
    toks = collections.Counter(norm(w[4]) for w in pg.words)
    for i in IDS:
        ok(toks[norm(dif[i])] >= 1, pg.n, lang, f'difference label {dif[i]} for {EN_S[i]} missing')
    facts = facts_from([xg, xga, xp, pts, dif])
    claims = claim_top(xg) + claim_top(xg, k=2) + claim_top(xga, False) + claim_top(xga, False, 2) + claim_top(xga) + \
             claim_top(dif) + claim_top(dif, k=2) + claim_top(dif, False) + claim_top(dif, False, 2)
    Ins(pg, lang, SIDE).check(facts, set(), claims)

def page5(pg, lang):
    n = len(M)
    hw = sum(1 for m in M if m[5] > m[6]); dr = sum(1 for m in M if m[5] == m[6]); aw = n - hw - dr
    hg = sum(int(m[5]) for m in M); ag = sum(int(m[6]) for m in M); g = hg + ag
    xg = sum(T1[i]['SHOT_XG'] for i in IDS)
    btts = sum(1 for m in M if m[5] > 0 and m[6] > 0); o25 = sum(1 for m in M if m[5] + m[6] >= 3)
    sl = collections.Counter(f'{int(m[5])}–{int(m[6])}' for m in M)
    og = sum(T1[i]['OWNGOALS'] for i in IDS)
    pk = [r for r in L10['rows'] if r[7] == 'SUCCESS']
    pkxg = sum(r[8] for r in L10['rows'])
    lg = {str(n), str(hw), str(dr), str(aw), pct(hw / n), pct(dr / n), pct(aw / n), str(g), f(g / n, 2), str(hg), str(ag),
          f(xg, 1), f(xg / n, 2), str(btts), pct(btts / n), str(o25), pct(o25 / n), str(len(pk)), f(pkxg, 1), str(int(og)),
          str(sl['0–0']), '3', '0', '1'}
    top10 = sorted(sl.items(), key=lambda kv: (-kv[1], kv[0]))
    cut = top10[9][1]
    shown = [kv for kv in top10 if kv[1] >= cut][:10]
    for s, c in shown:
        row(pg, lang, [s, str(c)])
        lg |= {str(c)} | set(s.split('–'))
    for s in [str(hw), str(dr), str(aw), str(g), f(g / n, 2), f'{hg}', f(xg, 1), f(xg / n, 2), str(btts), str(o25), str(len(pk)), f(pkxg, 1)]:
        ok(any(norm(w[4]) == s for w in pg.words if w[0] < 950), pg.n, lang, f'tile value {s} missing')
    Ins(pg, lang, SIDE).check({}, lg)

def page6(pg, lang):
    tot = lambda i: TB[i]['ph'] + TB[i]['pa']
    order = sorted(IDS, key=lambda i: -tot(i))
    for i in IDS:
        ok(TB[i]['h1'] == T1[i]['pts_h1'] and TB[i]['ph'] == T1[i]['pts_home'], pg.n, lang, f'raw home/half points disagree for {EN_S[i]}')
        row(pg, lang, [nm(i, lang), str(TB[i]['ph']), str(TB[i]['pa']), nm(i, lang), str(TB[i]['h1']), str(TB[i]['h2'])])
    ph = {i: str(TB[i]['ph']) for i in IDS}; pa = {i: str(TB[i]['pa']) for i in IDS}
    h1 = {i: str(TB[i]['h1']) for i in IDS}; h2 = {i: str(TB[i]['h2']) for i in IDS}
    ch = {i: sg(TB[i]['h2'] - TB[i]['h1'], 0) for i in IDS}
    facts = facts_from([ph, pa, h1, h2, ch])
    s1 = sorted((TB[i]['h1'] for i in IDS), reverse=True)
    lg = {'1', '15', '16', '30', str(s1[0] - s1[1])}
    claims = claim_top(ph) + claim_top(pa) + claim_top(pa, False) + claim_top(h1) + claim_top(h2) + claim_top(ch) + claim_top(ch, False)
    Ins(pg, lang, SIDE).check(facts, lg, claims)

def page7(pg, lang):
    d0, d1 = L8['isr_dates']
    b = {int(k): f(v, 2) for k, v in L8['isr'][d0].items()}
    a = {int(k): f(v, 2) for k, v in L8['isr'][d1].items()}
    rb, ra = comp_rank(b), comp_rank(a)
    ch = {i: sg(Decimal(a[i]) - Decimal(b[i]), 2) for i in IDS}
    for i in IDS:
        row(pg, lang, [nm(i, lang), b[i], f'({rb[i]})', a[i], f'({ra[i]})', ch[i]])
    facts = facts_from([a, b, ch])
    up = sum(1 for i in IDS if Decimal(ch[i]) > 0); dn = sum(1 for i in IDS if Decimal(ch[i]) < 0)
    lg = {str(up), str(dn), '0.50', '2026', '3', '10', '11', '12', '13', '16'}  # dates: 3 Mar, 10 Nov, ISR read on 13 Dec 2026
    claims = claim_top(a) + claim_top(a, k=2) + claim_top(a, k=3) + claim_top(b) + claim_top(ch) + claim_top(ch, k=2) + claim_top(ch, False)
    Ins(pg, lang, SIDE).check(facts, lg, claims)

def page8(pg, lang):
    cols = L8['match_cols']; MM = [dict(zip(cols, r)) for r in L8['matches']]
    ok(len(MM) == 480, pg.n, lang, '480 team-matches')
    bands = ['TOP', 'HIGH', 'AVERAGE', 'BOTTOM']
    cell = {}
    for i in IDS:
        seq = [] + nm(i, lang, True).split()
        for b in bands:
            ms = [m for m in MM if m['squadId'] == i and m['opponentLevel'] == b]
            n = len(ms)
            pts = sum(3 if m['goalsTeam'] > m['goalsOpponent'] else 1 if m['goalsTeam'] == m['goalsOpponent'] else 0 for m in ms)
            xd = sum(m['xgT'] - m['xgO'] for m in ms) / n
            cell[i, b] = (n, f(pts / n, 2), sg(xd, 2))
            seq += [str(n), f(pts / n, 2), sg(xd, 2)]
        row(pg, lang, seq)
    cnt = collections.Counter(m['opponentLevel'] for m in MM)
    ns = [cell[k][0] for k in cell]
    lg = {str(cnt[b]) for b in bands} | {str(min(ns)), str(max(ns)), '5', '16'}
    facts = collections.defaultdict(set)
    for (i, b), (n, p, x) in cell.items():
        facts[i] |= {str(n), p, norm(x)}
    claims = []
    for b in ('TOP', 'BOTTOM'):
        q = {i: cell[i, b][1] for i in IDS if cell[i, b][0] >= 5}
        for c in (claim_top(q), claim_top(q, False)):
            claims += c
            for i, _ in c:
                lg.add(str(cell[i, b][0]))
    Ins(pg, lang, BOTTOM(605)).check(facts, lg, claims)

STYLES = ["Possession and control", "Heavy metal", "Underdog pressing", "Direct and aerial", "Safety first", "Counter-attacking"]
def page9(pg, lang):
    st = {int(r[0]): [f(v * 100, 0) for v in r[1:]] for r in SNAP['style']}
    for i in IDS:
        row(pg, lang, nm(i, lang, True).split() + st[i])
    cols = [{i: st[i][k] for i in IDS} for k in range(6)]
    claims = sum((claim_top(c) for c in cols), [])
    Ins(pg, lang, SIDE).check(facts_from(cols), {'50'}, claims)


def rowtxt(pg, lang, label, expected):
    """looser row check for labels containing brackets: the line starting at `label`, spaces removed, must start with `expected`."""
    exp = re.sub(r'\s+', '', expected).replace('−', '-')
    found = False
    for w0 in [w for w in pg.words if exp.startswith(w[4].replace('−', '-'))]:
        c = (w0[1] + w0[3]) / 2
        ln = sorted([w for w in pg.words if abs((w[1] + w[3]) / 2 - c) < 6 and w[0] >= w0[0] - 1], key=lambda w: w[0])
        if ''.join(w[4] for w in ln).replace('−', '-').startswith(exp):
            found = True
    ok(found, pg.n, lang, f'row not found: {expected}')

def fname(k, lang):
    return k.replace(' (flat)', '（平行）').replace(' (diamond)', '（菱形）') if lang == 'zh' else k

def page10(pg, lang):
    FL = L1['form_league']; n = L1['n_start_rows']
    ok(n == 2 * len(M) and sum(FL.values()) == n, pg.n, lang, 'league formation counts sum to 480')
    for k, c in FL.items():
        rowtxt(pg, lang, fname(k, lang).split()[0], f'{fname(k, lang)} {c} ({pct(c / n)})')
    facts = collections.defaultdict(set)
    for i in IDS:
        fm = sorted(L1['form'][str(i)].items(), key=lambda kv: -kv[1])
        ok(sum(L1['form'][str(i)].values()) <= 30, pg.n, lang, f'formation starts <= 30 {EN_S[i]}')
        rowtxt(pg, lang, nm(i, lang), nm(i, lang) + ''.join(f'{fname(k, lang)}{c}' for k, c in fm))
        five = sum(c for k, c in fm if k.startswith('5'))
        facts[i] |= {str(c) for k, c in fm} | {str(five), '30'}
    five = sum(c for k, c in FL.items() if k.startswith('5'))
    lg = {str(n), str(len(M)), '2', str(five), pct(five / n), '30'} | {str(c) for c in FL.values()}
    topc = {i: str(max(L1['form'][str(i)].values())) for i in IDS}
    s = sorted(FL.items(), key=lambda kv: -kv[1])
    lg |= {str(s[0][1]), pct(s[0][1] / n), str(s[1][1]), str(s[2][1])}
    Ins(pg, lang, SIDE).check(facts, lg, claim_top(topc))

def ranked3(pg, lang, cols, region=None):
    """side-by-side ranking lists: rank. name value"""
    for c in cols:
        rk = comp_rank(c)
        for i in IDS:
            row(pg, lang, [f'{rk[i]}.', nm(i, lang), c[i]], region)

def page11(pg, lang):
    pos = {i: pct(SC[i]['RATIO_BALL_POSSESSION']) for i in IDS}
    ft = {i: pct(SC[i]['FIELD_TILT']) for i in IDS}
    pa = {i: pct(SC[i]['RATIO_PASSING_ACCURACY'], 1) for i in IDS}
    ranked3(pg, lang, [pos, ft, pa])
    cl = []
    for c in (pos, ft, pa):
        cl += claim_top(c) + claim_top(c, k=2) + claim_top(c, False)
    Ins(pg, lang, SIDE).check(facts_from([pos, ft, pa]), set(), cl)

PH = ['touchesAtPhaseInPossessionShare', 'touchesAtPhaseAttackingTransitionShare', 'opponentTouchesAtPhaseInPossessionShare',
      'opponentTouchesAtPhaseAttackingTransitionShare', 'touchesAtPhaseSecondBallShare', 'touchesAtPhaseSetPieceShare']
def page12(pg, lang):
    ph = {int(r[0]): dict(zip(L1['phase_cols'], r[1:])) for r in L1['phase']}
    cols = [{i: pct(ph[i][k], 1) for i in IDS} for k in PH]
    for i in IDS:
        ok(abs(sum(ph[i][k] for k in PH) - 1) < 0.002, pg.n, lang, f'phase shares sum to 1 {EN_S[i]}')
        row(pg, lang, [nm(i, lang)] + [c[i] for c in cols])
    cl = claim_top(cols[0]) + claim_top(cols[0], k=2) + claim_top(cols[0], False) + claim_top(cols[1]) + claim_top(cols[1], False) + \
         claim_top(cols[2]) + claim_top(cols[2], False)
    Ins(pg, lang, SIDE).check(facts_from(cols), {'100%'}, cl)

ACT = ['LOW_PASS', 'CHIPPED_PASS', 'DIAGONAL_PASS', 'DRIBBLE', 'HIGH_CROSS', 'LOW_CROSS', 'SHORT_AERIAL_PASS', 'HEADER']
def page13(pg, lang):
    bo = {i: f(SU[i]['BYPASSED_OPPONENTS'], 1) for i in IDS}
    bd = {i: f(SU[i]['BYPASSED_DEFENDERS'], 1) for i in IDS}
    rk = comp_rank(bd)
    for i in IDS:
        row(pg, lang, [nm(i, lang), bo[i]])
        row(pg, lang, [f'{rk[i]}.', nm(i, lang), bd[i]])
    share = {i: {a: SU[i]['BYPASSED_OPPONENTS_BY_ACTION_' + a] / SU[i]['BYPASSED_OPPONENTS'] for a in ACT} for i in IDS}
    ok(all(max(share[i], key=share[i].get) == 'LOW_PASS' for i in IDS), pg.n, lang, 'low pass largest share for every club')
    lp = {i: pct(share[i]['LOW_PASS']) for i in IDS}
    dr = {i: f(SU[i]['BYPASSED_OPPONENTS_BY_ACTION_DRIBBLE'], 1) for i in IDS}
    cl = claim_top(bo) + claim_top(bo, k=2) + claim_top(bo, False) + claim_top(bd) + claim_top(bd, k=2) + claim_top(bd, False) + \
         claim_top(lp) + claim_top(lp, False) + claim_top(dr)
    Ins(pg, lang, SIDE).check(facts_from([bo, bd, lp, dr]), set(), cl)

XPH = ['IN_POSSESSION', 'ATTACKING_TRANSITION', 'SET_PIECE', 'SECOND_BALL']
def xg_phase_page(pg, lang, pre, reverse):
    cols = [{i: f(T1[i][pre + 'SHOT_XG_AT_PHASE_' + k] / P[i], 2) for i in IDS} for k in XPH]
    tot = {i: f(T1[i][pre + 'SHOT_XG'] / P[i], 2) for i in IDS}
    for i in IDS:
        ok(abs(sum(T1[i][pre + 'SHOT_XG_AT_PHASE_' + k] for k in XPH) - T1[i][pre + 'SHOT_XG']) < 0.02, pg.n, lang, f'phases sum to xG {EN_S[i]}')
        row(pg, lang, [nm(i, lang)] + [c[i] for c in cols] + [tot[i]])
    order = sorted(IDS, key=lambda i: (-T1[i][pre + 'SHOT_XG'] if reverse else T1[i][pre + 'SHOT_XG']))
    ys = {i: min(w[1] for w in pg.words if w[4] == nm(i, lang).split()[0] and w[0] < 400) for i in IDS}
    ok(sorted(IDS, key=lambda i: ys[i]) == order or [Decimal(tot[i]) for i in sorted(IDS, key=lambda i: ys[i])] == [Decimal(tot[i]) for i in order],
       pg.n, lang, 'bar order')
    return cols, tot

def page14(pg, lang):
    cols, tot = xg_phase_page(pg, lang, '', True)
    s = [sum(T1[i]['SHOT_XG_AT_PHASE_' + k] for i in IDS) for k in XPH]
    g = [sum(T1[i]['GOALS_AT_PHASE_' + k] for i in IDS) for k in XPH]
    lg = {pct(x / sum(s)) for x in s} | {str(int(x)) for x in g}
    cl = sum((claim_top(c) for c in cols), [])
    Ins(pg, lang, SIDE).check(facts_from(cols + [tot]), lg, cl)

def page_index(pdf, pattern):
    for n in range(1, 60):
        t = subprocess.run(['pdftotext', '-f', str(n), '-l', str(n), '-raw', pdf, '-'], capture_output=True, text=True).stdout
        if not t:
            return None
        if re.search(pattern, t.split('\n')[1] if '\n' in t else ''):
            return n

def page15(pg, lang):
    C = {int(r[0]): dict(zip(L9['cols'], r)) for r in L9['rows']}
    pens = [dict(zip(L10['cols'], r)) for r in L10['rows']]
    ps0 = lambda p: p['POSTSHOT_XG'] or 0.0
    vals = {}
    for i in IDS:
        c = C[i]
        mine = [p for p in pens if p['squadId'] == i]; vs = [p for p in pens if p['opponentSquadId'] == i]
        ok(abs(c['CONCEDED_SHOT_XG'] - c['O_SHOT_XG']) < 0.05 and abs(c['CONCEDED_POSTSHOT_XG'] - c['O_POSTSHOT_XG']) < 0.05 and c['CONCEDED_GOALS'] == c['O_GOALS'], pg.n, lang, f'conceded = opponents {EN_S[i]}')
        ok(c['goalsTeam'] == TB[i]['GF'] and c['goalsOpponent'] == TB[i]['GA'], pg.n, lang, f'L9 goals = results {EN_S[i]}')
        g = c['GOALS'] - sum(p['result'] == 'SUCCESS' for p in mine)
        xg = c['SHOT_XG'] - sum(p['SHOT_XG'] for p in mine)
        ps = c['POSTSHOT_XG'] - sum(ps0(p) for p in mine)
        ga = c['O_GOALS'] - sum(p['result'] == 'SUCCESS' for p in vs)
        xga = c['O_SHOT_XG'] - sum(p['SHOT_XG'] for p in vs)
        psa = c['O_POSTSHOT_XG'] - sum(ps0(p) for p in vs)
        d = lambda a, b: sg(Decimal(f(a, 1)) - Decimal(f(b, 1)), 1)
        vals[i] = [str(int(g)), f(xg), f(ps), d(ps, xg), d(g, ps), str(int(ga)), f(xga), f(psa), d(psa, ga)]
        row(pg, lang, [nm(i, lang)] + vals[i])
    ys = {i: min(w[1] for w in pg.words if w[4] == nm(i, lang).split()[0] and w[0] < 400) for i in IDS}
    ok(sorted(IDS, key=lambda i: ys[i]) == ORDER, pg.n, lang, 'rows in final-table order')
    cols = [{i: vals[i][k] for i in IDS} for k in range(9)]
    psucc = [p for p in pens if p['result'] == 'SUCCESS']
    ok(all(p['POSTSHOT_XG'] is not None for p in psucc), pg.n, lang, 'scored penalties have post-shot xG')
    tg = sum(C[i]['GOALS'] for i in IDS) - len(psucc)
    txg = sum(C[i]['SHOT_XG'] for i in IDS) - sum(p['SHOT_XG'] for p in pens)
    tps = sum(C[i]['POSTSHOT_XG'] for i in IDS) - sum(ps0(p) for p in pens)
    sot_pen = sum(1 for p in pens if p['POSTSHOT_XG'] is not None)
    tsot = sum(C[i]['SHOT_AT_GOAL_NUMBER_ON_TARGET'] for i in IDS) - sot_pen
    gk = page_index(pg.pdf, r'^(Goalkeepers|门将)')
    pos = sum(1 for i in IDS if Decimal(vals[i][8]) > 0)
    lg = {str(int(tsot)), f(txg), f(tps), str(int(tg)), str(len(pens)), str(len(psucc)), f(sum(p['SHOT_XG'] for p in pens)),
          f(sum(ps0(p) for p in pens)), str(pos), '16', str(gk)}
    cl = claim_top(cols[3]) + claim_top(cols[3], False) + claim_top(cols[4]) + claim_top(cols[4], False) + claim_top(cols[8]) + claim_top(cols[8], False)
    Ins(pg, lang, SIDE).check(facts_from(cols), lg, cl)

def page16(pg, lang):
    so = {i: f(SU[i]['SUFFERED_BYPASSED_OPPONENTS'], 1) for i in IDS}
    sd = {i: f(SU[i]['SUFFERED_BYPASSED_DEFENDERS'], 1) for i in IDS}
    net = {i: sg(SU[i]['BYPASSED_OPPONENTS'] - SU[i]['SUFFERED_BYPASSED_OPPONENTS'], 1) for i in IDS}
    for c, hi in ((so, False), (sd, False), (net, True)):
        rk = comp_rank(c, hi)
        for i in IDS:
            row(pg, lang, [f'{rk[i]}.', nm(i, lang), c[i]])
    cl = claim_top(so, False) + claim_top(so, False, 2) + claim_top(so) + claim_top(sd, False) + claim_top(sd, False, 2) + claim_top(sd) + \
         claim_top(net) + claim_top(net, False)
    Ins(pg, lang, SIDE).check(facts_from([so, sd, net]), set(), cl)

def page17(pg, lang):
    cols, tot = xg_phase_page(pg, lang, 'A_', False)
    cl = sum((claim_top(c) + claim_top(c, False) for c in cols), [])
    Ins(pg, lang, SIDE).check(facts_from(cols + [tot]), set(), cl)

def page18(pg, lang):
    ppda = {i: f(SC[i]['PPDA'], 2) for i in IDS}
    ht = {i: f(SC[i]['MEAN_PRESSURE_HEIGHT'], 1) for i in IDS}
    pr = {i: f(SU[i]['NUMBER_OF_PRESSES'], 1) for i in IDS}
    rk = comp_rank(pr)
    for i in IDS:
        row(pg, lang, [f'{rk[i]}.', nm(i, lang), pr[i]])
    cl = claim_top(ppda, False) + claim_top(ppda, False, 2) + claim_top(ppda) + claim_top(ht) + claim_top(ht, k=2) + claim_top(ht, False) + \
         claim_top(pr) + claim_top(pr, k=2) + claim_top(pr, False)
    Ins(pg, lang, SIDE).check(facts_from([ppda, ht, pr]), set(), cl)

def page19(pg, lang):
    bw = {i: f(SU[i]['BALL_WIN_REMOVED_OPPONENTS'], 1) for i in IDS}
    z = 'BALL_WIN_REMOVED_OPPONENTS_IN_PITCH_POSITION_'
    for i in IDS:
        ok(sum(SU[i][z + k] for k in ('FIRST_THIRD', 'MIDDLE_THIRD', 'FINAL_THIRD', 'OPPONENT_BOX')) <= SU[i]['BALL_WIN_REMOVED_OPPONENTS'] + 0.01,
           pg.n, lang, f'zones <= total {EN_S[i]}')
    ft = {i: f(SU[i][z + 'FINAL_THIRD'], 1) for i in IDS}
    cr = {i: f(SU[i]['CRITICAL_BALL_LOSS_NUMBER'], 1) for i in IDS}
    rk = comp_rank(cr, False)
    for i in IDS:
        row(pg, lang, [nm(i, lang), bw[i]])
        row(pg, lang, [f'{rk[i]}.', nm(i, lang), cr[i]])
    cl = claim_top(bw) + claim_top(bw, k=2) + claim_top(bw, False) + claim_top(ft) + claim_top(ft, k=2) + claim_top(cr, False) + claim_top(cr)
    Ins(pg, lang, SIDE).check(facts_from([bw, ft, cr]), set(), cl)

def page20(pg, lang):
    k = 'AT_PHASE_SET_PIECE'
    g = {i: str(int(T1[i]['GOALS_' + k])) for i in IDS}; x = {i: f(T1[i]['SHOT_XG_' + k], 1) for i in IDS}
    ga = {i: str(int(T1[i]['A_GOALS_' + k])) for i in IDS}; xa = {i: f(T1[i]['A_SHOT_XG_' + k], 1) for i in IDS}
    cols = [g, x, ga, xa] + [{i: str(int(SP[i][c])) for i in IDS} for c in ('att_CORNER_n', 'att_CORNER_g', 'att_FREE_KICK_g', 'att_THROW_IN_g')]
    for i in IDS:
        row(pg, lang, nm(i, lang, True).split() + [c[i] for c in cols])
    lgg = sum(int(g[i]) for i in IDS); tg = sum(TB[i]['GF'] for i in IDS)
    lgx = sum(T1[i]['SHOT_XG_' + k] for i in IDS)
    lsp = L2['lg_sp']
    ok(sum(SP[i]['att_CORNER_g'] for i in IDS) == lsp['CORNER'][1], pg.n, lang, 'corner goals = league corner total')
    lg = {str(lgg), pct(lgg / tg), f(lgx, 1), str(lsp['CORNER'][1]), str(lsp['FREE_KICK'][1]), str(lsp['THROW_IN'][1])}
    cl = claim_top(g) + claim_top(g, k=2) + claim_top(x) + claim_top(ga, False) + claim_top(ga) + claim_top(xa, False)
    Ins(pg, lang, SIDE).check(facts_from(cols), lg, cl)

def page21(pg, lang):
    ct = L2['corner_types']
    for t, n, xg, gl in ct:
        row(pg, lang, [str(int(gl)), f(xg, 1), f(xg / n * 100, 1)])
        ok(any(norm(w[4]) == str(n) for w in pg.words), pg.n, lang, f'corner type count {n} missing')
    cols = [{i: str(int(T1[i]['GOALS_BY_ACTION_' + a])) if j == 0 else f(T1[i]['SHOT_XG_BY_ACTION_' + a], 1) for i in IDS}
            for a in ('PENALTY_KICK', 'HEADER', 'LONG_RANGE_SHOT') for j in (0, 1)]
    for i in IDS:
        row(pg, lang, [nm(i, lang)] + [c[i] for c in cols])
    ok(sum(T1[i]['GOALS_BY_ACTION_PENALTY_KICK'] for i in IDS) == sum(r[7] == 'SUCCESS' for r in L10['rows']), pg.n, lang, 'penalty goals: L1 = L10 events')
    lsp = L2['lg_sp']
    tot = lambda a, c: sum(T1[i][c + a] for i in IDS)
    lg = {str(lsp['CORNER'][0]), str(int(sum(r[3] for r in ct))), f(sum(r[2] for r in ct), 1), str(lsp['CORNER'][1]), f(lsp['CORNER'][2], 1),
          '100'} | {str(int(tot(a, 'GOALS_BY_ACTION_'))) for a in ('PENALTY_KICK', 'HEADER', 'LONG_RANGE_SHOT')} | \
         {f(tot(a, 'SHOT_XG_BY_ACTION_'), 1) for a in ('HEADER', 'LONG_RANGE_SHOT')}
    srt = sorted(ct, key=lambda r: -r[1])
    lg |= {str(srt[0][1]), str(int(srt[0][3])), str(srt[1][1]), str(srt[2][1])}
    cl = claim_top(cols[0]) + claim_top(cols[0], k=2) + claim_top(cols[2])
    Ins(pg, lang, SIDE).check(facts_from(cols), lg, cl)

def page22(pg, lang):
    for i in IDS:
        tf, ta = L3['team'][str(i)]['for'], L3['team'][str(i)]['against']
        ok(sum(tf) == TB[i]['GF'] and sum(ta) == TB[i]['GA'], pg.n, lang, f'periods sum to GF/GA {EN_S[i]}')
        row(pg, lang, [nm(i, lang)] + [str(v) for v in tf + ta])
    b = L3['lg_bins']
    ok(sum(b) == L3['n_goals'] == sum(TB[i]['GF'] for i in IDS), pg.n, lang, 'league bins sum to goals')
    late_f = {i: str(L3['team'][str(i)]['for'][5]) for i in IDS}; late_a = {i: str(L3['team'][str(i)]['against'][5]) for i in IDS}
    lg = {str(L3['n_goals']), str(b[5]), pct(b[5] / sum(b)), str(b[0]), str(L3['lg_stop']), '76', '1', '15', '31', '45', '90'}
    cl = claim_top(late_f) + claim_top(late_f, k=2) + claim_top(late_a) + claim_top(late_a, False)
    Ins(pg, lang, SIDE).check(facts_from([late_f, late_a]), lg, cl)

def page23(pg, lang):
    reds = collections.Counter(int(r[1]) for r in REDS['rows'])
    cols = collections.defaultdict(dict)
    for i in IDS:
        t = L3['team'][str(i)]; st = t['state']; tm = sum(v[0] for v in st.values())
        ok(abs((SU[i]['RED_CARD'] + SU[i]['SECOND_YELLOW_CARD']) * P[i] - reds[i]) < 0.01, pg.n, lang, f'reds: event list = per-match totals {EN_S[i]}')
        sh = [pct(st[k][0] / tm) for k in ('Leading', 'Level', 'Trailing')]
        vals = [str(t['first'][0]), str(t['first'][1]), str(t['cb'][0]), str(t['cb'][1]), str(reds[i])]
        ok(find_seq(pg.words, nm(i, lang).split() + sh + vals, 6) or (find_seq(pg.words, nm(i, lang).split() + vals, 6) and find_seq(pg.words, sh, 6)),
           pg.n, lang, f'row not found: {nm(i, lang)} {sh} {vals}')
        for k, v in zip(('lead', 'level', 'trail', 'f', 'fp', 'cb', 'cbp', 'red'), sh + vals):
            cols[k][i] = v
    fg = L3['first_goal']
    lg = {str(fg['matches_with_goal']), str(fg['W']), pct(fg['W'] / fg['matches_with_goal']), str(fg['D']), str(fg['L']), str(len(REDS['rows']))}
    cl = claim_top(cols['cbp']) + claim_top(cols['cbp'], k=2) + claim_top(cols['red'])
    ins = Ins(pg, lang, SIDE)
    ins.check(facts_from(cols.values()), lg, cl)
    for i, v in claim_top(cols['red'], False):     # "Henan had none" – named without a digit when zero
        ok(nm(i, lang) in ins.raw and (v != '0' or re.search(r'none|没有|无', ins.raw)), pg.n, lang, f'fewest reds {EN_S[i]} {v} not stated')

RECV = ['BTL', 'OUT_WIDE', 'FDR', 'IN_THE_BOX']
def rk_cols(key):
    """(display dict, high-is-1) per column, computed from raw."""
    pm = lambda k: {i: T1[i][k] / P[i] for i in IDS}
    su = lambda k: {i: SU[i][k] for i in IDS}
    sc = lambda k: {i: SC[i][k] for i in IDS}
    reds = collections.Counter(int(r[1]) for r in REDS['rows'])
    rv = lambda side, k: {i: L8['recv'][str(i)][side]['BYPASSED_OPPONENTS_RECEIVING_BY_ACTION_AVAILABILITY_' + k] for i in IDS}
    gf = {i: TB[i]['GF'] / P[i] for i in IDS}; ga = {i: TB[i]['GA'] / P[i] for i in IDS}
    C = {
     'att': [(gf, 1, 2), (pm('SHOT_XG'), 1, 2), (pm('PACKING_XG'), 1, 2), (pm('SHOT_AT_GOAL_NUMBER'), 1, 1), (su('SHOT_ASSISTS'), 1, 1),
             (su('EXPECTED_GOAL_ASSISTS'), 1, 2), (su('BYPASSED_OPPONENTS'), 1, 1), (su('BYPASSED_DEFENDERS'), 1, 1), (sc('PXT_POSITIVE'), 1, 2)],
     'def': [(ga, 0, 2), (pm('A_SHOT_XG'), 0, 2), (pm('A_PACKING_XG'), 0, 2), (pm('A_SHOT_AT_GOAL_NUMBER'), 0, 1), (su('SUFFERED_BYPASSED_OPPONENTS'), 0, 1),
             (su('SUFFERED_BYPASSED_DEFENDERS'), 0, 1), (sc('PPDA'), 0, 2), (su('BALL_WIN_REMOVED_OPPONENTS'), 1, 1), (su('NUMBER_OF_PRESSES'), 1, 1)],
     'duel': [(sc('RATIO_DUELS'), 1, 'p'), (sc('RATIO_AERIAL_DUELS'), 1, 'p'), (sc('RATIO_GROUND_DUELS'), 1, 'p'), (sc('RATIO_SECOND_BALL_WINS'), 1, 'p'),
              (su('CRITICAL_BALL_LOSS_NUMBER'), 0, 1), (su('SECOND_BALL_WIN'), 1, 1), (su('NUMBER_OF_FOULS'), 0, 1), (su('YELLOW_CARD'), 0, 2), ({i: reds[i] for i in IDS}, 0, 0)],
     'recv': [(rv('own', k), 1, 1) for k in RECV] + [(rv('conceded', k), 0, 1) for k in RECV]}[key]
    out = []
    for vals, hi, d in C:
        disp = {i: pct(vals[i]) if d == 'p' else f(vals[i], d) for i in IDS}
        out.append((disp, comp_rank(disp, bool(hi))))
    return out

def rk_page(key):
    def fn(pg, lang):
        cols = rk_cols(key)
        for i in IDS:
            heat(pg, lang, nm(i, lang), [str(c[1][i]) for c in cols], [c[0][i] for c in cols])
        cnt = {i: str(sum(1 for c in cols if c[1][i] <= 3)) for i in IDS}
        facts = facts_from([cnt])
        for i in IDS:
            facts[i].add(str(len(cols)))
        cl = claim_top(cnt) + claim_top(cnt, k=2) + claim_top(cnt, k=3)
        cl = [(i, v) for i, v in cl if v != str(len(cols))] + [(i, v) for i, v in cl if v == str(len(cols))]
        Ins(pg, lang, BOTTOM(700)).check(facts, {str(len(cols))}, cl)
    return fn

POSZ = dict(GK='门将', CB='中卫', RB='右后卫', LB='左后卫', DM='后腰', CM='中场', AM='前腰', RW='右边锋', LW='左边锋', ST='中锋')
P5 = {(r[0], r[1]): dict(zip(L5['cols'], r)) for r in L5['rows']}
FPN = {(int(sq), r[0]): r for sq, rows in json.load(open(f'{TJ}/lg_fp.json'))['players'].items() for r in rows}
def poslab(sq, pid, lang):
    sh = sorted(((k, v) for k, v in P5[(sq, pid)]['shares'].items() if v >= 0.95), key=lambda kv: -kv[1])[:3]
    out = []
    for k, v in sh:
        out += ([k if lang == 'en' else POSZ[k], f(v, 1), '·'])
    return out[:-1]

PROFG = {'CB': {'CENTRAL_DEFENDER'}, 'FB': {'RIGHT_WINGBACK_DEFENDER', 'LEFT_WINGBACK_DEFENDER'}, 'CM': {'DEFENSE_MIDFIELD', 'CENTRAL_MIDFIELD'},
         'OM': {'ATTACKING_MIDFIELD', 'RIGHT_WINGER', 'LEFT_WINGER'}, 'ST': {'CENTER_FORWARD'}, 'GK': {'GOALKEEPER'}}
def best_profile(g, sq, pid):
    pr = next((r for r in L7['lists'][g]['rows'] if r['sq'] == sq and r['id'] == pid), None)
    if pr is None:
        return 'missing'
    cand = [(v, p) for p, v in pr['scores'].items() if set(L7['positions'][p]) & PROFG[g]
            and pr['setShare'].get(','.join(sorted(L7['positions'][p])), 0) >= 8]
    if not cand:
        return None
    return pct(max(cand)[0])

def player_rows(g):
    cols = L4[g + '_cols']
    return [dict(zip(cols, r)) for r in L4[g]]

def plist_page(g, n, extra):
    def fn(pg, lang):
        rows = player_rows(g)
        key = 'GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG' if g == 'GK' else 'IMPECT_SCORE_PACKING'
        imp = [f(r['IMPECT_SCORE_PACKING'], 2) for r in rows]
        kv = [f(r[key], 2) for r in rows]
        ok(all(D(kv[k]) >= D(kv[k + 1]) for k in range(len(kv) - 1)), pg.n, lang, f'{g} list sorted by {key}')
        # pool sizes were counted in the Impect sandbox on score rows; here: every listed player meets the 8-match floor
        ok(all((r.get('share_ps') or r['share']) >= 8 for r in rows), pg.n, lang, f'{g}: all players have >= 8 full matches')
        nn = min(n, len(rows))
        shown = [r for k, r in enumerate(rows) if k < nn or D(kv[k]) == D(kv[nn - 1])]   # ties at the cut-off belong in the list
        rk = {k: 1 + sum(1 for x in kv if D(x) > D(kv[k])) for k in range(len(shown))}
        facts = collections.defaultdict(set)
        for k, r in enumerate(shown):
            sq, pid = int(r['squadId']), int(r['playerId'])
            p5 = P5[(sq, pid)]
            share = r.get('share_ps') or r['share']
            ok(abs(share - (p5['share'] if g == 'overall' else sum(v for kk, v in p5['shares'].items() if kk in GRPPOS[g]))) < 0.06, pg.n, lang,
               f'role share L4 = L5 {r["playerName"]}')
            vals = ([f(share, 1), imp[k], f(r['OFFENSIVE_IMPECT_SCORE_PACKING'], 2), f(r['DEFENSIVE_IMPECT_SCORE_PACKING'], 2)] if g != 'GK' else []) + extra(r, p5, sq, pid)
            pos = poslab(sq, pid, lang) if g != 'GK' else []
            seq = [f'{rk[k]}.'] + r['playerName'].split() + [nm(sq, lang)] + pos + vals
            if g == 'GK':
                seq = [f'{rk[k]}.'] + r['playerName'].split() + [nm(sq, lang)] + extra(r, p5, sq, pid)
            row(pg, lang, seq)
            if g in PROFG:
                bp = best_profile(g, sq, pid)
                ok(bp != 'missing', pg.n, lang, f'no raw profile scores for {r["playerName"]}')
                if bp not in (None, 'missing'):
                    ok(any(
                        norm(w[4]) == bp and abs((w[1] + w[3]) / 2 - lc) < 6 for w in pg.words
                        for lc in [(x[1] + x[3]) / 2 for x in pg.words if x[4] == r['playerName'].split()[0]]), pg.n, lang,
                       f'profile {bp} for {r["playerName"]}')
            facts[sq] |= {norm(v) for v in seq if re.fullmatch(r'[\-−+]?[\d.]+%?', v)}
        lg = {'90', str(len({int(r['squadId']) for r in shown})), str(L4['pool_' + g]), '8'}
        if g == 'GK':
            pv = [D(f(r['GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG'], 2)) for r in rows]
            lg |= {str(sum(1 for v in pv if v > 0)), str(len(rows)), '35'}
        lead, second = shown[0], [r for r in shown if f(r[key], 2) != f(shown[0][key], 2)][0]
        cl = [(int(lead['squadId']), f(lead[key], 2)), (int(second['squadId']), f(second[key], 2))]
        Ins(pg, lang, BOTTOM(722)).check(facts, lg, cl)
    return fn

GRPPOS = {'CB': {'CB'}, 'FB': {'RB', 'LB'}, 'CM': {'DM', 'CM'}, 'OM': {'AM', 'RW', 'LW'}, 'ST': {'ST'}, 'GK': {'GK'}}
def pool_size(g):
    if g == 'overall':
        return sum(1 for r in P5.values() if r['share'] >= 8 and r['shares'].get('GK', 0) < r['share'] / 2)
    return sum(1 for r in P5.values() if sum(v for k, v in r['shares'].items() if k in GRPPOS[g]) >= 8)

seas = lambda p5, sq, pid: [str(int(p5['GOALS'])), str(int(FPN.get((sq, pid), [0] * 7)[3]))]
EXTRA = {
 'overall': lambda r, p5, sq, pid: seas(p5, sq, pid) + [f(p5['SHOT_XG'], 1), f(p5['EXPECTED_GOAL_ASSISTS'], 1)],
 'CB': lambda r, p5, sq, pid: [pct(r['RATIO_PASSING_ACCURACY']), pct(r['RATIO_AERIAL_DUELS']), f(r['BYPASSED_OPPONENTS'], 1), f(r['BALL_WIN_REMOVED_OPPONENTS'], 1)],
 'FB': lambda r, p5, sq, pid: [f(r['BYPASSED_OPPONENTS'], 1), f(r['EXPECTED_GOAL_ASSISTS'], 2), f(r['BALL_WIN_REMOVED_OPPONENTS'], 1), f(r['NUMBER_OF_PRESSES'], 1)],
 'CM': lambda r, p5, sq, pid: [pct(r['RATIO_PASSING_ACCURACY']), f(r['BYPASSED_OPPONENTS'], 1), f(r['BALL_WIN_REMOVED_OPPONENTS'], 1), f(r['NUMBER_OF_PRESSES'], 1)],
 'OM': lambda r, p5, sq, pid: [f(r['SHOT_XG'], 2), f(r['EXPECTED_GOAL_ASSISTS'], 2), f(r['BYPASSED_DEFENDERS_RECEIVING'], 1)] + seas(p5, sq, pid),
 'ST': lambda r, p5, sq, pid: [f(r['SHOT_XG'], 2), f(r['SHOT_AT_GOAL_NUMBER'], 2), f(r['BYPASSED_DEFENDERS_RECEIVING'], 1), pct(r['RATIO_AERIAL_DUELS'])] + seas(p5, sq, pid),
 'GK': lambda r, p5, sq, pid: [f(r['share'], 1), f(r['GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG'], 2), f(r['CONCEDED_GOALS'], 2), f(r['CONCEDED_POSTSHOT_XG'], 2),
                               pct(r['GK_CAUGHT_AND_PUNCHED_HIGH_BALLS_PERCENT']), pct(r['GK_SUCCESSFUL_LAUNCHES_PERCENT']), pct(r['RATIO_PASSING_ACCURACY']),
                               f(r['IMPECT_SCORE_PACKING'], 2)],
}

def page29(pg, lang):
    allp = [(sq, pid, r) for (sq, pid), r in P5.items()]
    for (sq, pid), r in P5.items():
        if r['GOALS'] > 0 or FPN.get((sq, pid), [0] * 7)[3] > 0:
            ok((sq, pid) in FPN, pg.n, lang, f'event-level row exists for player {pid}')
    for (sq, pid), fp in FPN.items():
        ok(int(fp[5]) == int(P5[(sq, pid)]['GOALS']) if (sq, pid) in P5 else fp[5] == 0, pg.n, lang, f'event goals = KPI goals {fp[1]}')
    gl = sorted(allp, key=lambda x: -x[2]['GOALS']); cut = gl[19][2]['GOALS']
    facts = collections.defaultdict(set)
    for sq, pid, r in [x for x in gl if x[2]['GOALS'] >= cut]:
        g = int(r['GOALS']); pk = int(r['GOALS_BY_ACTION_PENALTY_KICK'])
        rk = 1 + sum(1 for x in gl if x[2]['GOALS'] > g)
        row(pg, lang, [f'{rk}.'] + FPN[(sq, pid)][1].split() + [nm(sq, lang), str(g)] + ([f'({pk})'] if pk else []) + [f(r['SHOT_XG'], 1)])
        facts[sq] |= {str(g), str(pk), f(r['SHOT_XG'], 1)}
    al = sorted(FPN.items(), key=lambda kv: -kv[1][3]); acut = al[19][1][3]
    for (sq, pid), fp in [kv for kv in al if kv[1][3] >= acut]:
        rk = 1 + sum(1 for kv in al if kv[1][3] > fp[3])
        xa = P5[(sq, pid)]['EXPECTED_GOAL_ASSISTS']
        row(pg, lang, [f'{rk}.'] + fp[1].split() + [nm(sq, lang), str(int(fp[3])), f(xa, 1)])
        facts[sq] |= {str(int(fp[3])), f(xa, 1)}
    cl = [(gl[0][0], str(int(gl[0][2]['GOALS']))), (gl[1][0], str(int(gl[1][2]['GOALS']))), (al[0][0][0], str(int(al[0][1][3]))), (al[1][0][0], str(int(al[1][1][3])))]
    Ins(pg, lang, BOTTOM(736)).check(facts, set(), cl)

def text_page(allowed):
    """appendix pages: every number in the body must be in the independently derived set."""
    def fn(pg, lang):
        t = pg.text(0, 1440, 60, 765)
        t = join_lines(t, lang)
        al = {norm(x) for x in allowed(pg, lang)}
        for m in NUM.finditer(t):
            ok(norm(m.group()) in al, pg.n, lang, f'unexplained number {m.group()!r} in: …{t[max(0, m.start() - 50):m.end() + 15]}…')
    return fn

def allowed36(pg, lang):
    return {'2026', str(len(M)), '90', '8', str(8 * 90), '0', '100', '100%', '35'}

def allowed37(pg, lang):
    FJ = json.load(open(f'{B}/facts.json'))
    ok(FJ['checks_failed'] == [], pg.n, lang, 'pipeline reports failed checks')
    ch = [m for m in M if m[1] == '2026-05-16' and m[3] == 1884 and m[4] == 15235]
    ok(len(ch) == 1 and (ch[0][5], ch[0][6]) == (3, 1), pg.n, lang, 'changed match Taishan 3-1 Chongqing on 16 May')
    a, b = ORDER[0], ORDER[1]
    return {'2026', '6', '3', '8', '11', PREP_DAY, '12', '9', '13', '5', '16', '1', '0.50', '30', str(len(M)), str(FJ['n_checks']),
            str(sum(1 for i in IDS if DED[i])), str(sum(DED.values())), str(FINAL[a]), str(len(REDS['rows'])), str(len(IDS))}

def allowed38(pg, lang):
    sp = page_index(pg.pdf, r'^(Style of play|比赛风格)$')
    return {str(sp), '2026', '16', '0', '100', '50', '1', '9', '6', '8', '5'}   # factor counts: Impect style glossary (not in raw)

def page2(pg, lang):
    t = pg.text(0, 1440, 60, 765)
    sq = lambda x: re.sub(r'\s+', '', x)
    tc = sq(t)
    n = 3
    while True:
        tt = subprocess.run(['pdftotext', '-f', str(n), '-l', str(n), '-raw', pg.pdf, '-'], capture_output=True, text=True).stdout
        if not tt:
            break
        title = tt.split('\n')[1]
        k = tc.find(sq(title))
        ok(k >= 0 and re.match(r'.{0,30}?(?<!\d)' + str(n) + r'(?:(?!\d)|(?=0\d))', tc[k + len(sq(title)):]) is not None, pg.n, lang,
           f'contents entry missing or wrong page: {title} -> {n}')
        n += 1
    ok(re.search(rf'(?<!\d){n - 1}\s*(pages|页)', t) is not None, pg.n, lang, f'contents states {n - 1} pages')

def allowed1(pg, lang):
    n = len(M); hw = sum(1 for m in M if m[5] > m[6]); dr = sum(1 for m in M if m[5] == m[6])
    g = sum(int(m[5]) + int(m[6]) for m in M)
    gl = max(P5.values(), key=lambda r: r['GOALS'])
    champ = ORDER[0]
    t = pg.text(0, 1440, 0, 810)
    ok(nm(champ, lang, True) in t, pg.n, lang, f'champion {EN_FULL[champ]} named')
    top = [k for k, r in P5.items() if r['GOALS'] == gl['GOALS']]
    ok(all(FPN[k][1] in t for k in top), pg.n, lang, 'top scorer named')
    return {'2026', '30', '3', '6', '11', '8', '12', PREP_DAY, str(FINAL[champ]), str(n), str(g), f(g / n, 2), pct(hw / n), str(hw), str(dr), str(n - hw - dr),
            str(int(gl['GOALS'])), str(sum(1 for i in IDS if DED[i])), str(sum(DED.values())), f(sum(T1[i]['SHOT_XG'] for i in IDS), 1)}

PAGES = {1: text_page(allowed1), 2: page2, 3: page3, 4: page4, 5: page5, 6: page6, 7: page7, 8: page8, 9: page9, 10: page10, 11: page11, 12: page12, 13: page13,
         14: page14, 15: page15, 16: page16, 17: page17, 18: page18, 19: page19, 20: page20, 21: page21, 22: page22, 23: page23,
         24: rk_page('att'), 25: rk_page('def'), 26: rk_page('duel'), 27: rk_page('recv'), 28: plist_page('overall', 20, EXTRA['overall']), 29: page29,
         30: plist_page('CB', 20, EXTRA['CB']), 31: plist_page('FB', 20, EXTRA['FB']), 32: plist_page('CM', 20, EXTRA['CM']),
         33: plist_page('OM', 20, EXTRA['OM']), 34: plist_page('ST', 10, EXTRA['ST']), 35: plist_page('GK', 99, EXTRA['GK']),
         36: text_page(allowed36), 37: text_page(allowed37), 38: text_page(allowed38)}

# ================================================================== run
if __name__ == '__main__':
    en, zh = sys.argv[1], sys.argv[2]
    only = {int(x) for x in sys.argv[3:]} or set(PAGES)
    for x in PREC_FAIL:
        FAILS.append(f'L11 full precision disagrees with stored value: {x}')
    RES['checks'] += 1
    for n, fn in sorted(PAGES.items()):
        if n not in only:
            continue
        for lang, pdf in (('en', en), ('zh', zh)):
            before = len(FAILS)
            try:
                fn(Page(pdf, n), lang)
            except Exception as e:
                import traceback; traceback.print_exc()
                FAILS.append(f'p{n} {lang}: audit error {e!r}')
            RES[f'p{n}'] += 1
    print(f'audit: {RES["checks"]} checks on pages {sorted(only & set(PAGES))}, {len(FAILS)} failed, {len(WARN)} warnings')
    for x in FAILS:
        print('FAIL', x)
    for x in WARN:
        print('WARN', x)
    for x in sorted(AMBIG, key=lambda t: t[3]):
        print('EXACT-HALF (half-up applied, value is exact at full precision)', x)
    sys.exit(1 if FAILS else 0)
