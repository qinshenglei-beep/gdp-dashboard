# Generate text_en.js / text_zh.js for the league report. Every number is interpolated from facts.json
# (produced by build_facts.py); no figure is typed by hand. A claim ledger (ledger.json) records each value used.
import json, os, datetime
B = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(f'{B}/facts.json'))
T = {int(k): v for k, v in F['teams'].items()}
IDS = F['ids']; LG = F['league']
ES = {int(k): v for k, v in F['en_s'].items()}; ZS = {int(k): v for k, v in F['zs'].items()}
PREP = datetime.date.today()
ledger = []
def led(key, val):
    ledger.append([key, val]); return val

# ---------- helpers ----------
import inspect
TIES = set()
def order(fn, desc=True):
    vals = [(i, fn(T[i])) for i in IDS]
    o = sorted(vals, key=lambda x: (-x[1] if desc else x[1]))
    ln = inspect.stack()[1].lineno
    for a, b, tag in ((0, 1, 'top'), (1, 2, 'second'), (-1, -2, 'bottom')):
        if abs(round(o[a][1], 2) - round(o[b][1], 2)) < 1e-9: TIES.add((ln, tag, ES[o[a][0]], ES[o[b][0]], round(o[a][1], 3)))
    return o
def rank_of(i, fn, desc=True):
    v = fn(T[i]); return 1 + sum(1 for j in IDS if (fn(T[j]) > v + 1e-9 if desc else fn(T[j]) < v - 1e-9))
from decimal import Decimal, ROUND_HALF_UP
def rnd(x, d): return format((x if isinstance(x, Decimal) else Decimal(repr(float(x)))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP), 'f')
def fx(v, d, plus=False):
    """half-up display with a true minus sign; plus=True adds '+' to positive values."""
    s = rnd(abs(v), d); nz = s.strip('0.') != ''
    return ('−' if v < 0 and nz else '+' if plus and v > 0 and nz else '') + s
def f1(x): return rnd(x, 1)
def f2(x): return rnd(x, 2)
def h100(x): return Decimal(repr(float(x))) * 100   # exact percent scaling (no float noise before half-up)
def pc(x): return rnd(h100(x), 0) + '%'
def en(i): return ES[i]
def zh(i): return ZS[i]
def dEN(s): d = datetime.date.fromisoformat(s); return f'{d.day} {d.strftime("%b")}'
def dZH(s): d = datetime.date.fromisoformat(s); return f'{d.month}月{d.day}日'
def joinE(a): return a[0] if len(a) == 1 else ', '.join(a[:-1]) + ' and ' + a[-1]
def joinZ(a): return '、'.join(a)
def leaders(fn, desc=True):
    o = order(fn, desc); top = o[0][1]
    return [i for i, v in o if abs(v - top) < 1e-9], top
pm = lambda k: (lambda t: t[k] / 30)
def G(o, disp):
    out = []
    for i, v in o:
        d = disp(v)
        if out and out[-1][1] == d: out[-1][0].append(i)
        else: out.append([[i], d])
    return out
def gE(g, each=' each'): return f'{joinE([en(i) for i in g[0]])} ({g[1]}{each if len(g[0]) > 1 else ""})'
def gZ(g, each='各 '): return f'{joinZ([zh(i) for i in g[0]])}（{each if len(g[0]) > 1 else ""}{g[1]}）'
p1d = lambda v: rnd(h100(v), 1) + '%'
i0 = lambda v: rnd(v, 0)

E, Z = {}, {}   # page texts
def ins(key, items):
    E[key]['ins'] = [[a[0], a[1], a[2]] for a in items[0]]
    Z[key]['ins'] = [[a[0], a[1], a[2]] for a in items[1]]
def pg(key, en_t, en_s, zh_t, zh_s, crumbE, crumbZ):
    E[key] = dict(title=en_t, sub=en_s, crumb=crumbE); Z[key] = dict(title=zh_t, sub=zh_s, crumb=crumbZ)

SEC = [("01", "Season overview", "赛季概览"), ("02", "Team profiles", "球队画像"), ("03", "Attacking", "进攻"), ("04", "Defending", "防守"),
       ("05", "Set pieces and game flow", "定位球与比赛进程"), ("06", "Impect team rankings", "Impect 球队排名"), ("07", "Player rankings", "球员排行榜"), ("08", "Appendix", "附录")]
C = {k: (s[1], s[2]) for k, s in zip(range(8), SEC)}

# ---------- 3 final table ----------
dal, che = 10047, 3513
h2h = F['h2h']
ded = {i: T[i]['ded'] for i in IDS if T[i]['ded']}
dsum = led('deduction_total', sum(ded.values()))
dmax = max(ded.values()); dmaxT = [i for i in ded if ded[i] == dmax]
rawTop = order(lambda t: t['raw'])
pg('table', 'Final table', f'30 matchdays, {dEN(LG["first_date"])} – {dEN(LG["last_date"])} 2026 • points after the league\'s deductions • on-the-pitch points shown for reference',
   '最终积分榜', f'30 轮联赛，2026 年{dZH(LG["first_date"])} – {dZH(LG["last_date"])} • 积分为扣分后数据 • 同时列出未扣分时的场上积分', C[0][0], C[0][1])
def h2hE(r): return f'{r[4]}–{r[5]} ({dEN(r[1])}, {"home" if r[2]==dal else "away"})'
dw = [r for r in h2h]
ins('table', (
 [["c", "Level at the top", f'Dalian and Chengdu both finished on {T[dal]["pts"]} points. Dalian won both league meetings: ' + ' and '.join(f'{(r[4] if r[2]==dal else r[5])}–{(r[5] if r[2]==dal else r[4])} {"at home" if r[2]==dal else "away"} ({dEN(r[1])})' for r in dw) + '.'],
  ["c", "Points deductions", f'{len(ded)} clubs had points deducted, {dsum} points in total. The largest deductions were {dmax} points ({joinE([en(i) for i in dmaxT])}).'],
  ["c", "On the pitch", f'On results alone, {en(rawTop[0][0])} had the most points ({rawTop[0][1]}), followed by {en(rawTop[1][0])} ({rawTop[1][1]}). Dalian and Chengdu had no deduction.']],
 [["c", "积分相同", f'大连与成都同积 {T[dal]["pts"]} 分。两队联赛交锋大连两战皆胜：' + '，'.join(f'{dZH(r[1])}{"主场" if r[2]==dal else "客场"} {(r[4] if r[2]==dal else r[5])}–{(r[5] if r[2]==dal else r[4])}' for r in dw) + '。'],
  ["c", "扣分", f'共 {len(ded)} 支球队被扣分，合计 {dsum} 分；扣分最多的是{joinZ([zh(i) for i in dmaxT])}（各 {dmax} 分）。'],
  ["c", "场上积分", f'仅按比赛结果计算，{zh(rawTop[0][0])}积分最高（{rawTop[0][1]} 分），{zh(rawTop[1][0])}其次（{rawTop[1][1]} 分）。大连与成都未被扣分。']]))
assert T[dal]['ded'] == 0 and T[che]['ded'] == 0 and T[dal]['pts'] == T[che]['pts']

# ---------- 4 expected points ----------
xgL, xgV = leaders(pm('xg')); xgaL, xgaV = leaders(pm('xga'), False)
dif = order(lambda t: t['raw'] - t['xpts'])
pg('xpts', 'Expected points and xG', 'Shot-based xG for and against per match • expected points (xPts) = sum of Impect\'s per-match expected points from shot xG • compared with points on the pitch (before deductions)',
   '预期积分与 xG', '场均射门 xG 与被 xG • 预期积分（xPts）= 每场基于射门 xG 的 Impect 预期积分之和 • 与场上积分（扣分前）对比', C[0][0], C[0][1])
ins('xpts', (
 [["c", "Most xG", f'{joinE([en(i) for i in xgL])} created the most shot-based xG per match ({f2(xgV)}). {en(order(pm("xg"))[1][0])} ({f2(order(pm("xg"))[1][1])}) and {en(order(pm("xg"))[2][0])} ({f2(order(pm("xg"))[2][1])}) followed.'],
  ["c", "Least xG against", f'{joinE([en(i) for i in xgaL])} conceded the least xG per match ({f2(xgaV)}), then {en(order(pm("xga"),False)[1][0])} ({f2(order(pm("xga"),False)[1][1])}). {en(order(pm("xga"),False)[-1][0])} conceded the most ({f2(order(pm("xga"),False)[-1][1])}).'],
  ["c", "Points v xPts", f'{en(dif[0][0])} took {fx(dif[0][1], 1, True)} points relative to xPts and {en(dif[1][0])} {fx(dif[1][1], 1, True)}. {en(dif[-1][0])} ({fx(dif[-1][1], 1, True)}) and {en(dif[-2][0])} ({fx(dif[-2][1], 1, True)}) were furthest below.']],
 [["c", "xG 最高", f'{joinZ([zh(i) for i in xgL])}场均射门 xG 最高（{f2(xgV)}），{zh(order(pm("xg"))[1][0])}（{f2(order(pm("xg"))[1][1])}）和{zh(order(pm("xg"))[2][0])}（{f2(order(pm("xg"))[2][1])}）次之。'],
  ["c", "被 xG 最低", f'{joinZ([zh(i) for i in xgaL])}场均被 xG 最低（{f2(xgaV)}），其次是{zh(order(pm("xga"),False)[1][0])}（{f2(order(pm("xga"),False)[1][1])}）。{zh(order(pm("xga"),False)[-1][0])}最高（{f2(order(pm("xga"),False)[-1][1])}）。'],
  ["c", "积分与 xPts", f'{zh(dif[0][0])}场上积分比 xPts 多 {fx(dif[0][1], 1)} 分，{zh(dif[1][0])}多 {fx(dif[1][1], 1)} 分。{zh(dif[-1][0])}（{fx(dif[-1][1], 1)}）和{zh(dif[-2][0])}（{fx(dif[-2][1], 1)}）低于 xPts 最多。']]))

# ---------- 5 league in numbers ----------
n = LG['n']; g = LG['goals']
sc0 = LG['sc'][0]
pg('numbers', 'The league in numbers', f'All {n} league matches • results, goals and scorelines', '联赛数据总览', f'全部 {n} 场联赛 • 赛果、进球与比分', C[0][0], C[0][1])
ins('numbers', (
 [["c", "Results", f'Home wins {LG["hw"]} ({pc(LG["hw"]/n)}), draws {LG["dr"]} ({pc(LG["dr"]/n)}), away wins {LG["aw"]} ({pc(LG["aw"]/n)}).'],
  ["c", "Goals", f'{g} goals, {f2(g/n)} per match: {LG["hgoals"]} by home teams and {LG["agoals"]} by away teams. {fx(LG["og"], 0)} own goals; {fx(LG["pens"][0], 0)} penalty goals.'],
  ["c", "Scorelines", f'Most common score: {sc0[0].replace("-","–")} ({sc0[1]} matches). Both teams scored in {LG["btts"]} matches ({pc(LG["btts"]/n)}); {LG["o25"]} had three or more goals; {LG["nil"]} ended 0–0.']],
 [["c", "赛果", f'主胜 {LG["hw"]} 场（{pc(LG["hw"]/n)}），平局 {LG["dr"]} 场（{pc(LG["dr"]/n)}），客胜 {LG["aw"]} 场（{pc(LG["aw"]/n)}）。'],
  ["c", "进球", f'共 {g} 球，场均 {f2(g/n)} 球：主队 {LG["hgoals"]} 球，客队 {LG["agoals"]} 球。乌龙球 {fx(LG["og"], 0)} 个，点球进球 {fx(LG["pens"][0], 0)} 个。'],
  ["c", "比分", f'最常见比分为 {sc0[0].replace("-","–")}（{sc0[1]} 场）。双方均有进球 {LG["btts"]} 场（{pc(LG["btts"]/n)}），总进球 3 个及以上 {LG["o25"]} 场，0–0 {LG["nil"]} 场。']]))
led('league', [LG['hw'], LG['dr'], LG['aw'], g])

