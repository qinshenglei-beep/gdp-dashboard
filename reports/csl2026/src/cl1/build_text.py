# Generate text_zh.js for the China League One 2026 sample-edition report. Every number is interpolated from facts.json
# (produced by build_facts.py); no figure is typed by hand. Sample basis: Impect has 162 of the 240 scheduled matches, so team
# values are per match over each club's own sample and no league table is shown. Adapted from ../league/build_text.py.
import json, os, datetime, inspect
from decimal import Decimal, ROUND_HALF_UP
B = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(f'{B}/facts.json'))
T = {int(k): v for k, v in F['teams'].items()}
IDS = F['ids']; LG = F['league']; NM = F['nm']; NS = F['nsched']; FLOOR = F['floor']
ZS = {int(k): v for k, v in F['zs'].items()}
PREP = datetime.date.today()
READ = datetime.date.fromtimestamp(os.path.getmtime(f'{B}/raw/D_players.json'))   # date the ISR values were pulled from Impect
JD = 17818   # Shanghai Jiading Huilong: 8 sample matches, marked with * in every chart and table
assert T[JD]['P'] == min(T[i]['P'] for i in IDS) == 8

# ---------- helpers ----------
TIES = set()
def order(fn, desc=True):
    vals = [(i, fn(T[i])) for i in IDS]
    o = sorted(vals, key=lambda x: (-x[1] if desc else x[1]))
    ln = inspect.stack()[1].lineno
    for a, b, tag in ((0, 1, 'top'), (1, 2, 'second'), (-1, -2, 'bottom')):
        if abs(round(o[a][1], 2) - round(o[b][1], 2)) < 1e-9: TIES.add((ln, tag, ZS[o[a][0]], ZS[o[b][0]], round(o[a][1], 3)))
        elif rnd(o[a][1], 1) == rnd(o[b][1], 1): TIES.add((ln, tag + '@1dp', ZS[o[a][0]], ZS[o[b][0]], round(o[a][1], 3)))
    return o
def rnd(x, d): return format((x if isinstance(x, Decimal) else Decimal(repr(float(x)))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP), 'f')
def fx(v, d, plus=False):
    s = rnd(abs(v), d); nz = s.strip('0.') != ''
    return ('−' if v < 0 and nz else '+' if plus and v > 0 and nz else '') + s
def f1(x): return rnd(x, 1)
def f2(x): return rnd(x, 2)
def h100(x): return Decimal(repr(float(x))) * 100
def pc(x): return rnd(h100(x), 0) + '%'
def zh(i): return ZS[i] + ('*' if i == JD else '')
def dZH(s): d = datetime.date.fromisoformat(s); return f'{d.month}月{d.day}日'
def joinZ(a): return '、'.join(a)
def leaders(fn, desc=True):
    o = order(fn, desc); top = o[0][1]
    return [i for i, v in o if abs(v - top) < 1e-9], top
pm = lambda k: (lambda t: t[k] / t['P'])
def G(o, disp):
    out = []
    for i, v in o:
        d = disp(v)
        if out and out[-1][1] == d: out[-1][0].append(i)
        else: out.append([[i], d])
    return out
def gZ(g, each='各 '): return f'{joinZ([zh(i) for i in g[0]])}（{each if len(g[0]) > 1 else ""}{g[1]}）'
p1d = lambda v: rnd(h100(v), 1) + '%'
i0 = lambda v: rnd(v, 0)

Z = {}
def ins(key, items): Z[key]['ins'] = [[a[0], a[1], a[2]] for a in items]
def pg(key, t, s, crumb): Z[key] = dict(title=t, sub=s, crumb=crumb)
SEC = [("01", "样本与赛季概览"), ("02", "球队画像"), ("03", "进攻"), ("04", "防守"), ("05", "定位球与比赛进程"), ("06", "Impect 球队排名"), ("07", "球员排行榜"), ("08", "附录")]
C = {k: s[1] for k, s in enumerate(SEC)}
n, g = LG['n'], LG['goals']
assert n == NM == 162 and NS == 240

# ---------- sample coverage ----------
S = {i: T[i]['sample'] for i in IDS}
nmin, nmax = min(S[i]['n'] for i in IDS), max(S[i]['n'] for i in IDS)
lo_n = [i for i in IDS if S[i]['n'] == nmin]; hi_n = [i for i in IDS if S[i]['n'] == nmax]
dI = order(lambda t: round(float(rnd(t['sample']['opp_isr_s'], 3)) - float(rnd(t['sample']['opp_isr_all'], 3)), 3))
gIh, gIl = G(dI, lambda v: fx(v, 3, True)), G(list(reversed(dI)), lambda v: fx(v, 3, True))
mdz = [k + 1 for k, v in enumerate(F['md_n']) if v == min(F['md_n'])]; mdx = [k + 1 for k, v in enumerate(F['md_n']) if v == max(F['md_n'])]
pg('sample', '数据样本：162 / 240 场', f'Impect 现有 2026 中甲联赛 {NS} 场中的 {n} 场比赛数据（{pc(n / NS)}）• 各队样本场次、主客场分布与对手强度 • 本报告所有球队数据均基于各队自己的样本场次', C[0])
ins('sample', [
 ["c", "样本覆盖", f'{NS} 场联赛中，Impect 有 {n} 场的完整数据，{NS - n} 场暂无数据。缺失比赛分布在全部 30 轮：每轮样本 {min(F["md_n"])}–{max(F["md_n"])} 场（第 {"、".join(map(str, mdz))} 轮最少，第 {"、".join(map(str, mdx))} 轮最多）。缺失原因 Impect 尚未确认。'],
 ["c", "各队样本场次", f'各队样本 {nmin}–{nmax} 场（满额 30 场）。最多：{joinZ([zh(i) for i in hi_n])}（{nmax} 场）；最少：{joinZ([zh(i) for i in lo_n])}（{nmin} 场，主场 {S[JD]["nh"]}、客场 {S[JD]["na"]}）。图表中嘉定以 * 标注。'],
 ["c", "对手强度", f'样本内对手平均 ISR 与全部 30 个赛程对手平均 ISR 之差（三位小数）：最高{gZ(gIh[0])}，最低{gZ(gIl[0])}。正值表示样本内对手平均较强。']])

# ---------- expected points ----------
xgL, xgV = leaders(pm('xg')); xgaL, xgaV = leaders(pm('xga'), False)
dif = order(lambda t: float(f2(t['raw'] / t['P'])) - float(f2(t['xpts'] / t['P'])))
oxg, oxga = order(pm('xg')), order(pm('xga'), False)
pg('xpts', '场均积分、预期积分与 xG', '场均射门 xG 与被 xG • 场均预期积分（xPts）= 每场基于射门 xG 的 Impect 预期积分的平均 • 与样本场均积分对比', C[0])
ins('xpts', [
 ["c", "xG 最高", f'{joinZ([zh(i) for i in xgL])}场均射门 xG 最高（{f2(xgV)}），{zh(oxg[1][0])}（{f2(oxg[1][1])}）和{zh(oxg[2][0])}（{f2(oxg[2][1])}）次之。'],
 ["c", "被 xG 最低", f'{joinZ([zh(i) for i in xgaL])}场均被 xG 最低（{f2(xgaV)}），其次是{zh(oxga[1][0])}（{f2(oxga[1][1])}）。{zh(oxga[-1][0])}最高（{f2(oxga[-1][1])}）。'],
 ["c", "积分与 xPts", f'按场均计，{zh(dif[0][0])}积分比 xPts 多 {fx(dif[0][1], 2)} 分，{zh(dif[1][0])}多 {fx(dif[1][1], 2)} 分。{zh(dif[-1][0])}（{fx(dif[-1][1], 2, True)}）和{zh(dif[-2][0])}（{fx(dif[-2][1], 2, True)}）低于 xPts 最多。']])
