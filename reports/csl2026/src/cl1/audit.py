# Independent audit of the rendered China League One 2026 sample-edition report (Chinese).
#
# Recomputes the report's numbers straight from the raw Impect pulls (raw/*.json) and looks for them in the
# text of the final PDF (pdftotext -bbox / -raw). It deliberately does not import or read build_facts.py,
# build_text.py, facts.json, data_*.js, text_*.js or the template: per-match values, ranks, leaders, tie groups
# and list cut-offs are re-derived here, so a pipeline bug cannot hide itself.
#
#   row(pg, seq)    – the tokens of seq must appear consecutively, left to right, on ONE visual line of the page
#   claim(pg, s)    – sentence fragment s (built here from raw data) must appear in the page text
#
# Usage:  python3 audit.py report.pdf     (exit code 1 if anything fails)
import json, re, sys, subprocess, collections, os, math
from decimal import Decimal, ROUND_HALF_UP

B = os.path.dirname(os.path.abspath(__file__))
R = lambda f: json.load(open(f'{B}/raw/{f}.json'))
A, FL, C, DP = R('A_team'), R('B_flow'), R('C_fp_pens'), R('D_players')
PDF = sys.argv[1]

ZH = {2117: "长春亚泰", 17819: "大连鲲城", 17834: "定南赣联", 17816: "佛山南狮", 17836: "广东广州豹", 17821: "广西恒宸", 3515: "梅州客家", 17832: "南京城市",
      5055: "南通支云", 17831: "陕西联合", 17818: "上海嘉定汇龙", 17814: "深圳青年人", 17813: "石家庄功夫", 17815: "苏州东吴", 17833: "无锡吴钩", 17835: "延边龙鼎"}
ZS = {2117: "长春", 17819: "大连", 17834: "定南", 17816: "佛山", 17836: "广州豹", 17821: "广西", 3515: "梅州", 17832: "南京",
      5055: "南通", 17831: "陕西", 17818: "嘉定", 17814: "深圳", 17813: "石家庄", 17815: "苏州", 17833: "无锡", 17835: "延边"}
JD = 17818
IDS = list(ZH)                                   # pinyin order (as listed above)
full = lambda i: ZH[i] + ('*' if i == JD else '')
short = lambda i: ZS[i] + ('*' if i == JD else '')

# ------------------------------------------------------------------ formatting (half-up on the decimal representation)
def rnd(v, d): return Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
def f(v, d=1):
    s = str(rnd(v, d)); return s[1:] if s.startswith('-') and set(s[1:]) <= set('0.') else s
def sg(v, d=1):
    s = f(v, d); return s.replace('-', '−') if s.startswith('-') else s if set(s) <= set('0.') else '+' + s
def pct(v, d=0): return f(float(v) * 100, d) + '%'
def dd(a, b, d=2): return float(rnd(a, d)) - float(rnd(b, d))   # difference of displayed values
def comp_rank(disp, high=True):
    num = {k: float(str(v).rstrip('%').replace('−', '-')) for k, v in disp.items()}
    return {k: 1 + sum(1 for x in num.values() if (x > v if high else x < v)) for k, v in num.items()}
def leaders(disp, high=True):
    rk = comp_rank(disp, high); return [k for k in disp if rk[k] == 1]
def jn(ids): return '、'.join(short(i) for i in ids)