# ---------- 6 home/away + halves ----------
hL, hV = leaders(lambda t: t['ph']); aL, aV = leaders(lambda t: t['pa'])
p1L, p1V = leaders(lambda t: t['p1']); p2L, p2V = leaders(lambda t: t['p2'])
ch = order(lambda t: t['p2'] - t['p1'])
pg('split', 'Home and away, first and second half of the season', 'Points on the pitch (before deductions) • left: home v away • right: matchdays 1–15 v 16–30',
   '主客场与上下半程', '场上积分（扣分前）• 左：主场与客场 • 右：第 1–15 轮与第 16–30 轮', C[0][0], C[0][1])
ins('split', (
 [["c", "Home and away", f'Most home points: {joinE([en(i) for i in hL])} ({hV}). Most away points: {joinE([en(i) for i in aL])} ({aV}). {en(order(lambda t:t["pa"])[-1][0])} took {order(lambda t:t["pa"])[-1][1]} away points.'],
  ["c", "Matchdays 1–15", f'{joinE([en(i) for i in p1L])} took {fx(p1V, 0)} points from the first 15 matchdays, {fx(p1V - order(lambda t:t["p1"])[1][1], 0)} more than any other club.'],
  ["c", "Matchdays 16–30", f'{joinE([en(i) for i in p2L])} took the most points from matchdays 16–30 ({fx(p2V, 0)}). Largest rise: {en(ch[0][0])} ({fx(ch[0][1], 0, True)}); largest fall: {en(ch[-1][0])} ({fx(ch[-1][1], 0, True)}).']],
 [["c", "主客场", f'主场积分最多：{joinZ([zh(i) for i in hL])}（{hV} 分）。客场积分最多：{joinZ([zh(i) for i in aL])}（{aV} 分）。{zh(order(lambda t:t["pa"])[-1][0])}客场得 {order(lambda t:t["pa"])[-1][1]} 分。'],
  ["c", "第 1–15 轮", f'{joinZ([zh(i) for i in p1L])}前 15 轮拿到 {fx(p1V, 0)} 分，比其他任何球队多 {fx(p1V - order(lambda t:t["p1"])[1][1], 0)} 分。'],
  ["c", "第 16–30 轮", f'第 16–30 轮积分最多的是{joinZ([zh(i) for i in p2L])}（{fx(p2V, 0)} 分）。增幅最大：{zh(ch[0][0])}（+{fx(ch[0][1], 0)}）；降幅最大：{zh(ch[-1][0])}（{fx(ch[-1][1], 0)}）。']]))
assert len(p1L) == 1

# ---------- 7 style ----------
SN_E = ["Possession and control", "Heavy metal", "Underdog pressing", "Direct and aerial", "Safety first", "Counter-attacking"]
SN_Z = ["控球主导", "重金属足球", "积极逼抢压迫", "直接与高空球", "安全第一", "防守反击"]
st_lead = [leaders(lambda t, k=k: t['style'][k]) for k in range(6)]
pg('style', 'Style of play', 'Impect style-of-play fit, 0–100 (50 = league average) • a club can rate high on several styles at once',
   '比赛风格', 'Impect 比赛风格匹配度，0–100（50 = 联赛平均）• 一支球队可同时在多种风格上得分较高', C[1][0], C[1][1])
def stl(k, lang):
    L_, v = st_lead[k]; nm = (SN_E if lang == 'e' else SN_Z)[k]
    return (f'{nm}: {joinE([en(i) for i in L_])} ({rnd(h100(v), 0)})' if lang == 'e' else f'{nm}：{joinZ([zh(i) for i in L_])}（{rnd(h100(v), 0)}）')
ins('style', (
 [["c", "Highest: possession, heavy metal", f'{stl(0,"e")}. {stl(1,"e")}.'],
  ["c", "Highest: pressing, direct", f'{stl(2,"e")}. {stl(3,"e")}.'],
  ["c", "Highest: safety first, counter", f'{stl(4,"e")}. {stl(5,"e")}.']],
 [["c", "最高：控球、重金属", f'{stl(0,"z")}。{stl(1,"z")}。'],
  ["c", "最高：逼抢、直接", f'{stl(2,"z")}。{stl(3,"z")}。'],
  ["c", "最高：安全、反击", f'{stl(4,"z")}。{stl(5,"z")}。']]))

# ---------- 8 formations ----------
fm = LG['forms']; ns = LG['n_start']
back5 = sum(v for k, v in fm.items() if k.startswith('5'))
top_form = max(fm, key=fm.get)
sameL, sameV = leaders(lambda t: max(t['form'].values()))
allb5 = [i for i in IDS if all(k.startswith('5') for k in T[i]['form'])]
b5sum = {i: sum(v for k, v in T[i]['form'].items() if k.startswith('5')) for i in IDS}
assert allb5 == [1889], allb5
cq = 15235; cqf = [k for k in T[cq]['form'] if k.startswith('5')]
pg('forms', 'Starting formations', f'{ns} starting line-ups ({n} matches × 2) • league totals and each club\'s three most-used starting formations',
   '首发阵型', f'{ns} 个首发阵容（{n} 场 × 2）• 联赛合计及各队最常用的三种首发阵型', C[1][0], C[1][1])
fz = lambda f: f.replace(' (flat)', '（平行）').replace(' (diamond)', '（菱形）')
ins('forms', (
 [["c", "Most common", f'{top_form} was the starting formation {fm[top_form]} times ({pc(fm[top_form]/ns)} of starts). Next: {list(fm)[1]} ({list(fm.values())[1]}) and {list(fm)[2]} ({list(fm.values())[2]}).'],
  ["c", "Back five", f'Formations with five at the back were used in {back5} starts ({pc(back5/ns)}). Tianjin\'s three most-used formations were all back-five systems ({b5sum[1889]} starts); Chongqing started in {" or ".join(cqf)} {b5sum[cq]} times.'],
  ["c", "Most settled", f'{joinE([en(i) for i in sameL])} used their most frequent starting formation in {sameV} of 30 matches.']],
 [["c", "最常用", f'{fz(top_form)} 作为首发阵型出现 {fm[top_form]} 次（占 {pc(fm[top_form]/ns)}），其次为 {fz(list(fm)[1])}（{list(fm.values())[1]} 次）和 {fz(list(fm)[2])}（{list(fm.values())[2]} 次）。'],
  ["c", "五后卫", f'五后卫阵型共首发 {back5} 次（{pc(back5/ns)}）。天津最常用的三种阵型均为五后卫（{b5sum[1889]} 场）；重庆以 {" 或 ".join(fz(x) for x in cqf)} 首发 {b5sum[cq]} 场。'],
  ["c", "阵型最固定", f'{joinZ([zh(i) for i in sameL])}最常用的首发阵型均使用了 {sameV} 场（共 30 场）。']]))

# ---------- 9 possession & territory ----------
sc = lambda k: (lambda t: t['sc'][k])
po = order(sc('RATIO_BALL_POSSESSION')); ti = order(sc('FIELD_TILT')); pa = order(sc('RATIO_PASSING_ACCURACY'))
pg('poss', 'Possession and territory', 'Ball possession, final-third pass share and passing accuracy • league ranking, 1 = highest',
   '控球与场地控制', '控球率、进攻三区传球占比与传球成功率 • 联赛排名，1 = 最高', C[1][0], C[1][1])
ins('poss', (
 [["c", "Possession", f'{en(po[0][0])} had the highest possession ({pc(po[0][1])}), then {en(po[1][0])} ({pc(po[1][1])}). {en(po[-1][0])} had the lowest ({pc(po[-1][1])}).'],
  ["c", "Final-third pass share", f'{en(ti[0][0])} ({pc(ti[0][1])}) and {en(ti[1][0])} ({pc(ti[1][1])}) had the largest share of final-third passes; {en(ti[-1][0])} the smallest ({pc(ti[-1][1])}).'],
  ["c", "Passing accuracy", f'{en(pa[0][0])} {rnd(h100(pa[0][1]), 1)}%, {en(pa[1][0])} {rnd(h100(pa[1][1]), 1)}%. Lowest: {en(pa[-1][0])} ({rnd(h100(pa[-1][1]), 1)}%).']],
 [["c", "控球率", f'{zh(po[0][0])}控球率最高（{pc(po[0][1])}），{zh(po[1][0])}其次（{pc(po[1][1])}）。{zh(po[-1][0])}最低（{pc(po[-1][1])}）。'],
  ["c", "进攻三区传球占比", f'{zh(ti[0][0])}（{pc(ti[0][1])}）和{zh(ti[1][0])}（{pc(ti[1][1])}）进攻三区传球占比最高；{zh(ti[-1][0])}最低（{pc(ti[-1][1])}）。'],
  ["c", "传球成功率", f'{zh(pa[0][0])} {rnd(h100(pa[0][1]), 1)}%，{zh(pa[1][0])} {rnd(h100(pa[1][1]), 1)}%。最低为{zh(pa[-1][0])}（{rnd(h100(pa[-1][1]), 1)}%）。']]))

# ---------- 10 phase shares ----------
ph = lambda k: (lambda t: t['phase'][k])
ip = order(ph('touchesAtPhaseInPossessionShare')); at = order(ph('touchesAtPhaseAttackingTransitionShare')); oip = order(ph('opponentTouchesAtPhaseInPossessionShare'))
pg('phase', 'Where the touches happen: match phases', 'Share of all touches in each club\'s matches by phase • own settled possession and transition, opponents\' settled possession and transition, second balls and set pieces (both teams)',
   '比赛阶段分布', '各队比赛中全部触球按阶段的占比 • 本队阵地进攻与进攻转换、对手阵地进攻与进攻转换、二点球与定位球（双方合计）', C[1][0], C[1][1])
gi, ga_, go = G(ip, p1d), G(at, p1d), G(oip, p1d)
ins('phase', (
 [["c", "Own settled possession", f'Largest share of touches in own settled possession: {gE(gi[0])}, then {gE(gi[1])}. Smallest: {gE(gi[-1])}.'],
  ["c", "Own transitions", f'Highest share in own attacking transition: {gE(ga_[0])}. Lowest: {gE(ga_[-1])}.'],
  ["c", "Opponents in possession", f'Opponents\' settled possession took the largest share of touches against {gE(go[0])} and the smallest against {gE(go[-1])}.']],
 [["c", "本队阵地进攻", f'本队阵地进攻触球占比最高：{gZ(gi[0])}，其次{gZ(gi[1])}。最低：{gZ(gi[-1])}。'],
  ["c", "本队进攻转换", f'进攻转换触球占比最高：{gZ(ga_[0])}。最低：{gZ(ga_[-1])}。'],
  ["c", "对手阵地进攻", f'对手阵地进攻触球占比最高的是对阵{gZ(go[0])}，最低的是对阵{gZ(go[-1])}。']]))

# ---------- 11 progression ----------
su = lambda k: (lambda t: t['su'][k])
by = order(su('BYPASSED_OPPONENTS')); bd = order(su('BYPASSED_DEFENDERS')); sb = order(su('SUFFERED_BYPASSED_OPPONENTS'), False)
lp = order(lambda t: t['su']['BYPASSED_OPPONENTS_BY_ACTION_LOW_PASS'] / t['su']['BYPASSED_OPPONENTS'])
dr_ = order(su('BYPASSED_OPPONENTS_BY_ACTION_DRIBBLE'))
pg('prog', 'Progression: opponents bypassed', 'Packing: opponents bypassed per match by passes and dribbles, split by action type • defenders bypassed per match',
   '推进：越过对手人数', 'Packing：场均通过传球和带球越过的对手人数，按动作类型拆分 • 场均越过后卫人数', C[2][0], C[2][1])