assert dif[0][1] > dif[1][1] and dif[-1][1] < dif[-2][1] < 0

# ---------- league in numbers (sample) ----------
sc0 = LG['sc'][0]
pg('numbers', '样本比赛数据总览', f'样本 {n} 场 • 赛果、进球与比分 • 不代表全季 {NS} 场', C[0])
ins('numbers', [
 ["c", "赛果", f'样本 {n} 场中，主胜 {LG["hw"]} 场（{pc(LG["hw"]/n)}），平局 {LG["dr"]} 场（{pc(LG["dr"]/n)}），客胜 {LG["aw"]} 场（{pc(LG["aw"]/n)}）。'],
 ["c", "进球", f'共 {g} 球，场均 {f2(g/n)} 球：主队 {LG["hgoals"]} 球，客队 {LG["agoals"]} 球。乌龙球 {fx(LG["og"], 0)} 个，点球进球 {fx(LG["pens"][0], 0)} 个。'],
 ["c", "比分", f'最常见比分为 {sc0[0].replace("-","–")}（{sc0[1]} 场）。双方均有进球 {LG["btts"]} 场（{pc(LG["btts"]/n)}），总进球 3 个及以上 {LG["o25"]} 场，0–0 {LG["nil"]} 场。']])
assert LG['sc'][0][1] > LG['sc'][1][1]

# ---------- style ----------
SN_Z = ["控球主导", "重金属足球", "积极逼抢压迫", "直接与高空球", "安全第一", "防守反击"]
st_lead = [leaders(lambda t, k=k: float(rnd(h100(t['style'][k]), 0))) for k in range(6)]
pg('style', '比赛风格', 'Impect 比赛风格匹配度，0–100（50 = 联赛平均）• 基于各队样本场次 • 一支球队可同时在多种风格上得分较高', C[1])
def stl(k): L_, v = st_lead[k]; return f'{SN_Z[k]}：{joinZ([zh(i) for i in L_])}（{rnd(v, 0)}）'
ins('style', [["c", "最高：控球、重金属", f'{stl(0)}。{stl(1)}。'], ["c", "最高：逼抢、直接", f'{stl(2)}。{stl(3)}。'], ["c", "最高：安全、反击", f'{stl(4)}。{stl(5)}。']])

# ---------- formations ----------
fm = LG['forms']; ns = LG['n_start']
back5 = sum(v for k, v in fm.items() if k.startswith('5'))
fl = list(fm)
top_form = fl[0]; assert fm[fl[0]] > fm[fl[1]] > fm[fl[2]]
fz = lambda f: f.replace(' (flat)', '（平行）').replace(' (diamond)', '（菱形）')
sh_ = order(lambda t: max(t['form'].values()) / t['P'])
sameL = [i for i, v in sh_ if abs(v - sh_[0][1]) < 1e-9]
b5c = [i for i in IDS if all(k.startswith('5') for k in T[i]['form_full'])]; b4c = [i for i in IDS if not any(k.startswith('5') for k in T[i]['form_full'])]
assert all(sum(T[i]['form_full'].values()) == T[i]['P'] for i in IDS)
pg('forms', '首发阵型', f'样本中的 {ns} 个首发阵容（{n} 场 × 2）• 联赛合计及各队最常用的三种首发阵型', C[1])
ins('forms', [
 ["c", "最常用", f'{fz(top_form)} 作为首发阵型出现 {fm[top_form]} 次（占 {pc(fm[top_form]/ns)}），其次为 {fz(fl[1])}（{fm[fl[1]]} 次）和 {fz(fl[2])}（{fm[fl[2]]} 次）。'],
 ["c", "五后卫", f'五后卫阵型共首发 {back5} 次（{pc(back5/ns)}）。' + (f'样本中全部以五后卫首发的球队：{joinZ([zh(i) for i in b5c])}；' if b5c else '没有球队在样本中全部以五后卫首发；') + (f'全部以四后卫首发的球队：{joinZ([zh(i) for i in b4c])}。' if b4c else '也没有球队全部以四后卫首发。')],
 ["c", "阵型最固定", joinZ([zh(i) + '（' + str(max(T[i]['form'].values())) + ' / ' + str(T[i]['P']) + ' 场）' for i in sameL]) + f'最常用首发阵型占样本场次的比例最高（{pc(sh_[0][1])}）。']])

# ---------- possession & territory ----------
sc = lambda k: (lambda t: t['sc'][k])
po = order(sc('RATIO_BALL_POSSESSION')); ti = order(sc('FIELD_TILT')); pa = order(sc('RATIO_PASSING_ACCURACY'))
pg('poss', '控球与场地控制', '控球率、进攻三区传球占比与传球成功率 • 样本场均 • 联赛排名，1 = 最高', C[1])
ins('poss', [
 ["c", "控球率", f'{zh(po[0][0])}控球率最高（{pc(po[0][1])}），{zh(po[1][0])}其次（{pc(po[1][1])}）。{zh(po[-1][0])}最低（{pc(po[-1][1])}）。'],
 ["c", "进攻三区传球占比", f'{zh(ti[0][0])}（{pc(ti[0][1])}）和{zh(ti[1][0])}（{pc(ti[1][1])}）进攻三区传球占比最高；{zh(ti[-1][0])}最低（{pc(ti[-1][1])}）。'],
 ["c", "传球成功率", f'{zh(pa[0][0])} {rnd(h100(pa[0][1]), 1)}%，{zh(pa[1][0])} {rnd(h100(pa[1][1]), 1)}%。最低为{zh(pa[-1][0])}（{rnd(h100(pa[-1][1]), 1)}%）。']])

# ---------- phase shares ----------
ph = lambda k: (lambda t: t['phase'][k])
gi, ga_, go = G(order(ph('touchesAtPhaseInPossessionShare')), p1d), G(order(ph('touchesAtPhaseAttackingTransitionShare')), p1d), G(order(ph('opponentTouchesAtPhaseInPossessionShare')), p1d)
pg('phase', '比赛阶段分布', '各队样本比赛中全部触球按阶段的占比 • 本队阵地进攻与进攻转换、对手阵地进攻与进攻转换、二点球与定位球（双方合计）', C[1])
ins('phase', [
 ["c", "本队阵地进攻", f'本队阵地进攻触球占比最高：{gZ(gi[0])}，其次{gZ(gi[1])}。最低：{gZ(gi[-1])}。'],
 ["c", "本队进攻转换", f'进攻转换触球占比最高：{gZ(ga_[0])}。最低：{gZ(ga_[-1])}。'],
 ["c", "对手阵地进攻", f'对手阵地进攻触球占比最高的是对阵{gZ(go[0])}，最低的是对阵{gZ(go[-1])}。']])