# ------------------------------------------------------------------ PDF access
def unesc(s): return s.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&apos;', "'").replace('&quot;', '"')
def N(s): return s.replace('−', '-').replace('（', '(').replace('）', ')').replace('，', ',').replace('：', ':').replace('；', ';')
class Page:
    def __init__(self, n):
        out = subprocess.run(['pdftotext', '-f', str(n), '-l', str(n), '-bbox', PDF, '-'], capture_output=True, text=True).stdout
        words = [(float(a), float(b), float(c), float(d), unesc(w)) for a, b, c, d, w in
                 re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', out)]
        self.n = n
        self.raw = subprocess.run(['pdftotext', '-f', str(n), '-l', str(n), '-raw', PDF, '-'], capture_output=True, text=True).stdout
        self.flat = N(re.sub(r'\s', '', self.raw))
        self.title = self.raw.split('\n')[2] if n > 2 else ''
        # the '*' after 嘉定 sits on a raised baseline and pdftotext may emit it as its own word: drop it for line matching
        # (its presence is checked separately in the flat text)
        self.words = [(x0, (y0 + y1) / 2, N(w).replace('*', '')) for x0, y0, x1, y1, w in words if N(w).replace('*', '')]
    def line_from(self, w0, tol=6):
        return [w[2] for w in sorted((w for w in self.words if abs(w[1] - w0[1]) < tol and w[0] >= w0[0] - 0.5), key=lambda w: w[0])]
    def labels(self, lab, xmax=900):   # words equal to a label in the left/table area, top to bottom
        return sorted((w for w in self.words if w[2] == lab and w[0] < xmax), key=lambda w: w[1])
NPAGES = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', PDF], capture_output=True, text=True).stdout).group(1))
PAGES = [Page(n) for n in range(1, NPAGES + 1)]
def page(title):
    t = title.replace(' ', ''); hits = [p for p in PAGES if p.title.replace(' ', '') == t] or [p for p in PAGES if p.title.replace(' ', '').startswith(t)]
    assert len(hits) == 1, (title, [p.n for p in hits])
    return hits[0]

RES = collections.Counter(); FAILS = []
def ok(cond, pg, what):
    RES['checks'] += 1
    if not cond: FAILS.append(f'p{pg.n}: {what}')
def on_line(pg, seq):
    tgt = ''.join(N(str(t)).replace(' ', '').replace('*', '') for t in seq)
    for w0 in pg.words:
        if not tgt.startswith(w0[2]): continue
        o = 0
        for t in pg.line_from(w0):
            o += len(t)
            if o == len(tgt) and ''.join(pg.line_from(w0))[:o] == tgt: return True
            if o >= len(tgt): break
    return False
def on_line_from(pg, w0, seq):
    tgt = ''.join(N(str(t)).replace(' ', '').replace('*', '') for t in seq); o = 0; line = pg.line_from(w0)
    for t in line:
        o += len(t)
        if o >= len(tgt): return o == len(tgt) and ''.join(line)[:o] == tgt
    return False
def row(pg, seq): ok(on_line(pg, seq), pg, 'row not found: ' + ' '.join(map(str, seq)))
def claim(pg, frag): ok(N(re.sub(r'\s', '', frag)) in pg.flat, pg, f'claim not in text: {frag}')
def claim_set(pg, pre, ids, post):   # a tie group: names in any order between pre and post
    m = re.search(re.escape(N(pre)) + '(.*?)' + re.escape(N(post)), pg.flat)
    ok(m is not None and sorted(m.group(1).split('、')) == sorted(short(i) for i in ids), pg, f'tie group {pre}…{post}: expected {jn(ids)}, got {m and m.group(1)}')
def nrows(pg): return sum(1 for w in pg.words if re.fullmatch(r'\d+\.', w[2]) and w[0] < 900)
def rank_list(pg, disp, high):
    rk = comp_rank(disp, high)
    for i in IDS: row(pg, [f'{rk[i]}.', short(i), disp[i]])

# ------------------------------------------------------------------ raw tables
SCH = [dict(zip(['id', 'date', 'md', 'h', 'a', 'av', 'res', 'ih', 'ia'], r)) for r in A['L6']['schedule']]
M = [dict(zip(['id', 'date', 'md', 'h', 'a', 'gh', 'ga', 'score'], r)) for r in A['L6']['matches']]
T1 = {int(r[0]): dict(zip(A['L1']['T_cols'], r)) for r in A['L1']['T']}
SU = {int(r[0]): dict(zip(A['L2']['su_cols'], r)) for r in A['L2']['su']}
SC = {int(r[0]): dict(zip(A['L2']['sc_cols'], r)) for r in A['L2']['sc']}
SP = {int(r[0]): dict(zip(A['L2']['sp_cols'], r)) for r in A['L2']['sp']}
PH = {int(r[0]): r[1:] for r in A['L1']['phase']}
P9 = {int(r[0]): dict(zip(A['L9']['cols'], r)) for r in A['L9']['rows']}
PK = [dict(zip(C['pens']['cols'], r)) for r in C['pens']['rows']]
RC = [dict(zip(A['reds']['cols'], r)) for r in A['reds']['rows']]
L8 = DP['L8']; MR = [dict(zip(L8['match_cols'], r)) for r in L8['matches']]
FT = {int(k): v for k, v in FL['team'].items()}
NM = len(M); assert NM == 162 and len(SCH) == 240 and sum(r['av'] for r in SCH) == NM
assert {r['id'] for r in M} == {r['id'] for r in SCH if r['av']}

# sample sizes and results straight from the match list
P = {i: sum(i in (m['h'], m['a']) for m in M) for i in IDS}
pts = collections.Counter(); gf = collections.Counter(); ga = collections.Counter()
for m in M:
    h, a, x, y = m['h'], m['a'], int(m['gh']), int(m['ga'])
    gf[h] += x; ga[h] += y; gf[a] += y; ga[a] += x
    pts[h] += 3 if x > y else 1 if x == y else 0; pts[a] += 3 if y > x else 1 if x == y else 0
for i in IDS:   # Impect's own aggregates must agree with the match list
    ok(P[i] == T1[i]['P'] == SU[i]['matches'] == SC[i]['matches'] == PH[i][-1] == L8['recv'][str(i)]['matches'], PAGES[0], f'matches agree {i}')
    ok(pts[i] == T1[i]['pts_raw'] and gf[i] == T1[i]['GF'] and ga[i] == T1[i]['GA'], PAGES[0], f'results agree {i}')
G = sum(int(m['gh']) + int(m['ga']) for m in M)
PKG = sum(r['result'] == 'SUCCESS' for r in PK)
nil = sum(m['gh'] + m['ga'] == 0 for m in M)

# ================================================================== cover
pg = PAGES[0]
for s in ['162/240', f(G / NM, 2), pct(sum(m['gh'] > m['ga'] for m in M) / NM), f(sum(T1[i]['SHOT_XG'] for i in IDS) / NM, 2)]: claim(pg, s)
ok(NPAGES == 40, pg, 'page count')

# ================================================================== sample
pg = page('数据样本')
claim(pg, f'数据样本：{NM}/240场')
S = {}
for i in IDS:
    al = [r for r in SCH if i in (r['h'], r['a'])]; sm = [r for r in al if r['av']]
    oi = lambda r: r['ia'] if r['h'] == i else r['ih']
    known = [oi(r) for r in al if oi(r) is not None and not math.isnan(oi(r))]
    ok(len(al) == 30, pg, f'30 fixtures {i}')
    S[i] = dict(n=len(sm), nh=sum(r['h'] == i for r in sm), na=sum(r['a'] == i for r in sm), s=sum(oi(r) for r in sm) / len(sm), a=sum(known) / len(known), nk=len(known))
    ok(S[i]['n'] == P[i], pg, f'sample size {i}')
    row(pg, [full(i), P[i], S[i]['nh'], S[i]['na'], 30 - P[i], f(S[i]['s'], 3), f(S[i]['a'], 3), sg(dd(S[i]['s'], S[i]['a'], 3), 3)])
ok([i for i in IDS if S[i]['nk'] != 30] == [17834] and S[17834]['nk'] == 29, pg, 'only Dingnan has a fixture without opponent ISR')
claim(pg, '定南的赛程平均按29场计算')
mdn = collections.Counter(r['md'] for r in SCH if r['av'])
lo, hi = min(mdn.values()), max(mdn.values())
claim(pg, f'{NM}场的完整数据，{240 - NM}场暂无数据')
claim(pg, f'每轮样本{lo}–{hi}场（第{"、".join(str(k + 1) for k in sorted(mdn) if mdn[k] == lo)}轮最少，第{"、".join(str(k + 1) for k in sorted(mdn) if mdn[k] == hi)}轮最多）')
ok(len(mdn) == 30, pg, 'all 30 matchdays have sample matches')
mx = max(IDS, key=lambda i: P[i]); mn = min(IDS, key=lambda i: P[i])
claim(pg, f'各队样本{P[mn]}–{P[mx]}场（满额30场）。最多：{short(mx)}（{P[mx]}场）；最少：{short(mn)}（{P[mn]}场，主场{S[mn]["nh"]}、客场{S[mn]["na"]}）')
dif = {i: f(dd(S[i]['s'], S[i]['a'], 3), 3) for i in IDS}
t, b = leaders(dif), leaders(dif, False)
claim(pg, f'最高{jn(t)}（{sg(float(dif[t[0]]), 3)}），最低{jn(b)}（{sg(float(dif[b[0]]), 3)}）')

# ================================================================== xPts
pg = page('场均积分、预期积分')
for i in IDS: row(pg, [short(i), P[i], f(pts[i] / P[i], 2), f(T1[i]['xPts'] / P[i], 2)])
diffs = sorted((dd(pts[i] / P[i], T1[i]['xPts'] / P[i]) for i in IDS), reverse=True)
got = [l.strip().replace('−', '-') for l in pg.raw.split('\n') if re.fullmatch(r'[+−]\d+\.\d\d|0\.00', l.strip())]
ok(got == [sg(x, 2).replace('−', '-') for x in diffs], pg, f'difference column (sorted) {got}')
xg = {i: f(T1[i]['SHOT_XG'] / P[i], 2) for i in IDS}; xga = {i: f(T1[i]['A_SHOT_XG'] / P[i], 2) for i in IDS}
t = leaders(xg); claim(pg, f'{jn(t)}场均射门xG最高（{xg[t[0]]}）')
t = leaders(xga, False); claim(pg, f'{jn(t)}场均被xG最低（{xga[t[0]]}）')
t = leaders(xga); claim(pg, f'{jn(t)}最高（{xga[t[0]]}）')

# ================================================================== numbers
pg = page('样本比赛数据总览')
hw = sum(m['gh'] > m['ga'] for m in M); dr = sum(m['gh'] == m['ga'] for m in M); aw = NM - hw - dr
hg = sum(int(m['gh']) for m in M); ag = G - hg
og = sum(T1[i]['OWNGOALS'] for i in IDS); ok(og == sum(T1[i]['A_OWNGOALS'] for i in IDS), pg, 'own goals symmetric')
btts = sum(m['gh'] > 0 and m['ga'] > 0 for m in M); o25 = sum(m['gh'] + m['ga'] >= 3 for m in M)
claim(pg, f'样本{NM}场中，主胜{hw}场（{pct(hw / NM)}），平局{dr}场（{pct(dr / NM)}），客胜{aw}场（{pct(aw / NM)}）')
claim(pg, f'共{G}球，场均{f(G / NM, 2)}球：主队{hg}球，客队{ag}球。乌龙球{round(og)}个，点球进球{PKG}个')
sc = collections.Counter(f'{int(m["gh"])}–{int(m["ga"])}' for m in M); top = sc.most_common()
claim(pg, f'最常见比分为{top[0][0]}（{top[0][1]}场）。双方均有进球{btts}场（{pct(btts / NM)}），总进球3个及以上{o25}场，0–0{nil}场')
cut = top[9][1]
for k, v in top:
    if v > cut: row(pg, [k, v])
ok(sum(1 for w in pg.words if re.fullmatch(r'\d+–\d+', w[2]) and w[0] < 900) == 10, pg, 'ten scorelines listed')
ok(sum(v > cut for k, v in top) < 10 <= sum(v >= cut for k, v in top), pg, 'scoreline cut-off')
claim(pg, f'{f(sum(T1[i]["SHOT_XG"] for i in IDS), 1)}场均{f(sum(T1[i]["SHOT_XG"] for i in IDS) / NM, 2)}')
claim(pg, f'双方均进球{btts}{pct(btts / NM)}'); claim(pg, f'3球及以上{o25}{pct(o25 / NM)}')
ok(hw == A['L1']['league']['home_W'] and G == A['L1']['league']['goals'], pg, 'league block agrees')

# ================================================================== ISR
pg = page('Impect 球队实力评级')
d0, d1 = L8['isr_dates']
i0 = {i: L8['isr'][d0].get(str(i)) for i in IDS}; i1 = {i: L8['isr'][d1][str(i)] for i in IDS}
d0s = {i: f(v, 2) for i, v in i0.items() if v is not None}; d1s = {i: f(v, 2) for i, v in i1.items()}
r0 = comp_rank(d0s); r1 = comp_rank(d1s)
for i in IDS:
    if i0[i] is None: row(pg, [short(i), '–', d1s[i], f'({r1[i]})', '–'])
    else: row(pg, [short(i), d0s[i], f'({r0[i]})', d1s[i], f'({r1[i]})', sg(dd(i1[i], i0[i]), 2)])
ok([i for i in IDS if i0[i] is None] == [17821], pg, 'only Guangxi lacks a pre-season ISR')
claim(pg, '广西在3月13日尚无Impect评级')
claim(pg, f'{int(d0[5:7])}月{int(d0[8:])}日（赛季前）与{int(d1[5:7])}月{int(d1[8:])}日（末轮后）')
t = leaders(d1s); claim(pg, f'末轮后ISR最高：{jn(t)}（{d1s[t[0]]}）')
t0 = leaders(d0s); claim(pg, f'赛季前最高为{jn(t0)}（{d0s[t0[0]]}）')
ch = {i: f(dd(i1[i], i0[i]), 2) for i in IDS if i0[i] is not None}
claim(pg, f'有赛季前评级的{len(ch)}队中，{sum(float(v) > 0 for v in ch.values())}队上升，{sum(float(v) < 0 for v in ch.values())}队下降')
t = leaders(ch); claim(pg, f'升幅最大：{jn(t)}（{sg(float(ch[t[0]]), 2)}）')
b = leaders(ch, False); claim(pg, f'降幅最大：{jn(b)}（{sg(float(ch[b[0]]), 2)}）')

# ================================================================== opponent level
pg = page('对阵不同水平对手')
ok(len(MR) == 2 * NM and {r['matchId'] for r in MR} == {m['id'] for m in M}, pg, 'opponent-level rows cover the sample')
MI = {m['id']: m for m in M}
for r in MR:   # goals in the opponent-level rows must match the match list
    m = MI[r['matchId']]; h = r['squadId'] == m['h']
    ok((r['goalsTeam'], r['goalsOpponent']) == ((m['gh'], m['ga']) if h else (m['ga'], m['gh'])), pg, f'opp-level goals {r["matchId"]}')
band = collections.Counter(r['opponentLevel'] for r in MR)
claim(pg, f'最强档{band["TOP"]}、较强档{band["HIGH"]}、中游档{band["AVERAGE"]}、较弱档{band["BOTTOM"]}')
PPM = {}
for i in IDS:
    seq = [full(i)]
    for L in ('TOP', 'HIGH', 'AVERAGE', 'BOTTOM'):
        rr = [r for r in MR if r['squadId'] == i and r['opponentLevel'] == L]
        if not rr: seq += ['0', '–', '–']; continue
        p_ = sum(3 if r['goalsTeam'] > r['goalsOpponent'] else 1 if r['goalsTeam'] == r['goalsOpponent'] else 0 for r in rr)
        PPM[(i, L)] = (f(p_ / len(rr), 2), len(rr))
        seq += [len(rr), f(p_ / len(rr), 2), sg(sum(r['xgT'] - r['xgO'] for r in rr) / len(rr), 2)]
    row(pg, seq)
for L in ('TOP', 'BOTTOM'):
    el = {i: PPM[(i, L)][0] for i in IDS if (i, L) in PPM and PPM[(i, L)][1] >= 4}
    t = leaders(el); b = leaders(el, False)
    claim(pg, f'至少4场的{len(el)}队中')
    claim(pg, '：' + '、'.join(f'{short(i)}（{el[i]}，{PPM[(i, L)][1]}场）' for i in t) + '。最低：' + '、'.join(f'{short(i)}（{el[i]}，{PPM[(i, L)][1]}场）' for i in b))

# ================================================================== style
pg = page('比赛风格')
STY = {int(r[0]): r for r in A['style']}
for i in IDS:
    ok(int(STY[i][1]) == P[i], pg, f'style matches {i}')
    row(pg, [full(i)] + [f(v * 100, 0) for v in STY[i][2:]])
for k, lab in enumerate(['控球主导', '重金属足球', '积极逼抢压迫', '直接与高空球', '安全第一', '防守反击']):
    d = {i: f(STY[i][2 + k] * 100, 0) for i in IDS}; t = leaders(d); claim(pg, f'{lab}：{jn(t)}（{d[t[0]]}）')

# ================================================================== formations
pg = page('首发阵型')
FF = {int(k): v for k, v in A['L1']['form_full'].items()}
lab = lambda k: k.replace(' (flat)', '（平行）')
fl = collections.Counter()
for i in IDS:
    ok(sum(FF[i].values()) == P[i], pg, f'one starting formation per sample match {i}'); fl.update(FF[i])
    ff = sorted(FF[i].items(), key=lambda kv: -kv[1])
    if len(ff) > 3 and ff[2][1] == ff[3][1]:   # tie for third: only the untied ones, plus a note
        shown = [kv for kv in ff if kv[1] > ff[2][1]]; tail = ['另', sum(v == ff[2][1] for k, v in ff), '种各', ff[2][1], '场']
    else: shown = ff[:3]; tail = []
    for k, v in shown: ok(on_line(pg, [short(i)]) and any(on_line(pg, [short(i)] + [x for kv in perm for x in (lab(kv[0]), kv[1])] + tail)
                          for perm in [shown, sorted(shown, key=lambda kv: (-kv[1], kv[0]))]), pg, f'formations {short(i)} {shown} {tail}')
ok(dict(fl) == A['L1']['form_league'] and sum(fl.values()) == 2 * NM, pg, 'league formation totals')
for k, v in fl.most_common(): row(pg, [lab(k), v, f'({pct(v / (2 * NM))})'])
b5 = sum(v for k, v in fl.items() if k.startswith('5'))
claim(pg, f'五后卫阵型共首发{b5}次（{pct(b5 / (2 * NM))}）')
all5 = [i for i in IDS if all(k.startswith('5') for k in FF[i])]; all4 = [i for i in IDS if all(k.startswith('4') for k in FF[i])]
claim(pg, ('没有球队在样本中全部以五后卫首发' if not all5 else '全部以五后卫首发的球队：' + jn(all5)) + '；' + ('全部以四后卫首发的球队：' + jn(all4) if all4 else ''))
st = {i: max(FF[i].values()) / P[i] for i in IDS}; t = [i for i in IDS if st[i] == max(st.values())]
claim(pg, f'{jn(t)}（{max(FF[t[0]].values())}/{P[t[0]]}场）最常用首发阵型占样本场次的比例最高（{pct(st[t[0]])}）')

# ================================================================== possession / field tilt / passing
pg = page('控球与场地控制')
for col, d in (('RATIO_BALL_POSSESSION', 0), ('FIELD_TILT', 0), ('RATIO_PASSING_ACCURACY', 1)):
    rank_list(pg, {i: pct(SC[i][col], d) for i in IDS}, True)

# ================================================================== phase shares
pg = page('比赛阶段分布')
for i in IDS:
    v = PH[i]; ok(abs(sum(v[:6]) - 1) < 1e-3, pg, f'phase shares sum to 1 {i}')
    row(pg, [short(i)] + [pct(x, 1) for x in (v[0], v[1], v[3], v[2], v[4], v[5])])
o = sorted(IDS, key=lambda i: -PH[i][0])
ys = [pg.labels(short(i).replace('*', ''))[0][1] for i in IDS]
got = [i for _, i in sorted(zip(ys, IDS))]
ok([pct(PH[i][0], 1) for i in got] == [pct(PH[i][0], 1) for i in o], pg, 'phase rows sorted by own in-possession share')

# ================================================================== progression
pg = page('推进：越过对手人数')
for i in IDS: row(pg, [short(i), f(SU[i]['BYPASSED_OPPONENTS'], 1)])
rank_list(pg, {i: f(SU[i]['BYPASSED_DEFENDERS'], 1) for i in IDS}, True)
acts = ['LOW_PASS', 'CHIPPED_PASS', 'DIAGONAL_PASS', 'DRIBBLE', 'HIGH_CROSS', 'LOW_CROSS', 'SHORT_AERIAL_PASS', 'HEADER']
lp = {}
for i in IDS:
    a = {k: SU[i][f'BYPASSED_OPPONENTS_BY_ACTION_{k}'] for k in acts}
    ok(max(a, key=a.get) == 'LOW_PASS' and a['LOW_PASS'] > SU[i]['BYPASSED_OPPONENTS'] - sum(a.values()), pg, f'low pass largest {i}')
    lp[i] = pct(a['LOW_PASS'] / SU[i]['BYPASSED_OPPONENTS'])
claim(pg, f'从{jn(leaders(lp, False))}的{lp[leaders(lp, False)[0]]}到{jn(leaders(lp))}的{lp[leaders(lp)[0]]}')
dr_ = {i: f(SU[i]['BYPASSED_OPPONENTS_BY_ACTION_DRIBBLE'], 1) for i in IDS}; t = leaders(dr_)
claim(pg, f'带球越过最多：{jn(t)}（场均{dr_[t[0]]}）')

# ================================================================== phase xG stacks (for and against)
PHS = ['IN_POSSESSION', 'ATTACKING_TRANSITION', 'SET_PIECE', 'SECOND_BALL']
def stack(pg, pre, tot):
    order = sorted(IDS, key=lambda i: (-1 if pre == '' else 1) * T1[i][tot] / P[i])
    for i in IDS:
        parts = [f(T1[i][f'{pre}SHOT_XG_AT_PHASE_{k}'] / P[i], 2) for k in PHS]
        ok(abs(sum(T1[i][f'{pre}SHOT_XG_AT_PHASE_{k}'] for k in PHS) - T1[i][tot]) < 1e-2, pg, f'phases sum to total {i}')
        w0 = pg.labels(short(i).replace('*', ''))[0]; ln = []
        for t in pg.line_from(w0)[1:]:
            if not re.fullmatch(r'\d+\.\d\d', t): break
            ln.append(t)
        good = bool(ln) and ln[-1] == f(T1[i][tot] / P[i], 2)
        if good:   # segments too narrow for a label are left blank: displayed labels must be an in-order subsequence
            it = iter(parts); good = all(any(x == y for y in it) for x in ln[:-1])
        ok(good, pg, f'stack row {short(i)} {parts} total {f(T1[i][tot] / P[i], 2)} got {ln}')
    ys = [pg.labels(short(i).replace('*', ''))[0][1] for i in IDS]
    got = [i for _, i in sorted(zip(ys, IDS))]
    ok([f(T1[i][tot] / P[i], 2) for i in got] == [f(T1[i][tot] / P[i], 2) for i in order], pg, 'stack sort order')
stack(page('进攻：各阶段xG'), '', 'SHOT_XG')
stack(page('防守：各阶段被xG'), 'A_', 'A_SHOT_XG')
pg = page('进攻：各阶段xG'); tx = sum(T1[i]['SHOT_XG'] for i in IDS)
claim(pg, '阵地进攻' + pct(sum(T1[i]['SHOT_XG_AT_PHASE_IN_POSSESSION'] for i in IDS) / tx) + '、进攻转换' + pct(sum(T1[i]['SHOT_XG_AT_PHASE_ATTACKING_TRANSITION'] for i in IDS) / tx))

# ================================================================== finishing (non-penalty, per match)
pg = page('非点球射门')
FIN = {}
for i in IDS:
    q = P9[i]; a = [r for r in PK if r['squadId'] == i]; b = [r for r in PK if r['opponentSquadId'] == i]
    ok(q['matches'] == P[i], pg, f'L9 matches {i}')
    v = dict(g=q['GOALS'] - sum(r['result'] == 'SUCCESS' for r in a), xg=q['SHOT_XG'] - sum(r['SHOT_XG'] for r in a), ps=q['POSTSHOT_XG'] - sum(r['POSTSHOT_XG'] or 0 for r in a),
             ga=q['O_GOALS'] - sum(r['result'] == 'SUCCESS' for r in b), xga=q['O_SHOT_XG'] - sum(r['SHOT_XG'] for r in b), psa=q['O_POSTSHOT_XG'] - sum(r['POSTSHOT_XG'] or 0 for r in b))
    FIN[i] = v; v = {k: x / P[i] for k, x in v.items()}
    row(pg, [short(i), P[i], f(v['g'], 2), f(v['xg'], 2), f(v['ps'], 2), sg(dd(v['ps'], v['xg']), 2), sg(dd(v['g'], v['ps']), 2), f(v['ga'], 2), f(v['xga'], 2), f(v['psa'], 2), sg(dd(v['psa'], v['ga']), 2)])
claim(pg, f'射门xG{f(sum(FIN[i]["xg"] for i in IDS), 1)}，射正后xG{f(sum(FIN[i]["ps"] for i in IDS), 1)}，进球{round(sum(FIN[i]["g"] for i in IDS))}')
ok(round(sum(FIN[i]['g'] for i in IDS)) == G - PKG - round(og), pg, 'non-pen goals = goals - pens - own goals')
claim(pg, f'共{len(PK)}次，罚进{PKG}个，射门xG{f(sum(r["SHOT_XG"] for r in PK), 1)}，射正后xG{f(sum(r["POSTSHOT_XG"] or 0 for r in PK), 1)}')
sv = {i: f(dd(FIN[i]['psa'] / P[i], FIN[i]['ga'] / P[i]), 2) for i in IDS}
claim(pg, f'最高{jn(leaders(sv))}（{sg(float(sv[leaders(sv)[0]]), 2)}），最低{jn(leaders(sv, False))}（{sg(float(sv[leaders(sv, False)[0]]), 2)}）。16队中{sum(float(x) > 0 for x in sv.values())}队为正')
ps = {i: f(dd(FIN[i]['ps'] / P[i], FIN[i]['xg'] / P[i]), 2) for i in IDS}
claim(pg, f'射正后xG高出射门xG最多：{jn(leaders(ps))}（{sg(float(ps[leaders(ps)[0]]), 2)}）；低于最多：{jn(leaders(ps, False))}（{sg(float(ps[leaders(ps, False)[0]]), 2)}）')

# ================================================================== defence pages (lists)
pg = page('对手的推进')
rank_list(pg, {i: f(SU[i]['SUFFERED_BYPASSED_OPPONENTS'], 1) for i in IDS}, False)
rank_list(pg, {i: f(SU[i]['SUFFERED_BYPASSED_DEFENDERS'], 1) for i in IDS}, False)
pg = page('压迫')
rank_list(pg, {i: f(SU[i]['NUMBER_OF_PRESSES'], 1) for i in IDS}, True)
pp = {i: f(SC[i]['PPDA'], 2) for i in IDS}; claim(pg, f'PPDA最低：{jn(leaders(pp, False))}（{pp[leaders(pp, False)[0]]}）'); claim(pg, f'最高：{jn(leaders(pp))}（{pp[leaders(pp)[0]]}）')
ph = {i: f(SC[i]['MEAN_PRESSURE_HEIGHT'], 1) for i in IDS}; claim(pg, f'{jn(leaders(ph))}平均压迫位置最高（距本方球门{ph[leaders(ph)[0]]}米）'); claim(pg, f'最低：{jn(leaders(ph, False))}（{ph[leaders(ph, False)[0]]}米）')
pg = page('抢断与丢失球权')
for i in IDS: row(pg, [short(i), f(SU[i]['BALL_WIN_REMOVED_OPPONENTS'], 1)])
rank_list(pg, {i: f(SU[i]['CRITICAL_BALL_LOSS_NUMBER'], 1) for i in IDS}, False)
ft = {i: f(SU[i]['BALL_WIN_REMOVED_OPPONENTS_IN_PITCH_POSITION_FINAL_THIRD'], 1) for i in IDS}; t = leaders(ft)
claim(pg, f'在进攻三区，{jn(t)}抢断越过对手人数最多（场均{ft[t[0]]}）')

# ================================================================== set pieces
pg = page('各队定位球')
for i in IDS:
    t = T1[i]
    row(pg, [full(i), P[i], f(t['GOALS_AT_PHASE_SET_PIECE'] / P[i], 2), f(t['SHOT_XG_AT_PHASE_SET_PIECE'] / P[i], 2), f(t['A_GOALS_AT_PHASE_SET_PIECE'] / P[i], 2), f(t['A_SHOT_XG_AT_PHASE_SET_PIECE'] / P[i], 2),
             SP[i]['att_CORNER_n'], SP[i]['att_CORNER_g'], SP[i]['att_FREE_KICK_g'], SP[i]['att_THROW_IN_g']])
spg = sum(T1[i]['GOALS_AT_PHASE_SET_PIECE'] for i in IDS)
claim(pg, f'样本中定位球阶段共产生{round(spg)}球（占全部进球{pct(spg / G)}），对应{f(sum(T1[i]["SHOT_XG_AT_PHASE_SET_PIECE"] for i in IDS), 1)}xG')
ga_ = {i: f(T1[i]['A_GOALS_AT_PHASE_SET_PIECE'] / P[i], 2) for i in IDS}
claim(pg, f'场均定位球失球最少：{jn(leaders(ga_, False))}（{ga_[leaders(ga_, False)[0]]}）。最多：{jn(leaders(ga_))}（{ga_[leaders(ga_)[0]]}）')
xa_ = {i: f(T1[i]['A_SHOT_XG_AT_PHASE_SET_PIECE'] / P[i], 2) for i in IDS}; b = leaders(xa_, False)
claim_set(pg, '场均定位球被xG最低：', b, f'（{"各" if len(b) > 1 else ""}{xa_[b[0]]}）')

# ================================================================== corners / penalties / headers
pg = page('角球、点球与头球')
for i in IDS:
    t = T1[i]
    ok(round(t['GOALS_BY_ACTION_PENALTY_KICK']) == sum(r['squadId'] == i and r['result'] == 'SUCCESS' for r in PK), pg, f'pen goals agree {i}')
    row(pg, [short(i), P[i], f(t['GOALS_BY_ACTION_PENALTY_KICK'], 0), f(t['SHOT_XG_BY_ACTION_PENALTY_KICK'], 1), f(t['GOALS_BY_ACTION_HEADER'], 0), f(t['SHOT_XG_BY_ACTION_HEADER'], 1),
             f(t['GOALS_BY_ACTION_LONG_RANGE_SHOT'], 0), f(t['SHOT_XG_BY_ACTION_LONG_RANGE_SHOT'], 1)])
CT = A['L2']['corner_types']
ok(sum(r[1] for r in CT) == A['L2']['lg_sp']['CORNER'][0], pg, 'corner types sum to corners')
for r in CT: row(pg, [r[1], f(r[3], 0), f(r[2], 1), f(r[2] / r[1] * 100, 1)])
claim(pg, f'（{A["L2"]["lg_sp"]["CORNER"][0]}个角球）')
claim(pg, f'角球类型细分合计{round(sum(r[3] for r in CT))}球、{f(sum(r[2] for r in CT), 1)}xG；角球序列合计为{A["L2"]["lg_sp"]["CORNER"][1]}球、{f(A["L2"]["lg_sp"]["CORNER"][2], 1)}xG')
claim(pg, f'样本中共判罚点球{len(PK)}次，罚进{PKG}个，罚失{len(PK) - PKG}个；点球射门xG合计{f(sum(r["SHOT_XG"] for r in PK), 1)}')
hg_ = sum(T1[i]['GOALS_BY_ACTION_HEADER'] for i in IDS); lr = sum(T1[i]['GOALS_BY_ACTION_LONG_RANGE_SHOT'] for i in IDS)
claim(pg, f'头球进球{round(hg_)}个（{f(sum(T1[i]["SHOT_XG_BY_ACTION_HEADER"] for i in IDS), 1)}xG），远射进球{round(lr)}个（{f(sum(T1[i]["SHOT_XG_BY_ACTION_LONG_RANGE_SHOT"] for i in IDS), 1)}xG），分别占样本进球的{pct(hg_ / G)}和{pct(lr / G)}')

# ================================================================== goal timing
pg = page('进球时间分布')
bins = [0] * 6
for i in IDS:
    t = FT[i]; ok(sum(t['for']) == gf[i] and sum(t['against']) == ga[i], pg, f'timing bins = GF/GA {i}')
    bins = [x + y for x, y in zip(bins, t['for'])]
    row(pg, [short(i), P[i]] + t['for'] + t['against'])
ok(bins == FL['lg_bins'] and sum(bins) == G, pg, 'league bins = sum of club bins = goals')
claim(pg, f'样本中第76分钟后进球{bins[5]}个（{pct(bins[5] / G)}），为各时段最多；前15分钟进球{bins[0]}个。补时阶段进球{FL["lg_stop"]}个')
ok(bins[5] == max(bins), pg, 'last bin is the largest')
lf = {i: pct(FT[i]['for'][5] / gf[i]) for i in IDS if gf[i] >= 15}; o = sorted(lf, key=lambda i: -float(lf[i][:-1]))
ok(float(lf[o[1]][:-1]) > float(lf[o[2]][:-1]) and float(lf[o[0]][:-1]) > float(lf[o[1]][:-1]), pg, 'late-goal leaders unique')
claim(pg, f'进球比例最高：{short(o[0])}（{lf[o[0]]}），其次{short(o[1])}（{lf[o[1]]}）')
la = {i: pct(FT[i]['against'][5] / ga[i]) for i in IDS if ga[i] >= 15}
claim(pg, f'失球占比最高：{jn(leaders(la))}（{la[leaders(la)[0]]}）；最低：{jn(leaders(la, False))}（{la[leaders(la, False)[0]]}）')

# ================================================================== game state
pg = page('比分状态')
rc = collections.Counter(r['squadId'] for r in RC)
for i in IDS:
    t = FT[i]; st = t['state']; tot = sum(v[0] for v in st.values())
    row(pg, [short(i), P[i]] + [pct(st[k][0] / tot) for k in ('Leading', 'Level', 'Trailing')] + [t['first'][0], t['first'][1], t['cb'][0], t['cb'][1], rc[i]])
ok(len(RC) == A['reds']['card_events'], pg, 'red-card events')
claim(pg, f'样本中共{len(RC)}次红牌罚下')
mxr = max(rc.values())
claim(pg, f'最多：{jn([i for i in IDS if rc[i] == mxr])}（{mxr}次）；{sum(rc[i] == 0 for i in IDS)}支球队在样本中没有红牌')
fg = FL['first_goal']; ok(fg['W'] + fg['D'] + fg['L'] == fg['matches_with_goal'] == NM - nil, pg, 'first-goal split covers matches with a goal')
claim(pg, f'在{fg["matches_with_goal"]}场有进球的样本比赛中，首开纪录一方赢{fg["W"]}场（{pct(fg["W"] / fg["matches_with_goal"])}），平{fg["D"]}场，负{fg["L"]}场')
cb = {i: f(FT[i]['cb'][1] / FT[i]['cb'][0], 2) for i in IDS if FT[i]['cb'][0] >= 5}; o = sorted(cb, key=lambda i: -float(cb[i]))
claim(pg, f'{short(o[0])}在曾落后比赛中的场均积分最高（{cb[o[0]]}，{FT[o[0]]["cb"][0]}场共{FT[o[0]]["cb"][1]}分）；其次为{short(o[1])}（{cb[o[1]]}）')
ok(float(cb[o[0]]) > float(cb[o[1]]) > float(cb[o[2]]), pg, 'trailed-points leader and runner-up unique')

# ================================================================== ranking tables (rank row + value row per club)
nred = {i: rc[i] / P[i] for i in IDS}
for i in IDS:   # dismissals = straight reds + second yellows (Impect books a second-yellow dismissal as SECOND_YELLOW_CARD)
    ok(rc[i] == round((SU[i]['RED_CARD'] + SU[i]['SECOND_YELLOW_CARD']) * P[i]), PAGES[0], f'dismissals = RED_CARD + SECOND_YELLOW_CARD {i}')
RECV = lambda i, side, k: L8['recv'][str(i)][side][f'BYPASSED_OPPONENTS_RECEIVING_BY_ACTION_AVAILABILITY_{k}']
RKC = {
 'Impect 排名：进攻': [(lambda i: gf[i] / P[i], 1, 2), (lambda i: T1[i]['SHOT_XG'] / P[i], 1, 2), (lambda i: T1[i]['PACKING_XG'] / P[i], 1, 2), (lambda i: T1[i]['SHOT_AT_GOAL_NUMBER'] / P[i], 1, 1),
                     (lambda i: SU[i]['SHOT_ASSISTS'], 1, 1), (lambda i: SU[i]['EXPECTED_GOAL_ASSISTS'], 1, 2), (lambda i: SU[i]['BYPASSED_OPPONENTS'], 1, 1), (lambda i: SU[i]['BYPASSED_DEFENDERS'], 1, 1), (lambda i: SC[i]['PXT_POSITIVE'], 1, 2)],
 'Impect 排名：推进效率与威胁来源': [(lambda i: SC[i]['RATIO_BYPASSED_OPPONENTS'], 1, 2), (lambda i: SC[i]['RATIO_REVERSE_PLAY'], 0, 2), (lambda i: SC[i]['RATIO_ADDED_OPPONENTS'], 0, 2),
                     (lambda i: SC[i]['RATIO_REMOVED_OPPONENTS'], 1, 2), (lambda i: SU[i]['PXT_PASS'], 1, 2), (lambda i: SU[i]['PXT_DRIBBLE'], 1, 2), (lambda i: SU[i]['PXT_SETPIECE'], 1, 2),
                     (lambda i: SC[i]['EXPECTED_POINTS_PACKING_XG'], 1, 2)],
 'Impect 排名：压迫细分': [(lambda i: SC[i]['MEAN_PRESSURE_HEIGHT'], 1, 1)] + [(lambda i, k=k: SC[i][k], 1, 'p1') for k in ('PRESSURE_DURING_OPP_BUILD_UP_PERCENT', 'PRESSURE_OPP_GK_PERCENT',
                     'OPP_OPENING_BALLS_PRESSED_PERCENT', 'FORCED_HIGH_PASSES_PERCENT', 'PRESSURE_OPP_BTL_AFTER_OPENING_BALL_PERCENT', 'HIGH_PRESSURE_IN_COUNTER_PRESS_PERCENT')]
                     + [(lambda i: SU[i]['NUMBER_OF_PRESSES_BUILD_UP'], 1, 1), (lambda i: SU[i]['NUMBER_OF_PRESSES_COUNTER_PRESS'], 1, 1)],
 'Impect 排名：防守': [(lambda i: ga[i] / P[i], 0, 2), (lambda i: T1[i]['A_SHOT_XG'] / P[i], 0, 2), (lambda i: T1[i]['A_PACKING_XG'] / P[i], 0, 2), (lambda i: T1[i]['A_SHOT_AT_GOAL_NUMBER'] / P[i], 0, 1),
                     (lambda i: SU[i]['SUFFERED_BYPASSED_OPPONENTS'], 0, 1), (lambda i: SU[i]['SUFFERED_BYPASSED_DEFENDERS'], 0, 1), (lambda i: SC[i]['PPDA'], 0, 2), (lambda i: SU[i]['BALL_WIN_REMOVED_OPPONENTS'], 1, 1), (lambda i: SU[i]['NUMBER_OF_PRESSES'], 1, 1)],
 'Impect 排名：对抗': [(lambda i: SC[i]['RATIO_DUELS'], 1, 'p'), (lambda i: SC[i]['RATIO_AERIAL_DUELS'], 1, 'p'), (lambda i: SC[i]['RATIO_GROUND_DUELS'], 1, 'p'), (lambda i: SC[i]['RATIO_SECOND_BALL_WINS'], 1, 'p'),
                     (lambda i: SU[i]['CRITICAL_BALL_LOSS_NUMBER'], 0, 1), (lambda i: SU[i]['SECOND_BALL_WIN'], 1, 1), (lambda i: SU[i]['NUMBER_OF_FOULS'], 0, 1), (lambda i: SU[i]['YELLOW_CARD'], 0, 2), (lambda i: nred[i], 0, 2)],
 'Impect 排名：接球区域': [(lambda i, k=k: RECV(i, 'own', k), 1, 1) for k in ('BTL', 'OUT_WIDE', 'FDR', 'IN_THE_BOX')] + [(lambda i, k=k: RECV(i, 'conceded', k), 0, 1) for k in ('BTL', 'OUT_WIDE', 'FDR', 'IN_THE_BOX')],
}
for title, cols in RKC.items():
    pg = page(title); disp = []; rks = []
    for fn, hi, d in cols:
        dv = {i: (pct(fn(i)) if d == 'p' else pct(fn(i), 1) if d == 'p1' else f(fn(i), d)) for i in IDS}; disp.append(dv); rks.append(comp_rank(dv, hi))
    for i in IDS:
        row(pg, [short(i)] + [r[i] for r in rks])
        row(pg, [d[i] for d in disp])
    # "前三名次数" sentence: every stated count must be right, and no unlisted club may have more top-3 places than a listed one
    cnt = {i: sum(r[i] <= 3 for r in rks) for i in IDS}
    sent = re.search(r'前三名次数(.*?)。', pg.flat).group(1); listed = {}
    for seg in sent.split(';'):
        m_ = re.match(r'(.+?)(?:在全部(\d+)项指标中均排名前三|在(\d+)项指标中有(\d+)项排名前三|(\d+)项)$', seg)
        ok(m_ is not None, pg, f'parse top-3 sentence {seg}')
        if not m_: continue
        k = int(m_.group(2) or m_.group(4) or m_.group(5))
        for nm in m_.group(1).split('、'): listed[nm] = k
    for nm, k in listed.items():
        i = next((i for i in IDS if N(short(i)) == nm), None); ok(i is not None and cnt[i] == k, pg, f'top-3 count {nm} {k} (computed {cnt.get(i)})')
    lo_ = min(listed.values()) if listed else 99
    for i in IDS:
        if N(short(i)) not in listed: ok(cnt[i] < lo_, pg, f'unlisted {short(i)} has {cnt[i]} top-3 places (listed minimum {lo_})')

# ================================================================== players
L4, L5 = DP['L4'], DP['L5']
P5 = {(int(r[0]), int(r[1])): dict(zip(L5['cols'], r)) for r in L5['rows']}
FPN = {(int(sq), int(r[0])): int(r[3]) for sq, rows in C['fp']['players'].items() for r in rows}
fp = lambda sq, pid: FPN.get((sq, pid), 0)
for sq, v in C['fp']['summary_gf_fp_shotgoals_owngoalsCommitted'].items():
    ok(v[0] == gf[int(sq)] and sum(r[3] for r in C['fp']['players'][sq]) == v[1], PAGES[0], f'fp summary {sq}')
ok(L4['floor'] == math.ceil(0.25 * max(P.values())) == 7, PAGES[0], 'player floor = ceil(25% of the most sample matches)')
def plist(title, key, n, tail):
    pg = page(title); rows = [dict(zip(L4[key + '_cols'], r)) for r in L4[key]]
    ok(all(r['share'] >= 7 - 1e-6 for r in rows), pg, f'{key}: all >= floor')
    sc_ = 'GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG' if key == 'GK' else 'IMPECT_SCORE_PACKING'
    rows.sort(key=lambda r: -r[sc_]); disp = {k: f(r[sc_], 2) for k, r in enumerate(rows)}; rk = comp_rank(disp)
    keep = [k for k in disp if rk[k] <= n]
    ok(len(rows) == L4['pool_' + key] or len(keep) < len(rows), pg, f'{key}: pool covers the list (no truncation at the cut-off)')
    for k in keep:
        r = rows[k]; row(pg, [f'{rk[k]}.', r['playerName']]); row(pg, tail(r))
        w0 = next((w for w in pg.words if w[2] == f'{rk[k]}.' and on_line_from(pg, w, [f'{rk[k]}.', r['playerName']])), None)
        ok(w0 is not None and any(w[2] == short(r['squadId']).replace('*', '') and abs(w[1] - w0[1]) < 10 for w in pg.words), pg, f'team beside {r["playerName"]}')
    nshown = nrows(pg)
    ok(nshown == len(keep), pg, f'{key}: {nshown} rows shown, expected {len(keep)}')
    return pg
G5 = lambda r: round(P5[(r['squadId'], r['playerId'])]['GOALS'])
core = lambda r: [f(r['share'], 1), f(r['IMPECT_SCORE_PACKING'], 2), f(r['OFFENSIVE_IMPECT_SCORE_PACKING'], 2), f(r['DEFENSIVE_IMPECT_SCORE_PACKING'], 2)]
pg = plist('Impect 综合评分', 'overall', 20, lambda r: core(r) + [G5(r), fp(r['squadId'], r['playerId']), f(P5[(r['squadId'], r['playerId'])]['SHOT_XG'], 1), f(P5[(r['squadId'], r['playerId'])]['EXPECTED_GOAL_ASSISTS'], 1)])
claim(pg, f'（样本{L4["pool_overall"]}人）')
plist('中卫', 'CB', 20, lambda r: core(r) + [pct(r['RATIO_PASSING_ACCURACY']), pct(r['RATIO_AERIAL_DUELS']), f(r['BYPASSED_OPPONENTS'], 1), f(r['BALL_WIN_REMOVED_OPPONENTS'], 1)])
plist('边后卫', 'FB', 20, lambda r: core(r) + [f(r['BYPASSED_OPPONENTS'], 1), f(r['EXPECTED_GOAL_ASSISTS'], 2), f(r['BALL_WIN_REMOVED_OPPONENTS'], 1), f(r['NUMBER_OF_PRESSES'], 1)])
plist('中场（后腰', 'CM', 20, lambda r: core(r) + [pct(r['RATIO_PASSING_ACCURACY']), f(r['BYPASSED_OPPONENTS'], 1), f(r['BALL_WIN_REMOVED_OPPONENTS'], 1), f(r['NUMBER_OF_PRESSES'], 1)])
plist('前腰与边锋', 'OM', 20, lambda r: core(r) + [f(r['SHOT_XG'], 2), f(r['EXPECTED_GOAL_ASSISTS'], 2), f(r['BYPASSED_DEFENDERS_RECEIVING'], 1), G5(r), fp(r['squadId'], r['playerId'])])
plist('中锋', 'ST', 10, lambda r: core(r) + [f(r['SHOT_XG'], 2), f(r['SHOT_AT_GOAL_NUMBER'], 2), f(r['BYPASSED_DEFENDERS_RECEIVING'], 1), pct(r['RATIO_AERIAL_DUELS']), G5(r), fp(r['squadId'], r['playerId'])])
pg = plist('门将', 'GK', 999, lambda r: [f(r['share'], 1), f(r['GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG'], 2), f(r['CONCEDED_GOALS'], 2), f(r['CONCEDED_POSTSHOT_XG'], 2), pct(r['GK_CAUGHT_AND_PUNCHED_HIGH_BALLS_PERCENT']),
                                           pct(r['GK_SUCCESSFUL_LAUNCHES_PERCENT']), pct(r['RATIO_PASSING_ACCURACY']), f(r['IMPECT_SCORE_PACKING'], 2)])
claim(pg, f'全部{len(L4["GK"])}名合格门将')

# per-90 goals and assists (players with >= floor full matches for one club in its sample)
pg = page('每90分钟进球与助攻')
el = [dict(sq=k[0], pid=k[1], g=round(v['GOALS']), pen=round(v['GOALS_BY_ACTION_PENALTY_KICK']), a=fp(*k), sh=v['share'], xg=v['SHOT_XG'], xa=v['EXPECTED_GOAL_ASSISTS'])
      for k, v in P5.items() if v['share'] >= 7 - 1e-9]
claim(pg, f'（{len(el)}人）')
for key in ('g', 'a'):
    cand = [p for p in el if p[key] > 0]; disp = {k: f(p[key] / p['sh'], 2) for k, p in enumerate(cand)}; rk = comp_rank(disp)
    for k, p in enumerate(cand):
        if rk[k] > 20: continue
        nums = [disp[k], p[key]] + ([f'({p["pen"]})'] if key == 'g' and p['pen'] else []) + [f(p['sh'], 1), f(p['xg'] if key == 'g' else p['xa'], 1)]
        hit = [w for w in pg.words if on_line_from(pg, w, nums) and any(t[2] == short(p['sq']).replace('*', '') and abs(t[1] - w[1]) < 10 and t[0] < w[0] for t in pg.words)]
        ok(bool(hit), pg, f'per-90 row not found: {short(p["sq"])} {nums}')
    RES[key] = sum(rk[k] <= 20 for k in disp)
nshown = nrows(pg)
ok(nshown == RES['g'] + RES['a'], pg, f'per-90 rows shown {nshown}, expected {RES["g"] + RES["a"]}')

# ================================================================== appendix / footers
pg = page('方法说明'); claim(pg, f'{NM}'); claim(pg, '25%')
pg = page('压迫与推进效率指标说明')
TITLES = [p.title.replace(' ', '') for p in PAGES]
claim(pg, f'第{TITLES.index("Impect排名：推进效率与威胁来源") + 1}页与第{TITLES.index("Impect排名：压迫细分") + 1}页各项指标的定义')
claim(pg, f'第{TITLES.index("场均积分、预期积分与xG") + 1}页的xPts基于射门xG')
for s in ('受压强度≥20%', '受压强度≥10%', '高强度压迫（≥50%）', '至少10名球员', '距球门35米内'): claim(pg, s)
for p in PAGES[2:]: ok(f'样本{NM}/240场' in p.flat and '*嘉定样本仅8场' in p.flat, p, 'footer')

print(f'checks {RES["checks"]}  failed {len(FAILS)}')
for x in FAILS[:100]: print('FAIL', x)
sys.exit(1 if FAILS else 0)