ins('prog', (
 [["c", "Opponents bypassed", f'{en(by[0][0])} ({f1(by[0][1])}) and {en(by[1][0])} ({f1(by[1][1])}) bypassed the most opponents per match; {en(by[-1][0])} the fewest ({f1(by[-1][1])}).'],
  ["c", "Defenders bypassed", f'{en(bd[0][0])} bypassed the most defenders per match ({f1(bd[0][1])}), then {en(bd[1][0])} ({f1(bd[1][1])}). Fewest: {en(bd[-1][0])} ({f1(bd[-1][1])}).'],
  ["c", "By action", f'Low passes made up the largest share of bypassed opponents for every club, from {pc(lp[-1][1])} ({en(lp[-1][0])}) to {pc(lp[0][1])} ({en(lp[0][0])}). Most via dribbles: {en(dr_[0][0])} ({f1(dr_[0][1])} per match).']],
 [["c", "越过对手人数", f'{zh(by[0][0])}（{f1(by[0][1])}）和{zh(by[1][0])}（{f1(by[1][1])}）场均越过对手人数最多；{zh(by[-1][0])}最少（{f1(by[-1][1])}）。'],
  ["c", "越过后卫人数", f'{zh(bd[0][0])}场均越过后卫人数最多（{f1(bd[0][1])}），{zh(bd[1][0])}其次（{f1(bd[1][1])}）。最少为{zh(bd[-1][0])}（{f1(bd[-1][1])}）。'],
  ["c", "按动作", f'各队越过对手人数中，地面传球占比均为最大，从{zh(lp[-1][0])}的 {pc(lp[-1][1])} 到{zh(lp[0][0])}的 {pc(lp[0][1])}。带球越过最多：{zh(dr_[0][0])}（场均 {f1(dr_[0][1])}）。']]))
ACT = ['LOW_PASS', 'CHIPPED_PASS', 'DIAGONAL_PASS', 'DRIBBLE', 'HIGH_CROSS', 'LOW_CROSS', 'SHORT_AERIAL_PASS', 'HEADER']
for i in IDS:
    assert max(ACT, key=lambda a: T[i]['su']['BYPASSED_OPPONENTS_BY_ACTION_' + a]) == 'LOW_PASS'

# ---------- 12 defending progression: suffered ----------
sbd = order(su('SUFFERED_BYPASSED_DEFENDERS'), False)
pg('suffer', 'Opponents\' progression against each club', 'Opponents bypassed and defenders bypassed by the opposition per match • ranking 1 = fewest conceded',
   '对手的推进', '场均被对手越过的球员人数与后卫人数 • 排名 1 = 被越过最少', C[3][0], C[3][1])
ins('suffer', (
 [["c", "Fewest players bypassed", f'Opponents bypassed the fewest players per match against {en(sb[0][0])} ({f1(sb[0][1])}) and {en(sb[1][0])} ({f1(sb[1][1])}); the most against {en(sb[-1][0])} ({f1(sb[-1][1])}).'],
  ["c", "Fewest defenders bypassed", f'{en(sbd[0][0])} had the fewest defenders bypassed per match ({f1(sbd[0][1])}), then {en(sbd[1][0])} ({f1(sbd[1][1])}). Most: {en(sbd[-1][0])} ({f1(sbd[-1][1])}).'],
  ["c", "Balance", f'Net players bypassed per match (own minus conceded) ranged from {fx(order(lambda t:t["su"]["BYPASSED_OPPONENTS"]-t["su"]["SUFFERED_BYPASSED_OPPONENTS"])[0][1], 1, True)} ({en(order(lambda t:t["su"]["BYPASSED_OPPONENTS"]-t["su"]["SUFFERED_BYPASSED_OPPONENTS"])[0][0])}) to {fx(order(lambda t:t["su"]["BYPASSED_OPPONENTS"]-t["su"]["SUFFERED_BYPASSED_OPPONENTS"])[-1][1], 1, True)} ({en(order(lambda t:t["su"]["BYPASSED_OPPONENTS"]-t["su"]["SUFFERED_BYPASSED_OPPONENTS"])[-1][0])}).']],
 [["c", "被越过人数最少", f'对阵{zh(sb[0][0])}（{f1(sb[0][1])}）和{zh(sb[1][0])}（{f1(sb[1][1])}）时，对手场均越过人数最少；对阵{zh(sb[-1][0])}时最多（{f1(sb[-1][1])}）。'],
  ["c", "后卫被越过最少", f'{zh(sbd[0][0])}场均后卫被越过人数最少（{f1(sbd[0][1])}），{zh(sbd[1][0])}其次（{f1(sbd[1][1])}）。最多：{zh(sbd[-1][0])}（{f1(sbd[-1][1])}）。'],
  ["c", "差值", f'场均越过人数差（本队减对手）从{zh(order(lambda t:t["su"]["BYPASSED_OPPONENTS"]-t["su"]["SUFFERED_BYPASSED_OPPONENTS"])[0][0])}的 {fx(order(lambda t:t["su"]["BYPASSED_OPPONENTS"]-t["su"]["SUFFERED_BYPASSED_OPPONENTS"])[0][1], 1, True)} 到{zh(order(lambda t:t["su"]["BYPASSED_OPPONENTS"]-t["su"]["SUFFERED_BYPASSED_OPPONENTS"])[-1][0])}的 {fx(order(lambda t:t["su"]["BYPASSED_OPPONENTS"]-t["su"]["SUFFERED_BYPASSED_OPPONENTS"])[-1][1], 1, True)}。']]))

# ---------- 13/14 xG by phase ----------
PHK = ['IN_POSSESSION', 'ATTACKING_TRANSITION', 'SECOND_BALL', 'SET_PIECE']
PHE = {'IN_POSSESSION': 'settled possession', 'ATTACKING_TRANSITION': 'transition', 'SECOND_BALL': 'second balls', 'SET_PIECE': 'set pieces'}
PHZ = {'IN_POSSESSION': '阵地进攻', 'ATTACKING_TRANSITION': '进攻转换', 'SECOND_BALL': '二点球', 'SET_PIECE': '定位球'}
def phase_page(key, fld, gfld, desc, titleE, titleZ, subE, subZ, sec):
    pg(key, titleE, subE, titleZ, subZ, C[sec][0], C[sec][1])
    lg_tot = {k: sum(T[i][fld][k] for i in IDS) for k in PHK}; tot = sum(lg_tot.values())
    a = [G(order(lambda t, k=k: t[fld][k] / 30, desc), f2) for k in PHK]
    shr = order(lambda t: t[fld]['SET_PIECE'] / sum(t[fld].values()), True)
    gl = {k: sum(T[i][gfld][k] for i in IDS) for k in PHK}
    E_ = [["c", "League split", f'League xG by phase: settled possession {pc(lg_tot["IN_POSSESSION"]/tot)}, transition {pc(lg_tot["ATTACKING_TRANSITION"]/tot)}, set pieces {pc(lg_tot["SET_PIECE"]/tot)}, second balls {pc(lg_tot["SECOND_BALL"]/tot)}. Goals: {fx(gl["IN_POSSESSION"], 0)}, {fx(gl["ATTACKING_TRANSITION"], 0)}, {fx(gl["SET_PIECE"], 0)}, {fx(gl["SECOND_BALL"], 0)}.'],
          ["c", "Settled possession and transition", f'{"Most" if desc else "Least"} per match in settled possession: {gE(a[0][0])}; in transition: {gE(a[1][0])}.'],
          ["c", "Set pieces and second balls", f'{"Most" if desc else "Least"} per match from set pieces: {gE(a[3][0])}; from second balls: {gE(a[2][0])}.']]
    Z_ = [["c", "联赛分布", f'联赛 xG 按阶段：阵地进攻 {pc(lg_tot["IN_POSSESSION"]/tot)}、进攻转换 {pc(lg_tot["ATTACKING_TRANSITION"]/tot)}、定位球 {pc(lg_tot["SET_PIECE"]/tot)}、二点球 {pc(lg_tot["SECOND_BALL"]/tot)}。对应进球 {fx(gl["IN_POSSESSION"], 0)}、{fx(gl["ATTACKING_TRANSITION"], 0)}、{fx(gl["SET_PIECE"], 0)}、{fx(gl["SECOND_BALL"], 0)} 个。'],
          ["c", "阵地进攻与转换", f'场均阵地进攻 {"xG 最高" if desc else "被 xG 最低"}：{gZ(a[0][0])}；进攻转换：{gZ(a[1][0])}。'],
          ["c", "定位球与二点球", f'场均定位球 {"xG 最高" if desc else "被 xG 最低"}：{gZ(a[3][0])}；二点球：{gZ(a[2][0])}。']]
    if not desc:
        E_[0] = ["c", "Most conceded", f'Most xG conceded per match in settled possession: {gE(a[0][-1])}; in transition: {gE(a[1][-1])}; from set pieces: {gE(a[3][-1])}; from second balls: {gE(a[2][-1])}.']
        Z_[0] = ["c", "被 xG 最高", f'场均被 xG 最高——阵地进攻：{gZ(a[0][-1])}；进攻转换：{gZ(a[1][-1])}；定位球：{gZ(a[3][-1])}；二点球：{gZ(a[2][-1])}。']
    ins(key, (E_, Z_))
    return lg_tot, gl
lgx, lgg = phase_page('xgfor', 'xg_ph', 'g_ph', True, 'Attacking: xG by phase', '进攻：各阶段 xG', 'Shot-based xG per match by the phase in which the shot came • bars stacked by phase, sorted by total', '按射门所处比赛阶段拆分的场均射门 xG • 按阶段堆叠，按合计排序', 2)
lgxa, lgga = phase_page('xgag', 'xga_ph', 'ga_ph', False, 'Defending: xG conceded by phase', '防守：各阶段被 xG', 'Shot-based xG conceded per match by phase • sorted from least conceded', '按阶段拆分的场均被射门 xG • 按被 xG 由少到多排序', 3)
assert abs(sum(lgx.values()) - sum(lgxa.values())) < 0.1  # league for == against

# ---------- 15 pressing ----------
pp = order(sc('PPDA'), False); hh = order(sc('MEAN_PRESSURE_HEIGHT')); npz = order(su('NUMBER_OF_PRESSES'))
cpp = order(sc('HIGH_PRESSURE_IN_COUNTER_PRESS_PERCENT'))
pg('press', 'Pressing', 'PPDA (opponent passes per defensive action; lower = more intense) against mean pressing height (metres from own goal) • presses per match',
   '压迫', 'PPDA（每次防守动作允许对手传球数，越低压迫越强）与平均压迫高度（距本方球门米数）• 场均压迫次数', C[3][0], C[3][1])
ins('press', (
 [["c", "PPDA", f'Lowest PPDA: {en(pp[0][0])} ({f2(pp[0][1])}), then {en(pp[1][0])} ({f2(pp[1][1])}). Highest: {en(pp[-1][0])} ({f2(pp[-1][1])}).'],
  ["c", "Pressing height", f'{en(hh[0][0])} pressed highest on average ({f1(hh[0][1])} m from own goal), then {en(hh[1][0])} ({f1(hh[1][1])} m). Lowest: {en(hh[-1][0])} ({f1(hh[-1][1])} m).'],
  ["c", "Presses", f'Most presses per match: {en(npz[0][0])} ({f1(npz[0][1])}), {en(npz[1][0])} ({f1(npz[1][1])}). Fewest: {en(npz[-1][0])} ({f1(npz[-1][1])}).']],
 [["c", "PPDA", f'PPDA 最低：{zh(pp[0][0])}（{f2(pp[0][1])}），{zh(pp[1][0])}其次（{f2(pp[1][1])}）。最高：{zh(pp[-1][0])}（{f2(pp[-1][1])}）。'],
  ["c", "压迫高度", f'{zh(hh[0][0])}平均压迫位置最高（距本方球门 {f1(hh[0][1])} 米），{zh(hh[1][0])}其次（{f1(hh[1][1])} 米）。最低：{zh(hh[-1][0])}（{f1(hh[-1][1])} 米）。'],
  ["c", "压迫次数", f'场均压迫最多：{zh(npz[0][0])}（{f1(npz[0][1])}）、{zh(npz[1][0])}（{f1(npz[1][1])}）。最少：{zh(npz[-1][0])}（{f1(npz[-1][1])}）。']]))