# ---------- progression ----------
su = lambda k: (lambda t: t['su'][k])
by = order(su('BYPASSED_OPPONENTS')); bd = order(su('BYPASSED_DEFENDERS')); sb = order(su('SUFFERED_BYPASSED_OPPONENTS'), False)
lp = order(lambda t: t['su']['BYPASSED_OPPONENTS_BY_ACTION_LOW_PASS'] / t['su']['BYPASSED_OPPONENTS'])
dr_ = order(su('BYPASSED_OPPONENTS_BY_ACTION_DRIBBLE'))
ACT = ['LOW_PASS', 'CHIPPED_PASS', 'DIAGONAL_PASS', 'DRIBBLE', 'HIGH_CROSS', 'LOW_CROSS', 'SHORT_AERIAL_PASS', 'HEADER']
for i in IDS: assert max(ACT, key=lambda a: T[i]['su']['BYPASSED_OPPONENTS_BY_ACTION_' + a]) == 'LOW_PASS'
pg('prog', '推进：越过对手人数', 'Packing：场均通过传球和带球越过的对手人数，按动作类型拆分 • 场均越过后卫人数', C[2])
ins('prog', [
 ["c", "越过对手人数", f'{zh(by[0][0])}（{f1(by[0][1])}）和{zh(by[1][0])}（{f1(by[1][1])}）场均越过对手人数最多；{zh(by[-1][0])}最少（{f1(by[-1][1])}）。'],
 ["c", "越过后卫人数", f'{zh(bd[0][0])}场均越过后卫人数最多（{f1(bd[0][1])}），{zh(bd[1][0])}其次（{f1(bd[1][1])}）。最少为{zh(bd[-1][0])}（{f1(bd[-1][1])}）。'],
 ["c", "按动作", f'各队越过对手人数中，地面传球占比均为最大，从{zh(lp[-1][0])}的 {pc(lp[-1][1])} 到{zh(lp[0][0])}的 {pc(lp[0][1])}。带球越过最多：{zh(dr_[0][0])}（场均 {f1(dr_[0][1])}）。']])

# ---------- suffered progression ----------
sbd = order(su('SUFFERED_BYPASSED_DEFENDERS'), False)
net = order(lambda t: t["su"]["BYPASSED_OPPONENTS"] - t["su"]["SUFFERED_BYPASSED_OPPONENTS"])
pg('suffer', '对手的推进', '场均被对手越过的球员人数与后卫人数 • 排名 1 = 被越过最少', C[3])
ins('suffer', [
 ["c", "被越过人数最少", f'对阵{zh(sb[0][0])}（{f1(sb[0][1])}）和{zh(sb[1][0])}（{f1(sb[1][1])}）时，对手场均越过人数最少；对阵{zh(sb[-1][0])}时最多（{f1(sb[-1][1])}）。'],
 ["c", "后卫被越过最少", f'{zh(sbd[0][0])}场均后卫被越过人数最少（{f1(sbd[0][1])}），{zh(sbd[1][0])}其次（{f1(sbd[1][1])}）。最多：{zh(sbd[-1][0])}（{f1(sbd[-1][1])}）。'],
 ["c", "差值", f'场均越过人数差（本队减对手）从{zh(net[0][0])}的 {fx(net[0][1], 1, True)} 到{zh(net[-1][0])}的 {fx(net[-1][1], 1, True)}。']])

# ---------- xG by phase ----------
PHK = ['IN_POSSESSION', 'ATTACKING_TRANSITION', 'SECOND_BALL', 'SET_PIECE']
def phase_page(key, fld, gfld, desc, title, sub, sec):
    pg(key, title, sub, C[sec])
    lg_tot = {k: sum(T[i][fld][k] for i in IDS) for k in PHK}; tot = sum(lg_tot.values())
    a = [G(order(lambda t, k=k: t[fld][k] / t['P'], desc), f2) for k in PHK]
    gl = {k: sum(T[i][gfld][k] for i in IDS) for k in PHK}
    Z_ = [["c", "联赛分布", f'样本联赛 xG 按阶段：阵地进攻 {pc(lg_tot["IN_POSSESSION"]/tot)}、进攻转换 {pc(lg_tot["ATTACKING_TRANSITION"]/tot)}、定位球 {pc(lg_tot["SET_PIECE"]/tot)}、二点球 {pc(lg_tot["SECOND_BALL"]/tot)}。对应进球 {fx(gl["IN_POSSESSION"], 0)}、{fx(gl["ATTACKING_TRANSITION"], 0)}、{fx(gl["SET_PIECE"], 0)}、{fx(gl["SECOND_BALL"], 0)} 个。'],
          ["c", "阵地进攻与转换", f'场均阵地进攻 {"xG 最高" if desc else "被 xG 最低"}：{gZ(a[0][0])}；进攻转换：{gZ(a[1][0])}。'],
          ["c", "定位球与二点球", f'场均定位球 {"xG 最高" if desc else "被 xG 最低"}：{gZ(a[3][0])}；二点球：{gZ(a[2][0])}。']]
    if not desc:
        Z_[0] = ["c", "被 xG 最高", f'场均被 xG 最高——阵地进攻：{gZ(a[0][-1])}；进攻转换：{gZ(a[1][-1])}；定位球：{gZ(a[3][-1])}；二点球：{gZ(a[2][-1])}。']
    ins(key, Z_)
    return lg_tot, gl
lgx, lgg = phase_page('xgfor', 'xg_ph', 'g_ph', True, '进攻：各阶段 xG', '按射门所处比赛阶段拆分的场均射门 xG • 按阶段堆叠，按场均合计排序', 2)
lgxa, lgga = phase_page('xgag', 'xga_ph', 'ga_ph', False, '防守：各阶段被 xG', '按阶段拆分的场均被射门 xG • 按场均被 xG 由少到多排序', 3)
assert abs(sum(lgx.values()) - sum(lgxa.values())) < 0.1

# ---------- pressing ----------
pp = order(sc('PPDA'), False); hh = order(sc('MEAN_PRESSURE_HEIGHT')); npz = order(su('NUMBER_OF_PRESSES'))
pg('press', '压迫', 'PPDA（每次防守动作允许对手传球数，越低压迫越强）与平均压迫高度（距本方球门米数）• 场均压迫次数', C[3])
ins('press', [
 ["c", "PPDA", f'PPDA 最低：{zh(pp[0][0])}（{f2(pp[0][1])}），{zh(pp[1][0])}其次（{f2(pp[1][1])}）。最高：{zh(pp[-1][0])}（{f2(pp[-1][1])}）。'],
 ["c", "压迫高度", f'{zh(hh[0][0])}平均压迫位置最高（距本方球门 {f1(hh[0][1])} 米），{zh(hh[1][0])}其次（{f1(hh[1][1])} 米）。最低：{zh(hh[-1][0])}（{f1(hh[-1][1])} 米）。'],
 ["c", "压迫次数", f'场均压迫最多：{zh(npz[0][0])}（{f1(npz[0][1])}）、{zh(npz[1][0])}（{f1(npz[1][1])}）。最少：{zh(npz[-1][0])}（{f1(npz[-1][1])}）。']])

# ---------- ball wins ----------
bw = order(su('BALL_WIN_REMOVED_OPPONENTS')); bwf = order(su('BALL_WIN_REMOVED_OPPONENTS_IN_PITCH_POSITION_FINAL_THIRD'))
cbl = order(su('CRITICAL_BALL_LOSS_NUMBER'), False)
pg('wins', '抢断与丢失球权', '场均抢断越过对手人数（按三区）• 场均关键失误（导致 4 名及以上队友失去防守位置的丢球）', C[3])
ins('wins', [
 ["c", "抢断", f'场均抢断越过对手人数最多：{zh(bw[0][0])}（{f1(bw[0][1])}）、{zh(bw[1][0])}（{f1(bw[1][1])}）。最少：{zh(bw[-1][0])}（{f1(bw[-1][1])}）。'],
 ["c", "进攻三区", f'在进攻三区，{zh(bwf[0][0])}抢断越过对手人数最多（场均 {f1(bwf[0][1])}），{zh(bwf[1][0])}其次（{f1(bwf[1][1])}）。'],
 ["c", "关键失误", f'场均关键失误最少：{zh(cbl[0][0])}（{f1(cbl[0][1])}）。最多：{zh(cbl[-1][0])}（{f1(cbl[-1][1])}）。']])