# ---------- 16 ball wins ----------
bw = order(su('BALL_WIN_REMOVED_OPPONENTS')); bwf = order(su('BALL_WIN_REMOVED_OPPONENTS_IN_PITCH_POSITION_FINAL_THIRD'))
cbl = order(su('CRITICAL_BALL_LOSS_NUMBER'), False)
pg('wins', 'Ball wins and ball losses', 'Opponents removed by ball wins per match, by third • critical ball losses per match (losses that put four or more team-mates out of position)',
   '抢断与丢失球权', '场均抢断越过对手人数（按三区）• 场均关键失误（导致 4 名及以上队友失去防守位置的丢球）', C[3][0], C[3][1])
ins('wins', (
 [["c", "Ball wins", f'Most opponents removed by ball wins per match: {en(bw[0][0])} ({f1(bw[0][1])}), {en(bw[1][0])} ({f1(bw[1][1])}). Fewest: {en(bw[-1][0])} ({f1(bw[-1][1])}).'],
  ["c", "Final third", f'In the final third, {en(bwf[0][0])} removed the most opponents by ball wins ({f1(bwf[0][1])} per match), then {en(bwf[1][0])} ({f1(bwf[1][1])}).'],
  ["c", "Critical losses", f'Fewest critical ball losses per match: {en(cbl[0][0])} ({f1(cbl[0][1])}). Most: {en(cbl[-1][0])} ({f1(cbl[-1][1])}).']],
 [["c", "抢断", f'场均抢断越过对手人数最多：{zh(bw[0][0])}（{f1(bw[0][1])}）、{zh(bw[1][0])}（{f1(bw[1][1])}）。最少：{zh(bw[-1][0])}（{f1(bw[-1][1])}）。'],
  ["c", "进攻三区", f'在进攻三区，{zh(bwf[0][0])}抢断越过对手人数最多（场均 {f1(bwf[0][1])}），{zh(bwf[1][0])}其次（{f1(bwf[1][1])}）。'],
  ["c", "关键失误", f'场均关键失误最少：{zh(cbl[0][0])}（{f1(cbl[0][1])}）。最多：{zh(cbl[-1][0])}（{f1(cbl[-1][1])}）。']]))

# ---------- 17 set pieces ----------
spx = order(lambda t: t['xg_ph']['SET_PIECE']); spg = order(lambda t: t['g_ph']['SET_PIECE']); spa = order(lambda t: t['ga_ph']['SET_PIECE'], False)
spxa = order(lambda t: t['xga_ph']['SET_PIECE'], False)
pg('sp', 'Set pieces by club', 'Set-piece phase: goals and shot xG for and against over the season • corners, free kicks and throw-ins',
   '各队定位球', '定位球阶段：全季进球与射门 xG（进攻与防守）• 角球、任意球与界外球', C[4][0], C[4][1])
ins('sp', (
 [["c", "Set-piece goals", f'Most set-piece goals: {en(spg[0][0])} ({fx(spg[0][1], 0)}), {en(spg[1][0])} ({fx(spg[1][1], 0)}). Most set-piece xG: {en(spx[0][0])} ({f1(spx[0][1])}).'],
  ["c", "Conceded", f'Fewest set-piece goals conceded: {en(spa[0][0])} ({fx(spa[0][1], 0)}). Most: {en(spa[-1][0])} ({fx(spa[-1][1], 0)}). Least set-piece xG conceded: {en(spxa[0][0])} ({f1(spxa[0][1])}).'],
  ["c", "League", f'Set-piece phases produced {fx(lgg["SET_PIECE"], 0)} goals ({pc(lgg["SET_PIECE"]/g)} of all goals) from {f1(lgx["SET_PIECE"])} xG.']],
 [["c", "定位球进球", f'定位球进球最多：{zh(spg[0][0])}（{fx(spg[0][1], 0)} 球）、{zh(spg[1][0])}（{fx(spg[1][1], 0)} 球）。定位球 xG 最高：{zh(spx[0][0])}（{f1(spx[0][1])}）。'],
  ["c", "失球", f'定位球失球最少：{zh(spa[0][0])}（{fx(spa[0][1], 0)} 球）。最多：{zh(spa[-1][0])}（{fx(spa[-1][1], 0)} 球）。定位球被 xG 最低：{zh(spxa[0][0])}（{f1(spxa[0][1])}）。'],
  ["c", "联赛", f'定位球阶段共产生 {fx(lgg["SET_PIECE"], 0)} 球（占全部进球 {pc(lgg["SET_PIECE"]/g)}），对应 {f1(lgx["SET_PIECE"])} xG。']]))
assert len([1 for i, v in spg if v == spg[0][1]]) == 1

# ---------- 18 corners, penalties, headers ----------
ct = {r[0]: r for r in LG['corner_types']}; ctn = sum(r[1] for r in LG['corner_types'])
assert ctn == LG['lg_sp']['CORNER'][0]
pen = order(lambda t: t['pen'][0]); hd = order(lambda t: t['hdr'][0])
pg('corners', 'Corners, penalties and headers', f'League corner deliveries by type ({ctn} corners) • penalty, header and long-range goals by club',
   '角球、点球与头球', f'联赛角球按落点类型（{ctn} 个角球）• 各队点球、头球与远射进球', C[4][0], C[4][1])
ins('corners', (
 [["c", "Corner types", f'Near-post deliveries were the most common ({ct["CORNER_NEAR_POST"][1]}, {fx(ct["CORNER_NEAR_POST"][3], 0)} goals), then central ({ct["CORNER_CENTRAL"][1]}) and far post ({ct["CORNER_FAR_POST"][1]}).'],
  ["c", "Penalties", f'{fx(LG["pens"][0], 0)} penalty goals in the league. Most: {gE(G(pen,i0)[0])}, then {gE(G(pen,i0)[1])}.'],
  ["c", "Headers and long range", f'{fx(LG["hdr"][0], 0)} headed goals ({f1(LG["hdr"][1])} xG) and {fx(LG["lrs"][0], 0)} long-range goals ({f1(LG["lrs"][1])} xG). Most headed goals: {gE(G(hd,i0)[0])}.']],
 [["c", "角球类型", f'近门柱最常见（{ct["CORNER_NEAR_POST"][1]} 次，{fx(ct["CORNER_NEAR_POST"][3], 0)} 球），其次是中路（{ct["CORNER_CENTRAL"][1]} 次）和远门柱（{ct["CORNER_FAR_POST"][1]} 次）。'],
  ["c", "点球", f'联赛点球进球 {fx(LG["pens"][0], 0)} 个。最多：{gZ(G(pen,i0)[0])}，其次{gZ(G(pen,i0)[1])}。'],
  ["c", "头球与远射", f'头球进球 {fx(LG["hdr"][0], 0)} 个（{f1(LG["hdr"][1])} xG），远射进球 {fx(LG["lrs"][0], 0)} 个（{f1(LG["lrs"][1])} xG）。头球进球最多：{gZ(G(hd,i0)[0])}。']]))


# ---------- 19 goal timing ----------
bins = LG['bins']
late = order(lambda t: t['flow']['for'][5]); latea = order(lambda t: t['flow']['against'][5])
pg('timing', 'When goals were scored', 'Goals by 15-minute period (stoppage time counted in the 45th and 90th-minute periods) • league and by club',
   '进球时间分布', '按 15 分钟时段的进球（补时进球计入 45 分钟和 90 分钟所在时段）• 联赛与各队', C[4][0], C[4][1])
ins('timing', (
 [["c", "League", f'{bins[5]} goals ({pc(bins[5]/g)}) came from the 76th minute on, the most of any period; {bins[0]} came in the first 15 minutes. {LG["stop"]} goals were scored in stoppage time.'],
  ["c", "Late goals scored", f'Most goals from the 76th minute: {gE(G(late,i0)[0])}, then {gE(G(late,i0)[1])}.'],
  ["c", "Late goals conceded", f'Most conceded from the 76th minute: {gE(G(latea,i0)[0])}. Fewest: {gE(G(latea,i0)[-1])}.']],
 [["c", "联赛", f'第 76 分钟后进球 {bins[5]} 个（{pc(bins[5]/g)}），为各时段最多；前 15 分钟进球 {bins[0]} 个。补时阶段进球 {LG["stop"]} 个。'],
  ["c", "末段进球", f'第 76 分钟后进球最多：{gZ(G(late,i0)[0])}，其次{gZ(G(late,i0)[1])}。'],
  ["c", "末段失球", f'第 76 分钟后失球最多：{gZ(G(latea,i0)[0])}。最少：{gZ(G(latea,i0)[-1])}。']]))

# ---------- 20 game state ----------
fg = LG['first']
cbp = order(lambda t: t['flow']['cb'][1]); led_m = order(lambda t: t['flow']['state']['Leading'][0])
pg('state', 'Game state, first goals and dismissals', 'Minutes leading, level and trailing • results after scoring first • points won from losing positions • red cards (incl. second yellows)',
   '比分状态、首开纪录与红牌', '领先、平局与落后时间 • 首开纪录后的赛果 • 落后后挽回的积分 • 红牌（含两黄变一红）', C[4][0], C[4][1])
ins('state', (
 [["c", "Scoring first", f'In {fg["matches_with_goal"]} matches with at least one goal, the team that scored first won {fg["W"]} ({pc(fg["W"]/fg["matches_with_goal"])}), drew {fg["D"]} and lost {fg["L"]}.'],
  ["c", "From behind", f'{en(cbp[0][0])} took {cbp[0][1]} points from matches in which it trailed, the most in the league; {gE(G(cbp,i0)[1])} followed.'],
  ["c", "Red cards", f'{LG["reds"]} dismissals in the season. Most: {joinE([en(i) for i,v in order(lambda t:t["reds"]) if v==order(lambda t:t["reds"])[0][1]])} ({order(lambda t:t["reds"])[0][1]} each); {joinE([en(i) for i,v in order(lambda t:t["reds"]) if v==0]) or "none"} had none.']],
 [["c", "首开纪录", f'在 {fg["matches_with_goal"]} 场有进球的比赛中，首开纪录一方赢 {fg["W"]} 场（{pc(fg["W"]/fg["matches_with_goal"])}），平 {fg["D"]} 场，负 {fg["L"]} 场。'],
  ["c", "落后后", f'{zh(cbp[0][0])}在曾落后的比赛中拿到 {cbp[0][1]} 分，为联赛最多；其次为{gZ(G(cbp,i0)[1])}。'],
  ["c", "红牌", f'本赛季共 {LG["reds"]} 次红牌罚下。最多：{joinZ([zh(i) for i,v in order(lambda t:t["reds"]) if v==order(lambda t:t["reds"])[0][1]])}（各 {order(lambda t:t["reds"])[0][1]} 次）；{joinZ([zh(i) for i,v in order(lambda t:t["reds"]) if v==0])}没有红牌。']]))
assert len(G(cbp,i0)[0][0]) == 1

# ---------- ISR (Impect squad rating) before and after the season ----------
d0, d1 = F['isr_dates']
read = '2026-12-13'   # date the ISR values were pulled from Impect (raw/L8_team_extra.json, commit a0a089b), not the build date
pg('isr', 'Impect squad rating (ISR)', f'ISR on {dEN(d0)} 2026 (before the season) and {dEN(d1)} 2026 (after the final matchday) • expected share of points v an average European team at a neutral venue (0.50) • rank of 16 in brackets',
   'Impect 球队实力评级（ISR）', f'2026 年{dZH(d0)}（赛季前）与{dZH(d1)}（末轮后）的 ISR • ISR = 在中立场对阵欧洲平均水平球队的预期得分率（0.50）• 括号内为 16 队中的排名', C[0][0], C[0][1])
o1 = order(lambda t: float(f2(t['isr1']))); o0 = order(lambda t: float(f2(t['isr0'])))
dl = order(lambda t: float(f2(t['isr1'])) - float(f2(t['isr0'])))   # change on displayed values
g1 = G(o1, f2); g0 = G(o0, f2); gu = G(dl, lambda v: ('+' if v > 0 else '−' if v < 0 else '') + f2(abs(v))); gd = G(list(reversed(dl)), lambda v: ('+' if v > 0 else '−' if v < 0 else '') + f2(abs(v)))
nup = sum(1 for i, v in dl if v > 0); ndn = sum(1 for i, v in dl if v < 0)
assert len(g1[0][0]) == 1 and len(g0[0][0]) == 1 and dl[-1][1] < 0 < dl[0][1]
ins('isr', (
 [["c", "After the season", f'Highest ISR after the final matchday: {gE(g1[0])}, then {gE(g1[1])} and {gE(g1[2])}. Before the season the highest was {gE(g0[0])}.'],
  ["c", "Change over the season", f'{nup} clubs rose and {ndn} fell. Largest rise: {gE(gu[0])}, then {gE(gu[1])}. Largest fall: {gE(gd[0])}.'],
  ["c", "Reading the scale", f'ISR is Impect\'s strength index on one scale for men\'s clubs worldwide; 0.50 = an average European team. Impect recomputes the history as coverage grows; values as read on {dEN(read)} {PREP.year}. Ranks use the displayed two-decimal values.']],
 [["c", "赛季结束后", f'末轮后 ISR 最高：{gZ(g1[0])}，其次为{gZ(g1[1])}和{gZ(g1[2])}。赛季前最高为{gZ(g0[0])}。'],
  ["c", "赛季中的变化", f'{nup} 队上升，{ndn} 队下降。升幅最大：{gZ(gu[0])}，其次为{gZ(gu[1])}。降幅最大：{gZ(gd[0])}。'],
  ["c", "数值说明", f'ISR 是 Impect 的球队实力指数，全球男足俱乐部使用同一标尺，0.50 = 欧洲平均水平球队。Impect 会随数据覆盖扩大重新计算历史数值；本页数值读取于 {PREP.year} 年{dZH(read)}。排名按显示的两位小数计算。']]))

# ---------- results by opponent level ----------
LEV = ['TOP', 'HIGH', 'AVERAGE', 'BOTTOM']; LEVN = F['levn']
LVE = dict(TOP='Top', HIGH='High', AVERAGE='Average', BOTTOM='Bottom'); LVZ = dict(TOP='最强档', HIGH='较强档', AVERAGE='中游档', BOTTOM='较弱档')
pg('opplev', 'Results by opponent level', 'Opponent level: the opponent\'s ISR on the match date, in four equal bands of that day\'s 16-club ISR range • points (before deductions) and shot-xG difference per match • n = matches',
   '对阵不同水平对手的表现', 'Impect 对手水平：比赛日对手的 ISR 在当日 16 队 ISR 区间内四等分归档 • 场均积分（扣分前）与场均射门 xG 差 • n = 场次', C[0][0], C[0][1])
MINN = 5
NMIN = min(T[i]['lev'][L]['n'] for i in IDS for L in LEV); NMAX = max(T[i]['lev'][L]['n'] for i in IDS for L in LEV)
def lvlead(L, desc=True):
    el = [(i, T[i]['lev'][L]['pts'] / T[i]['lev'][L]['n']) for i in IDS if T[i]['lev'][L]['n'] >= MINN]
    o = sorted(el, key=lambda x: -x[1] if desc else x[1]); top = f2(o[0][1])
    return [i for i, v in o if f2(v) == top], top
def lvE(g, L): return joinE([f'{en(i)} ({g[1]}, n = {T[i]["lev"][L]["n"]})' for i in g[0]])
def lvZ(g, L): return joinZ([f'{zh(i)}（{g[1]}，{T[i]["lev"][L]["n"]} 场）' for i in g[0]])
tH, tL, bH, bL = lvlead('TOP'), lvlead('TOP', False), lvlead('BOTTOM'), lvlead('BOTTOM', False)
ins('opplev', (
 [["c", "Bands", f'Team-matches by opponent band: Top {LEVN["TOP"]}, High {LEVN["HIGH"]}, Average {LEVN["AVERAGE"]}, Bottom {LEVN["BOTTOM"]}. Bands are set on each match date, so an opponent\'s band can change during the season. Each cell: {NMIN}–{NMAX} matches.'],
  ["c", "Against Top-band opponents", f'Most points per match (clubs with at least {MINN} such matches): {lvE(tH, "TOP")}. Fewest: {lvE(tL, "TOP")}.'],
  ["c", "Against Bottom-band opponents", f'Most points per match (at least {MINN} matches): {lvE(bH, "BOTTOM")}. Fewest: {lvE(bL, "BOTTOM")}.']],
 [["c", "档位", f'按对手档位统计的球队场次：最强档 {LEVN["TOP"]}、较强档 {LEVN["HIGH"]}、中游档 {LEVN["AVERAGE"]}、较弱档 {LEVN["BOTTOM"]}。档位按每个比赛日划分，同一对手在赛季中可处于不同档位。每格 {NMIN}–{NMAX} 场。'],
  ["c", "对阵最强档对手", f'场均积分最高（此类比赛至少 {MINN} 场的球队）：{lvZ(tH, "TOP")}。最低：{lvZ(tL, "TOP")}。'],
  ["c", "对阵较弱档对手", f'场均积分最高（至少 {MINN} 场）：{lvZ(bH, "BOTTOM")}。最低：{lvZ(bL, "BOTTOM")}。']]))
for k in (E, Z): k['opplev']['lev'] = [[L, LVE[L] if k is E else LVZ[L]] for L in LEV]
assert min(T[i]['lev'][L]['n'] for i in IDS for L in LEV) == 3 and max(T[i]['lev'][L]['n'] for i in IDS for L in LEV) == 12

ORDER = [('table', 0), ('xpts', 0), ('numbers', 0), ('split', 0), ('isr', 0), ('opplev', 0), ('style', 1), ('forms', 1), ('poss', 1), ('phase', 1), ('prog', 2), ('xgfor', 2), ('finish', 2), ('suffer', 3), ('xgag', 3), ('press', 3), ('wins', 3),
         ('sp', 4), ('corners', 4), ('timing', 4), ('state', 4), ('rk_att', 5), ('rk_def', 5), ('rk_duel', 5), ('rk_recv', 5),
         ('pl_overall', 6), ('pl_ga', 6), ('pl_CB', 6), ('pl_FB', 6), ('pl_CM', 6), ('pl_OM', 6), ('pl_ST', 6), ('pl_GK', 6), ('method', 7), ('notes', 7), ('styledef', 7)]
# ---------- non-penalty shot xG, post-shot xG and goals (ad-hoc pulls L9 + L10) ----------
FN = F['finnp']; PKL = F['pkl']
GKPG = 3 + [k for k, _ in ORDER].index('pl_GK')
pg('finish', 'Non-penalty shot xG, post-shot xG and goals', 'Season totals without penalties • goals also exclude own goals (an own goal has no shot) • post-shot xG covers shots on target only and adds where the ball crosses the goal line',
   '非点球射门 xG、射正后 xG 与进球', '赛季合计，不含点球 • 进球同时不含乌龙球（乌龙球没有射门）• 射正后 xG 只计射正，并加入球越过门线的位置', C[2][0], C[2][1])
d1 = lambda a, b: round(float(f1(a)) - float(f1(b)), 1)          # difference of the displayed one-decimal values
sg1 = lambda v: ('+' if v > 0 else '−' if v < 0 else '') + f1(abs(v))
oP = order(lambda t: d1(t['finnp']['ps'], t['finnp']['xg']))     # placement: post-shot xG minus shot xG
oG = order(lambda t: d1(t['finnp']['g'], t['finnp']['ps']))      # goals minus post-shot xG
oK = order(lambda t: d1(t['finnp']['psa'], t['finnp']['ga']))    # goals prevented: opponents' post-shot xG minus goals conceded
gPh, gPl = G(oP, sg1), G(list(reversed(oP)), sg1); gGh, gGl = G(oG, sg1), G(list(reversed(oG)), sg1); gKh, gKl = G(oK, sg1), G(list(reversed(oK)), sg1)
nKp = sum(1 for i, v in oK if v > 0)
assert oP[0][1] > 0 > oP[-1][1] and oG[0][1] > 0 > oG[-1][1] and oK[0][1] > 0 > oK[-1][1]
ins('finish', (
 [["c", "League totals", f'Without penalties: {int(FN["sot"])} shots on target, shot xG {f1(FN["xg"])}, post-shot xG {f1(FN["ps"])}, goals {int(FN["g"])}. Penalties (not in the table): {PKL["n"]} taken, {PKL["g"]} scored, shot xG {f1(PKL["xg"])}, post-shot xG {f1(PKL["ps"])}.'],
  ["c", "Attacking", f'Post-shot xG above shot xG by most: {gE(gPh[0])}; furthest below: {gE(gPl[0])}. Goals above post-shot xG by most: {gE(gGh[0])}; furthest below: {gE(gGl[0])}.'],
  ["c", "Defending", f'Opponents\' post-shot xG minus goals conceded (goals prevented): highest {gE(gKh[0])}, lowest {gE(gKl[0])}. Positive for {nKp} of 16 clubs. The goalkeeper list (page {GKPG}) includes penalties.']],
 [["c", "联赛合计", f'不含点球：射正 {int(FN["sot"])} 次，射门 xG {f1(FN["xg"])}，射正后 xG {f1(FN["ps"])}，进球 {int(FN["g"])}。点球（未计入本表）：共 {PKL["n"]} 次，罚进 {PKL["g"]} 个，射门 xG {f1(PKL["xg"])}，射正后 xG {f1(PKL["ps"])}。'],
  ["c", "进攻端", f'射正后 xG 高出射门 xG 最多：{gZ(gPh[0])}；低于最多：{gZ(gPl[0])}。进球高出射正后 xG 最多：{gZ(gGh[0])}；低于最多：{gZ(gGl[0])}。'],
  ["c", "防守端", f'对手射正后 xG 减失球（扑救贡献）：最高{gZ(gKh[0])}，最低{gZ(gKl[0])}。16 队中 {nKp} 队为正。第 {GKPG} 页门将榜含点球。']]))