# ---------- set pieces (per match) ----------
spx = order(lambda t: t['xg_ph']['SET_PIECE'] / t['P']); spg = order(lambda t: t['g_ph']['SET_PIECE'] / t['P'])
spa = order(lambda t: t['ga_ph']['SET_PIECE'] / t['P'], False); spxa = order(lambda t: t['xga_ph']['SET_PIECE'] / t['P'], False)
pg('sp', '各队定位球', '定位球阶段：场均进球与射门 xG（进攻与防守）• 角球、任意球与界外球为样本合计 • n = 样本场次', C[4])
ins('sp', [
 ["c", "定位球进球", f'场均定位球进球最多：{zh(spg[0][0])}（{f2(spg[0][1])}）、{zh(spg[1][0])}（{f2(spg[1][1])}）。场均定位球 xG 最高：{zh(spx[0][0])}（{f2(spx[0][1])}）。'],
 ["c", "失球", f'场均定位球失球最少：{gZ(G(spa, f2)[0])}。最多：{gZ(G(spa, f2)[-1])}。场均定位球被 xG 最低：{gZ(G(spxa, f2)[0])}。'],
 ["c", "联赛", f'样本中定位球阶段共产生 {fx(lgg["SET_PIECE"], 0)} 球（占全部进球 {pc(lgg["SET_PIECE"]/g)}），对应 {f1(lgx["SET_PIECE"])} xG。']])

# ---------- corners, penalties, headers (league totals in the text) ----------
ct = {r[0]: r for r in LG['corner_types']}; ctn = sum(r[1] for r in LG['corner_types'])
assert ctn == LG['lg_sp']['CORNER'][0]
PKL = F['pkl']
assert PKL['g'] == LG['pens'][0]
assert ct['CORNER_NEAR_POST'][1] > ct['CORNER_FAR_POST'][1] > ct['CORNER_CENTRAL'][1]
pg('corners', '角球、点球与头球', f'样本联赛角球按落点类型（{ctn} 个角球）• 各队点球、头球与远射进球为样本合计 • n = 样本场次', C[4])
ins('corners', [
 ["c", "角球类型", f'近门柱最常见（{ct["CORNER_NEAR_POST"][1]} 次，{fx(ct["CORNER_NEAR_POST"][3], 0)} 球），其次是远门柱（{ct["CORNER_FAR_POST"][1]} 次，{fx(ct["CORNER_FAR_POST"][3], 0)} 球）和中路（{ct["CORNER_CENTRAL"][1]} 次，{fx(ct["CORNER_CENTRAL"][3], 0)} 球）。'],
 ["c", "点球", f'样本中共判罚点球 {PKL["n"]} 次，罚进 {PKL["g"]} 个，罚失 {PKL["n"] - PKL["g"]} 个；点球射门 xG 合计 {f1(PKL["xg"])}。'],
 ["c", "头球与远射", f'头球进球 {fx(LG["hdr"][0], 0)} 个（{f1(LG["hdr"][1])} xG），远射进球 {fx(LG["lrs"][0], 0)} 个（{f1(LG["lrs"][1])} xG），分别占样本进球的 {pc(LG["hdr"][0]/g)} 和 {pc(LG["lrs"][0]/g)}。']])

# ---------- goal timing ----------
bins = LG['bins']; assert bins[5] == max(bins)
MING = 15
lateS = order(lambda t: t['flow']['for'][5] / t['GF'] if t['GF'] >= MING else -1)
lateA = order(lambda t: t['flow']['against'][5] / t['GA'] if t['GA'] >= MING else -1)
lateAl = order(lambda t: t['flow']['against'][5] / t['GA'] if t['GA'] >= MING else 9, False)
pg('timing', '进球时间分布', '按 15 分钟时段的进球与失球（补时进球计入 45 分钟和 90 分钟所在时段）• 联赛与各队样本合计 • n = 样本场次', C[4])
ins('timing', [
 ["c", "联赛", f'样本中第 76 分钟后进球 {bins[5]} 个（{pc(bins[5]/g)}），为各时段最多；前 15 分钟进球 {bins[0]} 个。补时阶段进球 {LG["stop"]} 个。'],
 ["c", "末段进球占比", f'在样本进球不少于 {MING} 个的球队中，第 76 分钟后进球占本队进球比例最高：{gZ(G(lateS, pc)[0])}，其次{gZ(G(lateS, pc)[1])}。'],
 ["c", "末段失球占比", f'在样本失球不少于 {MING} 个的球队中，第 76 分钟后失球占比最高：{gZ(G(lateA, pc)[0])}；最低：{gZ(G(lateAl, pc)[0])}。']])

# ---------- game state ----------
fg = LG['first']; MINT = 5
cbp = order(lambda t: t['flow']['cb'][1] / t['flow']['cb'][0] if t['flow']['cb'][0] >= MINT else -1)
reds = order(lambda t: t['reds']); r0 = [i for i, v in reds if v == reds[0][1]]; rz = [i for i, v in reds if v == 0]
pg('state', '比分状态、首开纪录与红牌', '领先、平局与落后时间 • 首开纪录后的积分 • 曾落后比赛中的积分 • 红牌（含两黄变一红）• 均为样本合计，n = 样本场次', C[4])
ins('state', [
 ["c", "首开纪录", f'在 {fg["matches_with_goal"]} 场有进球的样本比赛中，首开纪录一方赢 {fg["W"]} 场（{pc(fg["W"]/fg["matches_with_goal"])}），平 {fg["D"]} 场，负 {fg["L"]} 场。'],
 ["c", "落后后", f'曾落后至少 {MINT} 场的球队中，{zh(cbp[0][0])}在曾落后比赛中的场均积分最高（{f2(cbp[0][1])}，{T[cbp[0][0]]["flow"]["cb"][0]} 场共 {T[cbp[0][0]]["flow"]["cb"][1]} 分）；其次为{zh(cbp[1][0])}（{f2(cbp[1][1])}）。'],
 ["c", "红牌", f'样本中共 {LG["reds"]} 次红牌罚下。最多：{joinZ([zh(i) for i in r0])}（{"各 " if len(r0) > 1 else ""}{reds[0][1]} 次）；{len(rz)} 支球队在样本中没有红牌。']])
assert cbp[0][1] > cbp[1][1] > -1 and len(G(cbp, f2)[0][0]) == 1