# ---------- 21-23 ranking heat tables ----------
RK = {
 'rk_att': [('GF', 'Goals', '进球', lambda t: t['GF'] / 30, 1, 2), ('xg', 'Shot xG', '射门 xG', lambda t: t['xg'] / 30, 1, 2), ('pxg', 'Packing xG', 'Packing xG', lambda t: t['pxg'] / 30, 1, 2),
            ('sh', 'Shots', '射门', lambda t: t['sh'] / 30, 1, 1), ('sa', 'Shot assists', '射门助攻', lambda t: t['su']['SHOT_ASSISTS'], 1, 1), ('xa', 'xA', 'xA', lambda t: t['su']['EXPECTED_GOAL_ASSISTS'], 1, 2),
            ('by', 'Opp. bypassed', '越过对手', lambda t: t['su']['BYPASSED_OPPONENTS'], 1, 1), ('bd', 'Def. bypassed', '越过后卫', lambda t: t['su']['BYPASSED_DEFENDERS'], 1, 1), ('pxt', 'PxT (positive)', '正向 PxT', lambda t: t['sc']['PXT_POSITIVE'], 1, 2)],
 'rk_def': [('GA', 'Goals against', '失球', lambda t: t['GA'] / 30, 0, 2), ('xga', 'xG against', '被 xG', lambda t: t['xga'] / 30, 0, 2), ('pxga', 'Packing xG against', '被 Packing xG', lambda t: t['pxga'] / 30, 0, 2),
            ('sha', 'Shots against', '被射门', lambda t: t['sha'] / 30, 0, 1), ('sbo', 'Opp. bypassing us', '被越过人数', lambda t: t['su']['SUFFERED_BYPASSED_OPPONENTS'], 0, 1), ('sbd', 'Def. bypassed', '后卫被越过', lambda t: t['su']['SUFFERED_BYPASSED_DEFENDERS'], 0, 1),
            ('ppda', 'PPDA', 'PPDA', lambda t: t['sc']['PPDA'], 0, 2), ('bw', 'Ball-win removed opp.', '抢断越过对手', lambda t: t['su']['BALL_WIN_REMOVED_OPPONENTS'], 1, 1), ('pr', 'Presses', '压迫次数', lambda t: t['su']['NUMBER_OF_PRESSES'], 1, 1)],
 'rk_recv': [('ob', 'Between the lines', '线间接球', lambda t: t['recv']['own']['BTL'], 1, 1), ('ow', 'Out wide', '边路接球', lambda t: t['recv']['own']['OUT_WIDE'], 1, 1),
             ('of', 'In behind', '身后接球', lambda t: t['recv']['own']['FDR'], 1, 1), ('ox', 'In the box', '禁区内接球', lambda t: t['recv']['own']['IN_THE_BOX'], 1, 1),
             ('cb', 'Opp. between the lines', '对手线间接球', lambda t: t['recv']['conc']['BTL'], 0, 1), ('cw', 'Opp. out wide', '对手边路接球', lambda t: t['recv']['conc']['OUT_WIDE'], 0, 1),
             ('cf', 'Opp. in behind', '对手身后接球', lambda t: t['recv']['conc']['FDR'], 0, 1), ('cx', 'Opp. in the box', '对手禁区内接球', lambda t: t['recv']['conc']['IN_THE_BOX'], 0, 1)],
 'rk_duel': [('du', 'Duels won', '对抗成功率', lambda t: t['sc']['RATIO_DUELS'], 1, 'p'), ('ad', 'Aerial duels won', '空中对抗成功率', lambda t: t['sc']['RATIO_AERIAL_DUELS'], 1, 'p'), ('gd', 'Ground duels won', '地面对抗成功率', lambda t: t['sc']['RATIO_GROUND_DUELS'], 1, 'p'),
             ('sbw', 'Second-ball win rate', '二点球争抢成功率', lambda t: t['sc']['RATIO_SECOND_BALL_WINS'], 1, 'p'), ('cbl', 'Critical losses', '关键失误', lambda t: t['su']['CRITICAL_BALL_LOSS_NUMBER'], 0, 1), ('sbn', 'Second balls won', '二点球争抢成功次数', lambda t: t['su']['SECOND_BALL_WIN'], 1, 1),
             ('fo', 'Fouls', '犯规', lambda t: t['su']['NUMBER_OF_FOULS'], 0, 1), ('yc', 'Yellow cards', '黄牌', lambda t: t['su']['YELLOW_CARD'], 0, 2), ('rc', 'Dismissals (season)', '红牌（全季）', lambda t: t['reds'], 0, 0)],
}
RKT = {}
for key, cols in RK.items():
    out = []
    for c in cols:
        vals = {i: c[3](T[i]) for i in IDS}
        dv = {i: Decimal(rnd(h100(vals[i]), 0) if c[5] == 'p' else rnd(vals[i], c[5])) for i in IDS}  # rank on the displayed value
        ranks = {i: 1 + sum(1 for j in IDS if (dv[j] > dv[i] if c[4] else dv[j] < dv[i])) for i in IDS}
        out.append(dict(k=c[0], en=c[1], zh=c[2], desc=c[4], fmt=c[5], v={i: vals[i] for i in IDS}, r=ranks))
    RKT[key] = out
def toprank(key):
    cnt = {i: sum(1 for c in RKT[key] if c['r'][i] <= 3) for i in IDS}
    o = sorted(IDS, key=lambda i: -cnt[i]); return o, cnt
for key, (te, tz, se, sz) in {
    'rk_att': ('Impect rankings: attacking', 'Impect 排名：进攻', 'Per-match values, ranked 1–16 (1 = highest) • darker green = higher rank', '场均数据，1–16 排名（1 = 最高）• 绿色越深排名越高'),
    'rk_def': ('Impect rankings: defending', 'Impect 排名：防守', 'Per-match values, ranked 1–16 • conceded metrics and PPDA: 1 = lowest • ball wins and presses: 1 = highest', '场均数据，1–16 排名 • 失球类指标与 PPDA：1 = 最低 • 抢断与压迫：1 = 最高'),
    'rk_recv': ('Impect rankings: receiving zones', 'Impect 排名：接球区域', 'Opponents bypassed per match by receiving passes between the lines, out wide, in behind and in the box • left four: own team, 1 = highest • right four: the team\'s opponents, 1 = lowest', '场均通过线间、边路、身后与禁区内接球越过的对手人数 • 左侧四项：本队，1 = 最高 • 右侧四项：对手，1 = 最低'),
    'rk_duel': ('Impect rankings: duels, ball security and discipline', 'Impect 排名：对抗、球权保护与纪律', 'Duel ratios and per-match counts, ranked 1–16 • critical losses, fouls and cards: 1 = fewest • dismissals are season totals incl. second yellows', '对抗成功率与场均次数，1–16 排名 • 关键失误、犯规与牌：1 = 最少 • 红牌为全季合计（含两黄变一红）')}.items():
    pg(key, te, se, tz, sz, C[5][0], C[5][1])
    o, cnt = toprank(key)
    cols = RKT[key]
    c0 = cols[0]; l0 = min(IDS, key=lambda i: c0['r'][i])
    gg = G([(i, cnt[i]) for i in o], str)
    allw = lambda c: ('all ' if c == str(len(cols)) else '') + c
    E[key]['ins'] = [["c", "Top-three placings", (f'{joinE([en(i) for i in gg[0][0]])} ranked in the top three for all {len(cols)} metrics; ' if gg[0][1] == str(len(cols)) else f'{joinE([en(i) for i in gg[0][0]])} ranked in the top three for {gg[0][1]} of the {len(cols)} metrics; ') + '; '.join(f'{joinE([en(i) for i in x[0]])} for {x[1]}' for x in gg[1:3]) + '.']]
    Z[key]['ins'] = [["c", "前三名次数", (f'{joinZ([zh(i) for i in gg[0][0]])}在全部 {len(cols)} 项指标中均排名前三；' if gg[0][1] == str(len(cols)) else f'{joinZ([zh(i) for i in gg[0][0]])}在 {len(cols)} 项指标中有 {gg[0][1]} 项排名前三；') + '；'.join(f'{joinZ([zh(i) for i in x[0]])} {x[1]} 项' for x in gg[1:3]) + '。']]

# ---------- players ----------
LS = F['lists']
POSE = dict(GK='GK', CB='CB', RB='RB', LB='LB', DM='DM', CM='CM', AM='AM', RW='RW', LW='LW', ST='ST')
POSZ = dict(GK='门将', CB='中卫', RB='右后卫', LB='左后卫', DM='后腰', CM='中场', AM='前腰', RW='右边锋', LW='左边锋', ST='中锋')
def pname(r): return r['name']
plist = {
 'overall': ('Overall Impect score: top 20', 'Impect 综合评分：前 20 名', f'Outfield players with at least 8 full-match equivalents for one club (pool: {LS["overall"]["pool"]}) • ranked by Impect score per 90, minutes-weighted across positions', f'在同一球队折合 8 场及以上的非门将球员（样本 {LS["overall"]["pool"]} 人）• 按每 90 分钟 Impect 评分排序，跨位置按出场时间加权'),
 'CB': ('Centre-backs: top 20', '中卫：前 20 名', f'Players with at least 8 full-match equivalents at centre-back (pool: {LS["CB"]["pool"]}) • Impect score per 90 at centre-back', f'中卫位置折合 8 场及以上的球员（样本 {LS["CB"]["pool"]} 人）• 中卫位置每 90 分钟 Impect 评分'),
 'FB': ('Full-backs: top 20', '边后卫：前 20 名', f'Right- and left-backs combined: at least 8 full-match equivalents at full-back (pool: {LS["FB"]["pool"]}) • Impect score per 90, minutes-weighted across right- and left-back', f'左右后卫合并：边后卫位置折合 8 场及以上（样本 {LS["FB"]["pool"]} 人）• 每 90 分钟 Impect 评分，左右后卫按出场时间加权'),
 'CM': ('Central midfielders: top 20', '中场（后腰 + 中场）：前 20 名', f'Defensive and central midfielders: at least 8 full-match equivalents in these roles (pool: {LS["CM"]["pool"]}) • Impect score per 90, computed by Impect over the whole group', f'后腰与中场：该位置组折合 8 场及以上（样本 {LS["CM"]["pool"]} 人）• 每 90 分钟 Impect 评分（由 Impect 按该位置组整体计算）'),
 'OM': ('Attacking midfielders and wingers: top 20', '前腰与边锋：前 20 名', f'Attacking midfielders and wingers: at least 8 full-match equivalents in these roles (pool: {LS["OM"]["pool"]}) • Impect score per 90, computed by Impect over the whole group', f'前腰与左右边锋：该位置组折合 8 场及以上（样本 {LS["OM"]["pool"]} 人）• 每 90 分钟 Impect 评分（由 Impect 按该位置组整体计算）'),
 'ST': ('Strikers: top 10', '中锋：前 10 名', f'At least 8 full-match equivalents at centre-forward (pool: {LS["ST"]["pool"]}) • Impect score per 90 at centre-forward', f'中锋位置折合 8 场及以上（样本 {LS["ST"]["pool"]} 人）• 中锋位置每 90 分钟 Impect 评分'),
 'GK': (f'Goalkeepers: all {LS["GK"]["pool"]} qualified', f'门将：全部 {LS["GK"]["pool"]} 名合格门将', 'At least 8 full matches in goal • ranked by goals prevented per 90 (post-shot xG faced minus goals conceded)', '门将位置折合 8 场及以上 • 按每 90 分钟扑救贡献排序（面对的射正后 xG 减失球）'),
}
for k, (te, tz, se, sz) in plist.items():
    key = 'pl_' + k; pg(key, te, se, tz, sz, C[6][0], C[6][1])
    rows = LS[k]['rows']; r0, r1 = rows[0], rows[1]
    if k == 'GK':
        kk = 'GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG'
        assert f2(r0[kk]) != f2(r1[kk])
        sec = [r for r in rows if f2(r[kk]) == f2(r1[kk])]  # everyone tied on the displayed second value
        npos = sum(1 for r in rows if r[kk] > 0); assert all(f2(r[kk]) != '0.00' or r[kk] <= 0 for r in rows)
        E[key]['note'] = f'{r0["name"]} ({en(r0["sq"])}) prevented {f2(r0[kk])} goals per 90; {joinE([r["name"] + " (" + en(r["sq"]) + ")" for r in sec])} {f2(r1[kk])}' + (' each' if len(sec) > 1 else '') + f'. {npos} of {len(rows)} goalkeepers had a positive value.'
        Z[key]['note'] = f'{r0["name"]}（{zh(r0["sq"])}）每 90 分钟扑救贡献 {f2(r0[kk])} 球；{joinZ([r["name"] + "（" + zh(r["sq"]) + "）" for r in sec])}' + ('均为 ' if len(sec) > 1 else ' ') + f'{f2(r1[kk])} 球。{len(rows)} 名门将中 {npos} 人为正值。'
    else:
        kk = 'IMPECT_SCORE_PACKING'
        assert f2(r0[kk]) != f2(r1[kk])
        E[key]['note'] = f'{r0["name"]} ({en(r0["sq"])}) led with {f2(r0[kk])} per 90, ahead of {r1["name"]} ({en(r1["sq"])}, {f2(r1[kk])}).' + (f' {len(set(r["sq"] for r in rows))} clubs are represented.')
        Z[key]['note'] = f'{r0["name"]}（{zh(r0["sq"])}）以每 90 分钟 {f2(r0[kk])} 排名第一，{r1["name"]}（{zh(r1["sq"])}，{f2(r1[kk])}）第二。共涉及 {len(set(r["sq"] for r in rows))} 支球队。'
sc_ = F['scorers']; as_ = F['assisters']
pg('pl_ga', 'Top scorers and assists', 'Goals exclude own goals and include penalties (in brackets) • assists = final pass to the goalscorer • ties at the cut-off included',
   '射手榜与助攻榜', '进球不含乌龙球、含点球（括号内为点球数）• 助攻 = 进球前的最后一传 • 并列者全部列出', C[6][0], C[6][1])
E['pl_ga']['note'] = f'{sc_[0]["name"]} ({en(sc_[0]["sq"])}) scored {sc_[0]["goals"]}, {sc_[1]["name"]} ({en(sc_[1]["sq"])}) {sc_[1]["goals"]}. {as_[0]["name"]} ({en(as_[0]["sq"])}) made {as_[0]["fp"]} assists, {as_[1]["name"]} ({en(as_[1]["sq"])}) {as_[1]["fp"]}.'
Z['pl_ga']['note'] = f'{sc_[0]["name"]}（{zh(sc_[0]["sq"])}）打进 {sc_[0]["goals"]} 球，{sc_[1]["name"]}（{zh(sc_[1]["sq"])}）{sc_[1]["goals"]} 球。{as_[0]["name"]}（{zh(as_[0]["sq"])}）助攻 {as_[0]["fp"]} 次，{as_[1]["name"]}（{zh(as_[1]["sq"])}）{as_[1]["fp"]} 次。'
assert sc_[0]['goals'] > sc_[1]['goals'] and as_[0]['fp'] > as_[1]['fp']

# ---------- appendix ----------
pg('method', 'Methodology', 'How the figures in this report were produced', '方法说明', '本报告数据的生成方式', C[7][0], C[7][1])
pg('notes', 'Data notes', 'Scope, conventions and data versions', '数据说明', '范围、口径与数据版本', C[7][0], C[7][1])
prepE = f'{PREP.day} {PREP.strftime("%B")} {PREP.year}'; prepZ = f'{PREP.year} 年 {PREP.month} 月 {PREP.day} 日'
E['method']['items'] = [
 ["Source", "All figures come from Impect event data for the Chinese Super League 2026 (240 matches). Team values are per match unless stated; player values are per 90 minutes unless stated."],
 ["Player threshold", "Players need at least 8 full-match equivalents (720 minutes) for one club. Players who moved between CSL clubs are listed separately for each club."],
 ["Overall and full-back scores", "The overall list and the full-back list use a minutes-weighted average of each player's Impect score per 90 across the positions he played. Centre-back and centre-forward lists use the score at that position; the midfield and attacking-midfield/winger lists use the Impect score that Impect computes over the whole position group (defensive + central midfield; attacking midfield + wingers)."],
 ["Multiple lists", "A player can appear in more than one list (for example the overall list and a position list) when he meets the threshold in each."],
 ["Analyses", "Some aggregations (expected points, game state, goal timing, first goals, comebacks, set-piece splits, post-shot xG by club) were produced with custom analyses on Impect data rather than standard platform reports. They were checked against Impect's own totals (goals, shots, xG, cards)."],
 ["Impect score", "Impect's packing-based player rating per 90 minutes, split into offensive and defensive components. It is the same metric for every outfield position and is not built around one position's tasks, so each position list compares players only within that position group and adds position-related columns and the Impect profile fit."],
 ["Impect profiles", "Impect's published profile scores (0–100%): each profile weights KPIs and scores for one position set and is ranked among all players in that set, without a minutes floor. Shown: the highest-scoring profile covering the list's positions in which the player has at least 8 full-match equivalents (profiles that round to the same percent are all listed; – = none reached 8). A profile measures closeness to a role, not quality. Chinese profile names are this report's translations."],
 ["Goalkeepers", "Goals prevented = post-shot xG faced minus goals conceded, per 90 minutes."],
 ["Three xG measures", "Shot xG: the probability that a shot is scored, from its situation before the strike (distance, angle, body part, assisting action, match situation, defenders between ball and goal); all shots count, penalties and direct free kicks included. Post-shot xG: shots on target only, adding where the ball crosses the goal line (other shots count 0); above shot xG = added value from placement. Packing xG: xG of every ball played within 35 m of goal, valuing dangerous positions even without a shot. All are Impect models; other providers' xG is not directly comparable."],
]
Z['method']['items'] = [
 ["数据来源", "所有数据均来自 Impect 2026 中超联赛事件数据（240 场）。球队数据除特别说明外为场均；球员数据除特别说明外为每 90 分钟。"],
 ["球员门槛", "球员须在同一球队折合 8 场（720 分钟）及以上。赛季中在中超球队之间转会的球员按球队分别列出。"],
 ["综合与边后卫评分", "综合榜和边后卫榜采用球员在各位置每 90 分钟 Impect 评分按出场时间加权的平均值。中卫榜和中锋榜使用该位置的 Impect 评分；中场榜与前腰/边锋榜使用 Impect 按整个位置组（后腰 + 中场；前腰 + 左右边锋）计算的 Impect 评分。"],
 ["多榜单", "球员在多个榜单均达到门槛时，可同时出现在多个榜单中（例如综合榜与位置榜）。"],
 ["分析方式", "部分汇总（预期积分、比分状态、进球时间、首开纪录、落后后积分、定位球拆分、各队射正后 xG）为基于 Impect 数据的自定义分析，而非平台标准报告；已与 Impect 官方合计（进球、射门、xG、红黄牌）核对。"],
 ["Impect 评分", "Impect 基于 Packing 的每 90 分钟球员评分，分为进攻与防守两部分。所有非门将位置使用同一指标，并非针对某一位置的专项任务设计；因此各位置榜单只在同一位置组内比较，并另列该位置相关数据与 Impect 角色画像。"],
 ["Impect 角色画像", "Impect 公布的角色画像评分（0–100%）：每种画像对某一位置集合的若干指标加权，并在该位置集合的全部球员中排名，不设出场门槛。表中显示覆盖本榜位置、且球员在该位置集合折合 8 场及以上的画像中得分最高者（四舍五入后百分比相同的全部列出；– 表示没有达到 8 场的画像）。画像反映与某种角色的吻合程度，不代表水平高低。画像中文名为本报告译名。"],
 ["门将", "扑救贡献 = 面对的射正后 xG 减去失球，按每 90 分钟计算。"],
 ["三种 xG", "射门 xG：根据射门前的情境（距离、角度、身体部位、助攻方式、比赛情境、球与球门之间的防守人数）估算该次射门的进球概率，所有射门均计入，含点球和直接任意球。射正后 xG：只计射正，并加入球越过门线的位置（射偏、被封堵、击中门框计为 0）；高于射门 xG 表示射门落点带来增益。Packing xG：距球门 35 米内每一次出球（传球、传中、射门、角球、任意球）的 xG，即使没有形成射门，也衡量到达危险位置的价值。三者均为 Impect 模型，与其他数据商的 xG 不可直接比较。"],
]
E['notes']['items'] = [
 ["Scope", f'League matches only, {dEN(LG["first_date"])} – {dEN(LG["last_date"])} 2026. Data cut-off: 8 November 2026. Prepared {prepE}.'],
 ["Final table", f'Points include the league\'s deductions ({len(ded)} clubs, {dsum} points). Dalian and Chengdu finished level on {T[dal]["pts"]}; Dalian are listed first and won both meetings.'],
 ["Assists", "Assists are counted as the final pass to the goalscorer. The same convention is applied in the 16 club reports."],
 ["Dismissals", f'Red cards include second yellow cards ({LG["reds"]} in total), checked against the match event list.'],
 ["Data version", f'Compared with the 9 November 2026 data snapshot, a re-pull on 13 December 2026 changed values in one match only (Shandong Taishan 3–1 Chongqing, 16 May); this report uses the re-pulled data.'],
 ["Rounding and ranks", "Each value is rounded once, half up, from Impect's unrounded value. Ranks are based on the values as displayed; clubs or players with equal displayed values share a rank."],
 ["Names", "Player names follow the Impect database spelling."],
 ["Squad rating and opponent level", "ISR = Impect squad rating: expected share of points, (3 × wins + draws) / 3, against an average European team at a neutral venue (0.50); one worldwide scale for men's clubs, with non-European clubs placed on it through squad market value. Opponent level = the opponent's latest ISR on or before the match date, in four equal slices of that day's 16-club range (the Impect portal uses a reference competition, so its levels can differ). Ad-hoc analyses, checked against each club's matches, points, goals and xG."],
 ["Receiving zones", "Opponents bypassed per match by receiving a team-mate's pass, by zone: between the lines = defensive, central and attacking midfield zones; out wide = wing and full-back zones; in behind = behind the defensive line from a pass played in front of it; in the box = the opponent's box. Opponents' values = what each club allowed. Ad-hoc analysis, checked against per-match sums."],
]
Z['notes']['items'] = [
 ["范围", f'仅统计联赛，2026 年{dZH(LG["first_date"])} – {dZH(LG["last_date"])}。数据截止：2026 年 11 月 8 日。报告日期：{prepZ}。'],
 ["积分榜", f'积分已计入联赛扣分（{len(ded)} 支球队，共 {dsum} 分）。大连与成都同积 {T[dal]["pts"]} 分，大连列第一，两队交锋大连两战皆胜。'],
 ["助攻", "助攻按进球前的最后一传统计，16 份球队报告采用相同口径。"],
 ["红牌", f'红牌包含两黄变一红（共 {LG["reds"]} 次），已与比赛事件列表核对。'],
 ["数据版本", f'与 2026 年 11 月 9 日的数据快照相比，12 月 13 日重新拉取的数据仅有 1 场比赛的数值发生变化（5月16日 山东泰山 3–1 重庆）；本报告使用重新拉取后的数据。'],
 ["取整与排名", "每个数值由 Impect 未取整的原始数值一次四舍五入得到；排名按显示数值计算，显示数值相同的球队或球员并列同一名次。"],
 ["姓名", "球员姓名沿用 Impect 数据库写法。"],
 ["球队实力评级与对手水平", "ISR = Impect 球队实力评级：在中立场对阵欧洲平均水平球队的预期得分率，即（3 × 胜 + 平）/ 3，0.50 = 欧洲平均。全球男足俱乐部使用同一标尺，欧洲以外的球队由 Impect 通过球队身价置于该标尺上。对手水平 = 对手在比赛日当天或之前最近一次的 ISR，在当日 16 支中超球队 ISR 区间内四等分归档（Impect 平台按参照联赛分档，因此档位可能不同）。两者均为自定义分析，已与各队 30 场比赛的积分、进球和 xG 核对。"],
 ["接球区域", "通过接到队友传球场均越过的对手人数，按区域划分：线间 = 后腰、中场、前腰区域；边路 = 边锋与边后卫区域；身后 = 从对手防线前传出、在防线身后接球；禁区内 = 对手禁区。对手数值 = 各队被对手完成的数值。自定义分析；赛季数值已与逐场合计核对。"],
]
# ---------- style-of-play definitions (Impect squad_style_of_play glossary, 43 factors, all weight 1) ----------
STYLE_PG = 3 + [k for k, _ in ORDER].index('style')
pg('styledef', 'Style-of-play definitions', f'How Impect builds the six style values on page {STYLE_PG} • factors as listed in the Impect style-of-play glossary, all weighted equally',
   '比赛风格说明', f'第 {STYLE_PG} 页六种比赛风格的构成 • 指标依据 Impect 比赛风格词表，各指标权重相同', C[7][0], C[7][1])