# ---------- ISR ----------
d0, d1 = F['isr_dates']
gx = [i for i in IDS if T[i]['isr0'] is None]; assert gx == [17821]
pg('isr', 'Impect 球队实力评级（ISR）', f'2026 年{dZH(d0)}（赛季前）与{dZH(d1)}（末轮后）的 ISR • ISR = 在中立场对阵欧洲平均水平球队的预期得分率（0.50）• 括号内为排名', C[0])
o1 = order(lambda t: float(f2(t['isr1'])))
o0 = order(lambda t: float(f2(t['isr0'])) if t['isr0'] is not None else -1)
dl = order(lambda t: float(f2(t['isr1'])) - float(f2(t['isr0'])) if t['isr0'] is not None else -9)
dl = [x for x in dl if T[x[0]]['isr0'] is not None]
sg2 = lambda v: fx(v, 2, True)
g1 = G(o1, f2); g0 = G(o0, f2); gu = G(dl, sg2); gd = G(list(reversed(dl)), sg2)
nup = sum(1 for i, v in dl if v > 0); ndn = sum(1 for i, v in dl if v < 0)
assert len(g1[0][0]) == 1 and len(g0[0][0]) == 1 and dl[-1][1] < 0 < dl[0][1]
ins('isr', [
 ["c", "末轮后", f'末轮后 ISR 最高：{gZ(g1[0])}，其次为{gZ(g1[1])}和{gZ(g1[2])}。赛季前最高为{gZ(g0[0])}。'],
 ["c", "赛季中的变化", f'有赛季前评级的 {len(dl)} 队中，{nup} 队上升，{ndn} 队下降。升幅最大：{gZ(gu[0])}，其次为{gZ(gu[1])}。降幅最大：{gZ(gd[0])}。{zh(gx[0])}在{dZH(d0)}尚无 Impect 评级。'],
 ["c", "数值说明", f'ISR 是 Impect 的球队实力指数，全球男足俱乐部使用同一标尺，0.50 = 欧洲平均水平球队。ISR 由 Impect 计算，本报告直接读取，未按样本重算；数值读取于 {READ.year} 年{READ.month}月{READ.day}日。排名按显示的两位小数计算。']])

# ---------- results by opponent level ----------
LEV = ['TOP', 'HIGH', 'AVERAGE', 'BOTTOM']; LEVN = F['levn']
LVZ = dict(TOP='最强档', HIGH='较强档', AVERAGE='中游档', BOTTOM='较弱档')
pg('opplev', '对阵不同水平对手的表现', 'Impect 对手水平：比赛日对手的 ISR 在当日各队 ISR 区间内四等分归档 • 样本场均积分与场均射门 xG 差 • n = 样本场次', C[0])
MINN = 4
NMIN = min(T[i]['lev'][L]['n'] for i in IDS for L in LEV); NMAX = max(T[i]['lev'][L]['n'] for i in IDS for L in LEV)
def lvlead(L, desc=True):
    el = [(i, T[i]['lev'][L]['pts'] / T[i]['lev'][L]['n']) for i in IDS if T[i]['lev'][L]['n'] >= MINN]
    o = sorted(el, key=lambda x: -x[1] if desc else x[1]); top = f2(o[0][1])
    return [i for i, v in o if f2(v) == top], top, len(el)
def lvZ(g, L): return joinZ([f'{zh(i)}（{g[1]}，{T[i]["lev"][L]["n"]} 场）' for i in g[0]])
tH, tL, bH, bL = lvlead('TOP'), lvlead('TOP', False), lvlead('BOTTOM'), lvlead('BOTTOM', False)
ins('opplev', [
 ["c", "档位", f'样本球队场次按对手档位：最强档 {LEVN["TOP"]}、较强档 {LEVN["HIGH"]}、中游档 {LEVN["AVERAGE"]}、较弱档 {LEVN["BOTTOM"]}。档位按每个比赛日划分，同一对手在赛季中可处于不同档位。每格 {NMIN}–{NMAX} 场，样本较小，仅供参考。'],
 ["c", "对阵最强档对手", f'场均积分最高（此类样本比赛至少 {MINN} 场的 {tH[2]} 队中）：{lvZ(tH, "TOP")}。最低：{lvZ(tL, "TOP")}。'],
 ["c", "对阵较弱档对手", f'场均积分最高（至少 {MINN} 场的 {bH[2]} 队中）：{lvZ(bH, "BOTTOM")}。最低：{lvZ(bL, "BOTTOM")}。']])
Z['opplev']['lev'] = [[L, LVZ[L]] for L in LEV]

ORDER = [('sample', 0), ('xpts', 0), ('numbers', 0), ('isr', 0), ('opplev', 0), ('style', 1), ('forms', 1), ('poss', 1), ('phase', 1), ('prog', 2), ('xgfor', 2), ('finish', 2),
         ('suffer', 3), ('xgag', 3), ('press', 3), ('wins', 3), ('sp', 4), ('corners', 4), ('timing', 4), ('state', 4), ('rk_att', 5), ('rk_def', 5), ('rk_duel', 5), ('rk_recv', 5),
         ('pl_overall', 6), ('pl_ga', 6), ('pl_CB', 6), ('pl_FB', 6), ('pl_CM', 6), ('pl_OM', 6), ('pl_ST', 6), ('pl_GK', 6), ('method', 7), ('notes', 7), ('styledef', 7)]
PGN = lambda k: 3 + [x for x, _ in ORDER].index(k)

# ---------- non-penalty shot xG, post-shot xG and goals (per match) ----------
FN = F['finnp']
pg('finish', '非点球射门 xG、射正后 xG 与进球', '样本场均，不含点球 • 进球同时不含乌龙球（乌龙球没有射门）• 射正后 xG 只计射正，并加入球越过门线的位置', C[2])
pmv = lambda t, k: t['finnp'][k] / t['P']
d2 = lambda a, b: round(float(f2(a)) - float(f2(b)), 2)
oP = order(lambda t: d2(pmv(t, 'ps'), pmv(t, 'xg'))); oG = order(lambda t: d2(pmv(t, 'g'), pmv(t, 'ps'))); oK = order(lambda t: d2(pmv(t, 'psa'), pmv(t, 'ga')))
gPh, gPl = G(oP, sg2), G(list(reversed(oP)), sg2); gGh, gGl = G(oG, sg2), G(list(reversed(oG)), sg2); gKh, gKl = G(oK, sg2), G(list(reversed(oK)), sg2)
nKp = sum(1 for i, v in oK if v > 0)
assert oP[0][1] > 0 > oP[-1][1] and oG[0][1] > 0 > oG[-1][1] and oK[0][1] > 0 > oK[-1][1]
ins('finish', [
 ["c", "样本合计", f'不含点球：射正 {int(FN["sot"])} 次，射门 xG {f1(FN["xg"])}，射正后 xG {f1(FN["ps"])}，进球 {int(FN["g"])}。点球（未计入本表）：共 {PKL["n"]} 次，罚进 {PKL["g"]} 个，射门 xG {f1(PKL["xg"])}，射正后 xG {f1(PKL["ps"])}。'],
 ["c", "进攻端（场均）", f'射正后 xG 高出射门 xG 最多：{gZ(gPh[0])}；低于最多：{gZ(gPl[0])}。进球高出射正后 xG 最多：{gZ(gGh[0])}；低于最多：{gZ(gGl[0])}。'],
 ["c", "防守端（场均）", f'对手射正后 xG 减失球（扑救贡献）：最高{gZ(gKh[0])}，最低{gZ(gKl[0])}。16 队中 {nKp} 队为正。第 {PGN("pl_GK")} 页门将榜含点球。']])

# ---------- ranking heat tables ----------
RK = {
 'rk_att': [('GF', '进球', lambda t: t['GF'] / t['P'], 1, 2), ('xg', '射门 xG', lambda t: t['xg'] / t['P'], 1, 2), ('pxg', 'Packing xG', lambda t: t['pxg'] / t['P'], 1, 2),
            ('sh', '射门', lambda t: t['sh'] / t['P'], 1, 1), ('sa', '射门助攻', lambda t: t['su']['SHOT_ASSISTS'], 1, 1), ('xa', 'xA', lambda t: t['su']['EXPECTED_GOAL_ASSISTS'], 1, 2),
            ('by', '越过对手', lambda t: t['su']['BYPASSED_OPPONENTS'], 1, 1), ('bd', '越过后卫', lambda t: t['su']['BYPASSED_DEFENDERS'], 1, 1), ('pxt', '正向 PxT', lambda t: t['sc']['PXT_POSITIVE'], 1, 2)],
 'rk_def': [('GA', '失球', lambda t: t['GA'] / t['P'], 0, 2), ('xga', '被 xG', lambda t: t['xga'] / t['P'], 0, 2), ('pxga', '被 Packing xG', lambda t: t['pxga'] / t['P'], 0, 2),
            ('sha', '被射门', lambda t: t['sha'] / t['P'], 0, 1), ('sbo', '被越过人数', lambda t: t['su']['SUFFERED_BYPASSED_OPPONENTS'], 0, 1), ('sbd', '后卫被越过', lambda t: t['su']['SUFFERED_BYPASSED_DEFENDERS'], 0, 1),
            ('ppda', 'PPDA', lambda t: t['sc']['PPDA'], 0, 2), ('bw', '抢断越过对手', lambda t: t['su']['BALL_WIN_REMOVED_OPPONENTS'], 1, 1), ('pr', '压迫次数', lambda t: t['su']['NUMBER_OF_PRESSES'], 1, 1)],
 'rk_recv': [('ob', '线间接球', lambda t: t['recv']['own']['BTL'], 1, 1), ('ow', '边路接球', lambda t: t['recv']['own']['OUT_WIDE'], 1, 1),
             ('of', '身后接球', lambda t: t['recv']['own']['FDR'], 1, 1), ('ox', '禁区内接球', lambda t: t['recv']['own']['IN_THE_BOX'], 1, 1),
             ('cb', '对手线间接球', lambda t: t['recv']['conc']['BTL'], 0, 1), ('cw', '对手边路接球', lambda t: t['recv']['conc']['OUT_WIDE'], 0, 1),
             ('cf', '对手身后接球', lambda t: t['recv']['conc']['FDR'], 0, 1), ('cx', '对手禁区内接球', lambda t: t['recv']['conc']['IN_THE_BOX'], 0, 1)],
 'rk_duel': [('du', '对抗成功率', lambda t: t['sc']['RATIO_DUELS'], 1, 'p'), ('ad', '空中对抗成功率', lambda t: t['sc']['RATIO_AERIAL_DUELS'], 1, 'p'), ('gd', '地面对抗成功率', lambda t: t['sc']['RATIO_GROUND_DUELS'], 1, 'p'),
             ('sbw', '二点球争抢成功率', lambda t: t['sc']['RATIO_SECOND_BALL_WINS'], 1, 'p'), ('cbl', '关键失误', lambda t: t['su']['CRITICAL_BALL_LOSS_NUMBER'], 0, 1), ('sbn', '二点球争抢成功次数', lambda t: t['su']['SECOND_BALL_WIN'], 1, 1),
             ('fo', '犯规', lambda t: t['su']['NUMBER_OF_FOULS'], 0, 1), ('yc', '黄牌', lambda t: t['su']['YELLOW_CARD'], 0, 2), ('rc', '红牌', lambda t: t['reds'] / t['P'], 0, 2)],
}
RKT = {}
for key, cols in RK.items():
    out = []
    for c in cols:
        vals = {i: c[2](T[i]) for i in IDS}
        dv = {i: Decimal(rnd(h100(vals[i]), 0) if c[4] == 'p' else rnd(vals[i], c[4])) for i in IDS}
        ranks = {i: 1 + sum(1 for j in IDS if (dv[j] > dv[i] if c[3] else dv[j] < dv[i])) for i in IDS}
        out.append(dict(k=c[0], zh=c[1], desc=c[3], fmt=c[4], v={i: vals[i] for i in IDS}, r=ranks))
    RKT[key] = out
for key, (tz, sz) in {
    'rk_att': ('Impect 排名：进攻', '样本场均数据，1–16 排名（1 = 最高）• 绿色越深排名越高'),
    'rk_def': ('Impect 排名：防守', '样本场均数据，1–16 排名 • 失球类指标与 PPDA：1 = 最低 • 抢断与压迫：1 = 最高'),
    'rk_recv': ('Impect 排名：接球区域', '场均通过线间、边路、身后与禁区内接球越过的对手人数 • 左侧四项：本队，1 = 最高 • 右侧四项：对手，1 = 最低'),
    'rk_duel': ('Impect 排名：对抗、球权保护与纪律', '对抗成功率与场均次数，1–16 排名 • 关键失误、犯规与牌：1 = 最少 • 红牌为样本场均（含两黄变一红）')}.items():
    pg(key, tz, sz, C[5])
    cnt = {i: sum(1 for c in RKT[key] if c['r'][i] <= 3) for i in IDS}
    o = sorted(IDS, key=lambda i: -cnt[i]); cols = RKT[key]
    gg = G([(i, cnt[i]) for i in o], str)
    Z[key]['ins'] = [["c", "前三名次数", (f'{joinZ([zh(i) for i in gg[0][0]])}在全部 {len(cols)} 项指标中均排名前三；' if gg[0][1] == str(len(cols)) else f'{joinZ([zh(i) for i in gg[0][0]])}在 {len(cols)} 项指标中有 {gg[0][1]} 项排名前三；') + '；'.join(f'{joinZ([zh(i) for i in x[0]])} {x[1]} 项' for x in gg[1:3]) + f'。嘉定* 样本仅 {T[JD]["P"]} 场。']]

# ---------- players ----------
LS = F['lists']; fm_ = f'{FLOOR} 场'
plist = {
 'overall': ('Impect 综合评分：前 20 名', f'在同一球队样本中折合 {fm_}及以上的非门将球员（样本 {LS["overall"]["pool"]} 人）• 按每 90 分钟 Impect 评分排序，跨位置按出场时间加权'),
 'CB': ('中卫：前 20 名', f'中卫位置折合 {fm_}及以上的球员（样本 {LS["CB"]["pool"]} 人）• 中卫位置每 90 分钟 Impect 评分'),
 'FB': ('边后卫：前 20 名', f'左右后卫合并：边后卫位置折合 {fm_}及以上（样本 {LS["FB"]["pool"]} 人）• 每 90 分钟 Impect 评分，左右后卫按出场时间加权'),
 'CM': ('中场（后腰 + 中场）：前 20 名', f'后腰与中场：该位置组折合 {fm_}及以上（样本 {LS["CM"]["pool"]} 人）• 每 90 分钟 Impect 评分（由 Impect 按该位置组整体计算）'),
 'OM': ('前腰与边锋：前 20 名', f'前腰与左右边锋：该位置组折合 {fm_}及以上（样本 {LS["OM"]["pool"]} 人）• 每 90 分钟 Impect 评分（由 Impect 按该位置组整体计算）'),
 'ST': ('中锋：前 10 名', f'中锋位置折合 {fm_}及以上（样本 {LS["ST"]["pool"]} 人）• 中锋位置每 90 分钟 Impect 评分'),
 'GK': (f'门将：全部 {LS["GK"]["pool"]} 名合格门将', f'门将位置折合 {fm_}及以上 • 按每 90 分钟扑救贡献排序（面对的射正后 xG 减失球）'),
}
for k, (tz, sz) in plist.items():
    key = 'pl_' + k; pg(key, tz, sz, C[6])
    rows = LS[k]['rows']; r0_, r1_ = rows[0], rows[1]
    if k == 'GK':
        kk = 'GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG'
        assert f2(r0_[kk]) != f2(r1_[kk])
        sec = [r for r in rows if f2(r[kk]) == f2(r1_[kk])]
        npos = sum(1 for r in rows if r[kk] > 0); assert all(f2(r[kk]) != '0.00' or r[kk] <= 0 for r in rows)
        Z[key]['note'] = f'{r0_["name"]}（{zh(r0_["sq"])}）每 90 分钟扑救贡献 {f2(r0_[kk])} 球；{joinZ([r["name"] + "（" + zh(r["sq"]) + "）" for r in sec])}' + ('均为 ' if len(sec) > 1 else ' ') + f'{f2(r1_[kk])} 球。{len(rows)} 名门将中 {npos} 人为正值。'
    else:
        kk = 'IMPECT_SCORE_PACKING'
        assert f2(r0_[kk]) != f2(r1_[kk])
        Z[key]['note'] = f'{r0_["name"]}（{zh(r0_["sq"])}）以每 90 分钟 {f2(r0_[kk])} 排名第一，{r1_["name"]}（{zh(r1_["sq"])}，{f2(r1_[kk])}）第二。共涉及 {len(set(r["sq"] for r in rows))} 支球队。'