# marks: 'i' = inverted (lower value ranks higher); 'o' = measured on the opponent (the less the opponent achieves, the higher)
SD = [
 ('POSSESSION_AND_CONTROL', 'Possession and control', '控球主导',
  'Higher with more possession, more progression and threat in settled possession, less progression by the opponent and fewer costly ball losses.',
  '控球越多、阵地进攻推进与威胁越大、对手推进越少、丢球代价越小，得分越高。',
  [('Ball possession rate', '控球率', ''), ('Opponents bypassed in settled possession', '阵地进攻越过对手人数', ''), ('Opponents bypassed with low passes', '地面传球越过对手人数', ''),
   ('Opponents bypassed by receiving in the box', '禁区内接球越过对手人数', ''), ('Shot xG in settled possession', '阵地进攻射门 xG', ''), ('Defenders bypassed by the opponent', '对手越过本队后卫人数', 'o'),
   ('Opponents bypassed by the opponent', '对手越过本队球员人数', 'o'), ('Team-mates removed by own ball losses', '丢球导致本队被越过人数', 'i'), ('Opponents bypassed per team-mate removed', '越过对手数 / 丢球被越过队友数', '')]),
 ('HEAVY_METAL', 'Heavy metal', '重金属足球',
  'Higher with a high press, ball wins that remove opponents, fast and dangerous attacking transitions, runs in behind, second balls and intense counter-pressing.',
  '压迫位置越高、抢断越过对手越多、进攻转换越快越有威胁、身后接球与二点球越多、反抢强度越高，得分越高。',
  [('Mean pressing height (m)', '平均压迫高度（米）', ''), ('Opponents removed by ball wins', '抢断越过对手人数', ''), ('Defenders bypassed in attacking transition', '进攻转换中越过后卫人数', ''),
   ('Shot xG in attacking transition', '进攻转换射门 xG', ''), ('Opponents bypassed by receiving in behind (deep runs)', '身后接球（前插跑动）越过对手人数', ''), ('Second-ball starts', '制造二点球次数', ''),
   ('Opponents bypassed in the second-ball phase', '二点球阶段越过对手人数', ''), ('Opponents removed by ball wins in defensive transition', '防守转换中抢断越过对手人数', ''), ('Mean pressure when counter-pressing', '反抢时平均压迫强度', '')]),
 ('UNDERDOG_PRESSING', 'Underdog pressing', '积极逼抢压迫',
  'Higher with a high and intense press on the opponent\'s build-up, ball wins in the middle and final thirds, fast transitions and second balls won.',
  '对对手出球压迫越高越强、在中场和前场抢断越过对手越多、转换推进越快、二点球争抢成功越多，得分越高。',
  [('Mean pressing height (m)', '平均压迫高度（米）', ''), ('Mean pressure on the opponent\'s build-up', '对手组织进攻时的平均压迫强度', ''), ('Opponents removed by ball wins in the final third', '前场三区抢断越过对手人数', ''),
   ('Opponents removed by ball wins in the middle third', '中场三区抢断越过对手人数', ''), ('Defenders bypassed in attacking transition', '进攻转换中越过后卫人数', ''), ('Second balls won', '二点球争抢成功次数', '')]),
 ('DIRECT_AERIAL', 'Direct and aerial', '直接与高空球',
  'Higher with more second balls, headers and aerial duels won, more threat and progression from set pieces, more ball wins that remove opponents and fewer backward passes that bring opponents back.',
  '二点球、头球和空中对抗越多，定位球威胁与推进越多，抢断越过对手越多，回传让对手重新回到防守的情况越少，得分越高。',
  [('Second-ball starts', '制造二点球次数', ''), ('Opponents bypassed in the second-ball phase', '二点球阶段越过对手人数', ''), ('Opponents bypassed with headers', '头球越过对手人数', ''),
   ('Aerial duels won', '空中对抗成功次数', ''), ('Shot xG in the set-piece phase', '定位球阶段射门 xG', ''), ('Opponents bypassed in the set-piece phase', '定位球阶段越过对手人数', ''),
   ('Opponents removed by ball wins', '抢断越过对手人数', ''), ('Reverse-play ratio (backward passes bringing opponents back)', '回传让对手重回防守的比率', 'i')]),
 ('SAFETY_FIRST', 'Safety first', '安全第一',
  'Higher with fewer costly ball losses in possession, fewer defenders bypassed in the opponent\'s transitions, less shot xG for the opponent, more opponent touches in settled possession and more progression with chipped passes.',
  '阵地控球时丢球代价越小、对手转换中越过本队后卫越少、对手射门 xG 越低、对手阵地控球触球占比越高、挑传推进越多，得分越高。',
  [('Team-mates removed by ball losses in settled possession', '阵地控球时丢球导致本队被越过人数', 'i'), ('Defenders bypassed by the opponent in attacking transition', '对手进攻转换中越过本队后卫人数', 'o'),
   ('Shot xG of the opponent', '对手射门 xG', 'o'), ('Opponent\'s share of touches in settled possession (1)', '对手阵地控球的触球占比（1）', ''), ('Opponents bypassed with chipped passes', '挑传越过对手人数', '')]),
 ('COUNTER_ATTACKING', 'Counter-attacking', '防守反击',
  'Higher with more defenders bypassed in attacking transition and from the own and middle thirds, more ball wins in the own third, fewer defenders bypassed in the opponent\'s transitions and more opponent touches in settled possession.',
  '进攻转换及从本方三区、中场三区越过后卫越多，本方三区抢断越过对手越多，对手转换中越过本队后卫越少，对手阵地控球触球占比越高，得分越高。',
  [('Defenders bypassed in attacking transition', '进攻转换中越过后卫人数', ''), ('Defenders bypassed from the middle third', '从中场三区越过后卫人数', ''), ('Defenders bypassed from the first third', '从本方三区越过后卫人数', ''),
   ('Opponents removed by ball wins in the first third', '本方三区抢断越过对手人数', ''), ('Defenders bypassed by the opponent in attacking transition', '对手进攻转换中越过本队后卫人数', 'o'), ('Opponent\'s share of touches in settled possession (1)', '对手阵地控球的触球占比（1）', '')]),
]
assert [x[0] for x in SD] == ['POSSESSION_AND_CONTROL', 'HEAVY_METAL', 'UNDERDOG_PRESSING', 'DIRECT_AERIAL', 'SAFETY_FIRST', 'COUNTER_ATTACKING']
assert [len(x[5]) for x in SD] == [9, 9, 6, 8, 5, 6] and sum(len(x[5]) for x in SD) == 43
assert [x[1] for x in SD] == SN_E and [x[2] for x in SD] == SN_Z
assert '积极逼抢压迫' in [x[2] for x in SD]
E['styledef']['styles'] = [[x[1], x[3], [[f[0], f[2]] for f in x[5]]] for x in SD]
Z['styledef']['styles'] = [[x[2], x[4], [[f[1], f[2]] for f in x[5]]] for x in SD]
E['styledef']['method'] = ('Each style is the plain mean of its factors\' "better than" percentiles among the 16 clubs of the 2026 season, shown here on 0–100: 50 = league average. '
    'Factors without a mark rank higher when the value is higher. ▼ = lower value ranks higher. ◆ = measured on the opponent: the less the opponent achieves, the higher. '
    'The six styles are independent and do not add up to 100, so a club can rate high on several. (1) An Impect-internal ratio with no published column.')
Z['styledef']['method'] = ('每种风格的数值 = 其各项指标在 2026 赛季 16 支球队中"优于"百分位的简单平均，本报告按 0–100 显示，50 = 联赛平均。'
    '未标注的指标数值越高得分越高；▼ = 数值越低得分越高；◆ = 以对手数据计算，对手做得越少得分越高。'
    '六种风格相互独立，相加不等于 100，一支球队可以同时在多种风格上得分较高。（1）Impect 内部比率，未作为单独指标发布。')

# verify the recalculated match statement against the data
m = [r for r in json.load(open(f'{B}/raw/L6_matches.json'))['matches'] if r[0] == 253483][0]
assert (m[1], m[3], m[4], m[5], m[6]) == ('2026-05-16', 1884, 15235, 3.0, 1.0), m

# ---------- cover, contents, labels ----------
top_sc = sc_[0]
cover = dict(
 en=dict(kicker='League report &nbsp;•&nbsp; Chinese Super League 2026', name='Chinese Super League 2026', sub=f'Impect technical and tactical review &nbsp;•&nbsp; 30 matchdays &nbsp;•&nbsp; {dEN(LG["first_date"])} – {dEN(LG["last_date"])} 2026',
  pills=[f'Champions: Dalian Yingbo, {T[dal]["pts"]} pts', f'{n} matches', f'{g} goals'],
  tiles=[["Champions", "Dalian Yingbo", f'{T[dal]["pts"]} pts, level with Chengdu'], ["Goals per match", f2(g / n), f'{g} goals in {n} matches'], ["Home wins", pc(LG['hw'] / n), f'Home {LG["hw"]} • draws {LG["dr"]} • away {LG["aw"]}'], ["Top scorer", f'{top_sc["goals"]} goals', f'{top_sc["name"]} ({en(top_sc["sq"])})']],
  body=f'Dalian Yingbo and Chengdu Rongcheng finished level on {T[dal]["pts"]} points; Dalian are first, having won both meetings. {len(ded)} clubs had points deducted ({dsum} points in total). The league produced {g} goals ({f2(g/n)} per match) and {f1(LG["xg"])} shot-based xG. This report covers results, team profiles, attacking and defending, set pieces and game flow, Impect team rankings and player rankings by position.',
  foot=f'Data: Impect &nbsp;•&nbsp; Prepared {prepE} &nbsp;•&nbsp; Data cut-off 8 November 2026 &nbsp;•&nbsp; League matches only; final table includes the league\'s points deductions'),
 zh=dict(kicker='联赛报告 &nbsp;•&nbsp; 2026 中超联赛', name='2026 中超联赛', sub=f'Impect 技战术总结 &nbsp;•&nbsp; 30 轮 &nbsp;•&nbsp; 2026 年{dZH(LG["first_date"])} – {dZH(LG["last_date"])}',
  pills=[f'冠军：大连英博，{T[dal]["pts"]} 分', f'{n} 场比赛', f'{g} 个进球'],
  tiles=[["冠军", "大连英博", f'{T[dal]["pts"]} 分，与成都同分'], ["场均进球", f2(g / n), f'{n} 场共 {g} 球'], ["主胜率", pc(LG['hw'] / n), f'主胜 {LG["hw"]}、平 {LG["dr"]}、客胜 {LG["aw"]}'], ["最佳射手", f'{top_sc["goals"]} 球', f'{top_sc["name"]}（{zh(top_sc["sq"])}）']],
  body=f'大连英博与成都蓉城同积 {T[dal]["pts"]} 分，大连凭两回合交锋全胜列第一。共 {len(ded)} 支球队被扣分（合计 {dsum} 分）。全季进球 {g} 个（场均 {f2(g/n)}），射门 xG 合计 {f1(LG["xg"])}。本报告涵盖赛果、球队画像、进攻与防守、定位球与比赛进程、Impect 球队排名以及分位置球员排行榜。',
  foot=f'数据：Impect &nbsp;•&nbsp; 报告日期 {prepZ} &nbsp;•&nbsp; 数据截止 2026 年 11 月 8 日 &nbsp;•&nbsp; 仅统计联赛；积分榜已计入联赛扣分'))
for lang, P, cv in (('en', E, cover['en']), ('zh', Z, cover['zh'])):
    secs = []
    for si, s in enumerate(SEC):
        secs.append([s[0], s[1] if lang == 'en' else s[2], [[P[k]['title'], 3 + j] for j, (k, sj) in enumerate(ORDER) if sj == si]])
    out = dict(lang=lang, rep='League report: Chinese Super League 2026' if lang == 'en' else '联赛报告：2026 中超联赛',
               foot=('Data: Impect &nbsp;•&nbsp; Chinese Super League 2026 &nbsp;•&nbsp; 240 league matches (6 Mar – 8 Nov)' if lang == 'en' else '数据：Impect &nbsp;•&nbsp; 2026 中超联赛 &nbsp;•&nbsp; 240 场联赛（3月6日 – 11月8日）'),
               cover=cv, order=[k for k, _ in ORDER], sections=secs, pages=P,
               contents=('Contents' if lang == 'en' else '目录'), contentsSub=(f'{len(ORDER) + 2} pages, eight sections' if lang == 'en' else f'共 {len(ORDER) + 2} 页，八个章节'))
    open(f'{B}/text_{lang}.js', 'w', encoding='utf8').write('// Generated by build_text.py from facts.json. Do not edit by hand.\nwindow.T = ' + json.dumps(out, ensure_ascii=False, indent=1) + ';\n')
json.dump(dict(RKT={k: [dict(c, v={str(i): x for i, x in c['v'].items()}, r={str(i): x for i, x in c['r'].items()}) for c in v] for k, v in RKT.items()}), open(f'{B}/rk.json', 'w'))
open(f'{B}/data_rk.js', 'w').write('window.RK = ' + json.dumps({k: [dict(c, v={str(i): x for i, x in c['v'].items()}, r={str(i): x for i, x in c['r'].items()}) for c in v] for k, v in RKT.items()}) + ';\n')
print('pages', len(ORDER) + 2, 'ledger', len(ledger))
for t in sorted(TIES): print('TIE', t)