sc_ = F['scorers']; as_ = F['assisters']
pg('pl_ga', '每 90 分钟进球与助攻', f'同一球队样本中折合 {fm_}及以上的球员（{F["elig"]} 人）• 进球不含乌龙球、含点球 • 助攻 = 进球前的最后一传 • 进球与助攻为样本场次内合计 • 并列者全部列出', C[6])
Z['pl_ga']['note'] = (f'每 90 分钟进球最高：{joinZ([p["name"] + "（" + zh(p["sq"]) + "）" for p in sc_ if f2(p["g90"]) == f2(sc_[0]["g90"])])}（{f2(sc_[0]["g90"])}）。'
                      f'每 90 分钟助攻最高：{joinZ([p["name"] + "（" + zh(p["sq"]) + "）" for p in as_ if f2(p["a90"]) == f2(as_[0]["a90"])])}（{f2(as_[0]["a90"])}）。'
                      f'样本场次少于 30 场，合计数不代表全季数据。')

# ---------- appendix ----------
pg('method', '方法说明', '本报告数据的生成方式', C[7])
pg('notes', '数据说明', '样本范围、口径与数据版本', C[7])
prepZ = f'{PREP.year} 年 {PREP.month} 月 {PREP.day} 日'
Z['method']['items'] = [
 ["数据来源与样本", f'所有数据均来自 Impect 2026 中甲联赛事件数据。Impect 目前有全部 {NS} 场中的 {n} 场比赛数据；本报告只使用这 {n} 场。球队数据除特别说明外为各队样本场均；球员数据除特别说明外为每 90 分钟。'],
 ["样本口径", "各队样本场次不同（8–26 场），因此球队之间以场均值比较；标注“样本合计”的数值只代表样本场次。由于没有全部比赛，本报告不列积分榜、主客场与上下半程积分。"],
 ["球员门槛", f'球员须在同一球队的样本比赛中折合 {FLOOR} 场（{FLOOR * 90} 分钟）及以上。该门槛沿用 Impect 平台分析页的规则：样本场次最多球队场次（26）的 25%，向上取整。赛季中在中甲球队之间转会的球员按球队分别列出。'],
 ["综合与边后卫评分", "综合榜和边后卫榜采用球员在各位置每 90 分钟 Impect 评分按出场时间加权的平均值。中卫榜和中锋榜使用该位置的 Impect 评分；中场榜与前腰/边锋榜使用 Impect 按整个位置组（后腰 + 中场；前腰 + 左右边锋）计算的 Impect 评分。"],
 ["分析方式", "部分汇总（预期积分、比分状态、进球时间、首开纪录、落后后积分、定位球拆分、各队射正后 xG、样本对手强度）为基于 Impect 数据的自定义分析，而非平台标准报告；已与 Impect 官方合计（进球、射门、xG、红黄牌）核对。"],
 ["Impect 评分", "Impect 基于 Packing 的每 90 分钟球员评分，分为进攻与防守两部分。所有非门将位置使用同一指标，并非针对某一位置的专项任务设计；因此各位置榜单只在同一位置组内比较，并另列该位置相关数据与 Impect 角色画像。"],
 ["Impect 角色画像", f'Impect 公布的角色画像评分（0–100%）：每种画像对某一位置集合的若干指标加权，并在该位置集合的全部球员中排名，不设出场门槛。表中显示覆盖本榜位置、且球员在该位置集合折合 {FLOOR} 场及以上的画像中得分最高者（四舍五入后百分比相同的全部列出；– 表示没有达到 {FLOOR} 场的画像）。画像反映与某种角色的吻合程度，不代表水平高低。画像中文名为本报告译名。'],
 ["门将", "扑救贡献 = 面对的射正后 xG 减去失球，按每 90 分钟计算。"],
 ["三种 xG", "射门 xG：根据射门前的情境估算该次射门的进球概率，所有射门均计入，含点球和直接任意球。射正后 xG：只计射正，并加入球越过门线的位置（射偏、被封堵、击中门框计为 0）。Packing xG：距球门 35 米内每一次出球的 xG，即使没有形成射门，也衡量到达危险位置的价值。三者均为 Impect 模型，与其他数据商的 xG 不可直接比较。"],
]
Z['notes']['items'] = [
 ["范围", f'仅统计联赛。赛程为 2026 年{dZH(F["sched"][0])} – {dZH(F["sched"][1])}，共 30 轮 {NS} 场；样本比赛日期 {dZH(LG["first_date"])} – {dZH(LG["last_date"])}。报告日期：{prepZ}。'],
 ["缺失比赛", f'Impect 暂无 {NS - n} 场比赛的数据，分布在全部 30 轮，各队缺失 {30 - nmax}–{30 - nmin} 场。缺失原因 Impect 尚未确认；已向 Impect 反馈。数据补齐后各项数值可能变化。'],
 ["对手强度检查", "样本页比较了各队样本内对手平均 ISR 与全部 30 个赛程对手平均 ISR（比赛日当天或之前最近一次的评级）。广西在第 1 轮时尚无评级，该场不计入定南的赛程平均。"],
 ["助攻", "助攻按进球前的最后一传统计。"],
 ["红牌", f'红牌包含两黄变一红（样本中共 {LG["reds"]} 次），已与比赛事件列表核对。'],
 ["取整与排名", "每个数值由 Impect 未取整的原始数值一次四舍五入得到；排名按显示数值计算，显示数值相同的球队或球员并列同一名次。表格按球队中文名拼音排序。"],
 ["姓名与队名", "球员姓名沿用 Impect 数据库写法。球队中文名为本报告译名。"],
 ["球队实力评级与对手水平", "ISR = Impect 球队实力评级：在中立场对阵欧洲平均水平球队的预期得分率，即（3 × 胜 + 平）/ 3，0.50 = 欧洲平均。全球男足俱乐部使用同一标尺。对手水平 = 对手在比赛日当天或之前最近一次的 ISR，在当日各队 ISR 区间内四等分归档（Impect 平台按参照联赛分档，因此档位可能不同）。自定义分析，已与各队样本比赛的积分、进球和 xG 核对。"],
 ["接球区域", "通过接到队友传球场均越过的对手人数，按区域划分：线间 = 后腰、中场、前腰区域；边路 = 边锋与边后卫区域；身后 = 从对手防线前传出、在防线身后接球；禁区内 = 对手禁区。对手数值 = 各队被对手完成的数值。"],
]
# style-of-play definitions (same Impect glossary as the CSL report)
pg('styledef', '比赛风格说明', f'第 {PGN("style")} 页六种比赛风格的构成 • 指标依据 Impect 比赛风格词表，各指标权重相同', C[7])
SD = [
 ('控球主导', '控球越多、阵地进攻推进与威胁越大、对手推进越少、丢球代价越小，得分越高。',
  [('控球率', ''), ('阵地进攻越过对手人数', ''), ('地面传球越过对手人数', ''), ('禁区内接球越过对手人数', ''), ('阵地进攻射门 xG', ''), ('对手越过本队后卫人数', 'o'),
   ('对手越过本队球员人数', 'o'), ('丢球导致本队被越过人数', 'i'), ('越过对手数 / 丢球被越过队友数', '')]),
 ('重金属足球', '压迫位置越高、抢断越过对手越多、进攻转换越快越有威胁、身后接球与二点球越多、反抢强度越高，得分越高。',
  [('平均压迫高度（米）', ''), ('抢断越过对手人数', ''), ('进攻转换中越过后卫人数', ''), ('进攻转换射门 xG', ''), ('身后接球（前插跑动）越过对手人数', ''), ('制造二点球次数', ''),
   ('二点球阶段越过对手人数', ''), ('防守转换中抢断越过对手人数', ''), ('反抢时平均压迫强度', '')]),
 ('积极逼抢压迫', '对对手出球压迫越高越强、在中场和前场抢断越过对手越多、转换推进越快、二点球争抢成功越多，得分越高。',
  [('平均压迫高度（米）', ''), ('对手组织进攻时的平均压迫强度', ''), ('前场三区抢断越过对手人数', ''), ('中场三区抢断越过对手人数', ''), ('进攻转换中越过后卫人数', ''), ('二点球争抢成功次数', '')]),
 ('直接与高空球', '二点球、头球和空中对抗越多，定位球威胁与推进越多，抢断越过对手越多，回传让对手重新回到防守的情况越少，得分越高。',
  [('制造二点球次数', ''), ('二点球阶段越过对手人数', ''), ('头球越过对手人数', ''), ('空中对抗成功次数', ''), ('定位球阶段射门 xG', ''), ('定位球阶段越过对手人数', ''),
   ('抢断越过对手人数', ''), ('回传让对手重回防守的比率', 'i')]),
 ('安全第一', '阵地控球时丢球代价越小、对手转换中越过本队后卫越少、对手射门 xG 越低、对手阵地控球触球占比越高、挑传推进越多，得分越高。',
  [('阵地控球时丢球导致本队被越过人数', 'i'), ('对手进攻转换中越过本队后卫人数', 'o'), ('对手射门 xG', 'o'), ('对手阵地控球的触球占比（1）', ''), ('挑传越过对手人数', '')]),
 ('防守反击', '进攻转换及从本方三区、中场三区越过后卫越多，本方三区抢断越过对手越多，对手转换中越过本队后卫越少，对手阵地控球触球占比越高，得分越高。',
  [('进攻转换中越过后卫人数', ''), ('从中场三区越过后卫人数', ''), ('从本方三区越过后卫人数', ''), ('本方三区抢断越过对手人数', ''), ('对手进攻转换中越过本队后卫人数', 'o'), ('对手阵地控球的触球占比（1）', '')]),
]
assert [x[0] for x in SD] == SN_Z and [len(x[2]) for x in SD] == [9, 9, 6, 8, 5, 6] and '积极逼抢压迫' in SN_Z
Z['styledef']['styles'] = [[x[0], x[1], [[f[0], f[1]] for f in x[2]]] for x in SD]
Z['styledef']['method'] = ('每种风格的数值 = 其各项指标在 2026 中甲 16 支球队（各队样本场次）中"优于"百分位的简单平均，本报告按 0–100 显示，50 = 联赛平均。'
    '未标注的指标数值越高得分越高；▼ = 数值越低得分越高；◆ = 以对手数据计算，对手做得越少得分越高。'
    '六种风格相互独立，相加不等于 100，一支球队可以同时在多种风格上得分较高。（1）Impect 内部比率，未作为单独指标发布。')

# ---------- cover, contents ----------
xgm = LG['xg'] / n
cover = dict(kicker='联赛报告（样本版）&nbsp;•&nbsp; 2026 中甲联赛', name='2026 中甲联赛',
  sub=f'Impect 技战术分析 &nbsp;•&nbsp; 样本 {n} / {NS} 场 &nbsp;•&nbsp; 2026 年{dZH(LG["first_date"])} – {dZH(LG["last_date"])}',
  pills=[f'样本 {n} / {NS} 场', f'{g} 个进球', '16 支球队'],
  tiles=[["样本覆盖", f'{n} / {NS}', f'{pc(n / NS)}，{NS - n} 场暂无数据'], ["场均进球", f2(g / n), f'样本 {n} 场共 {g} 球'], ["主胜率", pc(LG['hw'] / n), f'主胜 {LG["hw"]}、平 {LG["dr"]}、客胜 {LG["aw"]}'], ["场均射门 xG", f2(xgm), f'样本合计 {f1(LG["xg"])}']],
  body=f'Impect 目前有 2026 中甲联赛 {NS} 场中的 {n} 场比赛数据，各队样本 {nmin}–{nmax} 场。本报告以各队样本场均为基础比较球队，不列积分榜、主客场与上下半程积分。内容涵盖样本说明、球队画像、进攻与防守、定位球与比赛进程、Impect 球队排名以及分位置球员排行榜。',
  foot=f'数据：Impect &nbsp;•&nbsp; 报告日期 {prepZ} &nbsp;•&nbsp; 仅统计联赛 &nbsp;•&nbsp; 样本版：{NS - n} 场比赛暂无 Impect 数据')
secs = [[s[0], s[1], [[Z[k]['title'], 3 + j] for j, (k, sj) in enumerate(ORDER) if sj == si]] for si, s in enumerate(SEC)]
out = dict(lang='zh', rep='联赛报告（样本版）：2026 中甲联赛',
           foot=f'数据：Impect &nbsp;•&nbsp; 2026 中甲联赛 &nbsp;•&nbsp; 样本 {n} / {NS} 场 &nbsp;•&nbsp; * 嘉定样本仅 {T[JD]["P"]} 场',
           cover=cover, order=[k for k, _ in ORDER], sections=secs, pages=Z, contents='目录', contentsSub=f'共 {len(ORDER) + 2} 页，八个章节')
assert set(Z) == {k for k, _ in ORDER}
open(f'{B}/text_zh.js', 'w', encoding='utf8').write('// Generated by build_text.py from facts.json. Do not edit by hand.\nwindow.T = ' + json.dumps(out, ensure_ascii=False, indent=1) + ';\n')
RKJ = {k: [dict(c, v={str(i): x for i, x in c['v'].items()}, r={str(i): x for i, x in c['r'].items()}) for c in v] for k, v in RKT.items()}
json.dump(RKJ, open(f'{B}/rk.json', 'w'))
open(f'{B}/data_rk.js', 'w').write('window.RK = ' + json.dumps(RKJ) + ';\n')
print('pages', len(ORDER) + 2)
for t in sorted(TIES): print('TIE', t)
