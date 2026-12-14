# Build league data (data_league.js) and a facts file (facts.json) from raw Impect pulls only.
# Every number shown in the league report comes from here; asserts guard cross-source consistency.
import json, re, collections, os
from decimal import Decimal, ROUND_HALF_UP
B = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(B)
R = lambda f: json.load(open(f'{B}/raw/{f}.json'))
L1, L2, L3, L4, L5, L6 = R('L1_team'), R('L2_team'), R('L3_flow'), R('L4_players'), R('L5_ptot'), R('L6_matches')
FP = json.load(open(f'{S}/tjt_work/lg_fp.json'))
REDS = json.load(open(f'{S}/tjt_work/lg_reds.json'))
SNAP = json.load(open(f'{S}/tjt_work/lg_snap_1213.json'))
tdsrc = open(f'{S}/report/data_team.js', encoding='utf8').read()

def jsobj(name):
    m = re.search(name + r':\s*(\{.*?\}|\[\[.*?\]\]),\n', tdsrc, re.S)
    return json.loads(re.sub(r'(\d+):', r'"\1":', m.group(1)) if m.group(1).startswith('{') else m.group(1))
TABLE = jsobj('table')            # final table incl. deductions: id,name,P,pts,GF,GA
RAWPTS = {int(k): v for k, v in jsobj('raw_points').items()}
CREST = {int(k): v for k, v in jsobj('crest').items()}
STYLE = jsobj('style')
IDS = [r[0] for r in TABLE]
NAME = {r[0]: r[1] for r in TABLE}
EN_S = {1881:"Port",1882:"Guoan",1884:"Taishan",1885:"Henan",1889:"Tianjin",1890:"Shenhua",2938:"Zhejiang",3513:"Chengdu",3514:"Wuhan",5056:"Hainiu",6278:"West Coast",6279:"Shenzhen",10046:"Yunnan",10047:"Dalian",15234:"Liaoning",15235:"Chongqing"}
ZH = {1881:"上海海港",1882:"北京国安",1884:"山东泰山",1885:"河南队",1889:"天津津门虎",1890:"上海申花",2938:"浙江队",3513:"成都蓉城",3514:"武汉三镇",5056:"青岛海牛",6278:"青岛西海岸",6279:"深圳新鹏城",10046:"云南玉昆",10047:"大连英博",15234:"辽宁铁人",15235:"重庆铜梁龙"}
ZS = {1881:"海港",1882:"国安",1884:"泰山",1885:"河南",1889:"天津",1890:"申花",2938:"浙江",3513:"成都",3514:"武汉",5056:"海牛",6278:"西海岸",6279:"深圳",10046:"云南",10047:"大连",15234:"辽宁",15235:"重庆"}
chk = []
def check(name, ok):
    chk.append([name, bool(ok)])
    if not ok: print('CHECK FAILED:', name)

# ---------- full-precision overlay (ad-hoc pull L11, iteration 1915) ----------
# The L1/L2/L4/L5 pulls and the style snapshot stored values rounded (3-4 dp; L5 shares 2 dp). Rounding those again for
# display can land on an artificial half (stored 0.1055 shown at 1-dp %). L11 re-read the same values unrounded with
# the same code. Each stored value must equal its full value to within half of its stored unit; then the full value
# replaces it, so every displayed number is rounded once, half-up, from Impect's own value.
L11 = R('L11_precision')
def _close(a, b, unit): return abs(a - b) <= unit / 2 + 1e-9
def overlay_rows(tag, cols, stored, fcols, full, unit, key=0):
    assert cols == fcols, tag
    fm = {r[key]: r for r in full}
    ok = len(stored) == len(full) and all(
        (a == b) if isinstance(a, str) else _close(b, a, unit) for r in stored for a, b in zip(r, fm[r[key]]))
    check(f'L11 full-precision consistent: {tag} ({len(stored)} rows)', ok)
    return [fm[r[key]] for r in stored]
L1['T'] = overlay_rows('L1 T', L1['T_cols'], L1['T'], L11['T_cols'], L11['T'], 1e-3)
L1['phase'] = overlay_rows('L1 phase', L1['phase_cols'], L1['phase'], L11['phase_cols'], L11['phase'], 1e-4)
L2['su'] = overlay_rows('L2 su', L2['su_cols'], L2['su'], L11['su_cols'], L11['su'], 1e-4)
L2['sc'] = overlay_rows('L2 sc', L2['sc_cols'], L2['sc'], L11['sc_cols'], L11['sc'], 1e-4)
L2['corner_types'] = overlay_rows('L2 corner types', None, L2['corner_types'], None, L11['corner_types'], 1e-2)
SNAP['style'] = overlay_rows('style snapshot', None, SNAP['style'], None, L11['style'], 1e-4)
for g in ['overall', 'CB', 'FB', 'CM', 'OM', 'ST', 'GK']:
    k = len(L4[g]); full = L11[g]
    same = L4[g + '_cols'] == L11[g + '_cols'] and len(full) >= k and all(
        (a == b) if isinstance(a, str) else _close(b, a, 1e-4)
        for r, fr in zip(L4[g], full[:k]) for c, a, b in zip(L4[g + '_cols'], r, fr) if c != 'pos')
    check(f'L11 full-precision consistent: L4 {g} ({k} rows, same order)', same)
    L4[g] = full          # up to 40 rows, so a tie at a list cut-off can be seen
fp5 = {(r[0], r[1]): r for r in L11['p5']['rows']}
ok = L5['cols'] == L11['p5']['cols'] and len(fp5) == len(L5['rows'])
for r in L5['rows']:
    f = fp5[(r[0], r[1])]
    ok = ok and all(_close(b, a, 1e-3) for a, b in zip(r[2:9], f[2:9])) and r[9] == f[9] and set(r[10]) == set(f[10]) \
        and all(_close(f[10][p], v, 1e-2) for p, v in r[10].items())
check(f'L11 full-precision consistent: L5 player totals and position shares ({len(fp5)} players)', ok)
# goals, assists, shots and penalty goals are season counts: L5 recovers them as per-90 x share, so the unrounded value
# carries float noise (22.9999977). Each must sit within 0.01 of a whole number and is taken as that whole number.
CNT = [L5['cols'].index(c) for c in ('GOALS', 'ASSISTS', 'SHOT_AT_GOAL_NUMBER', 'GOALS_BY_ACTION_PENALTY_KICK')]
check('L11 L5 counts are whole numbers within 0.01', all(abs(f[j] - round(f[j])) < 0.01 for f in fp5.values() for j in CNT))
L5['rows'] = [[round(v) if j in CNT else v for j, v in enumerate(fp5[(r[0], r[1])])] for r in L5['rows']]

# ---------- results-derived table ----------
M = L6['matches']  # id, date, matchday idx, home, away, hg, ag, score
check('240 matches', len(M) == 240)
T = {i: dict(P=0, W=0, D=0, L=0, GF=0, GA=0, pts=0, ph=0, pa=0, gfh=0, gah=0, gfa=0, gaa=0) for i in IDS}
for m in M:
    h, a, hg, ag = m[3], m[4], int(m[5]), int(m[6])
    for t, gf, ga, home in ((h, hg, ag, 1), (a, ag, hg, 0)):
        r = T[t]; r['P'] += 1; r['GF'] += gf; r['GA'] += ga
        p = 3 if gf > ga else 1 if gf == ga else 0
        r['W' if p == 3 else 'D' if p == 1 else 'L'] += 1; r['pts'] += p
        if home: r['ph'] += p; r['gfh'] += gf; r['gah'] += ga
        else: r['pa'] += p; r['gfa'] += gf; r['gaa'] += ga
TC = L1['T_cols']; T1 = {int(r[0]): dict(zip(TC, r)) for r in L1['T']}
for i in IDS:
    r, s = T[i], T1[i]
    check(f'L1 vs results {i}', (r['W'], r['D'], r['L'], r['GF'], r['GA'], r['pts'], r['ph'], r['pa']) == (s['W'], s['D'], s['L'], s['GF'], s['GA'], s['pts_raw'], s['pts_home'], s['pts_away']))
    check(f'raw points vs data_team {i}', r['pts'] == RAWPTS[i])
    tr = next(x for x in TABLE if x[0] == i)
    check(f'final table GF/GA {i}', (tr[4], tr[5]) == (r['GF'], r['GA']))
sim = {r[0]: r for r in L6['sim']}
for i in IDS:
    check(f'sim pts {i}', sim[i][2] == next(x[3] for x in TABLE if x[0] == i))
check('Dalian listed 1st', TABLE[0][0] == 10047 and TABLE[1][0] == 3513)
DED = {i: T[i]['pts'] - next(x[3] for x in TABLE if x[0] == i) for i in IDS}
# head to head Dalian v Chengdu
h2h = [m for m in M if {m[3], m[4]} == {10047, 3513}]
h2h_rows = [[m[0], m[1], m[3], m[4], int(m[5]), int(m[6])] for m in sorted(h2h, key=lambda x: x[1])]
dal_h2h_pts = sum(3 if ((m[3] == 10047 and m[5] > m[6]) or (m[4] == 10047 and m[6] > m[5])) else 1 if m[5] == m[6] else 0 for m in h2h)
check('Dalian beat Chengdu twice', dal_h2h_pts == 6)

# ---------- league totals ----------
lg = L1['league']
hw = sum(1 for m in M if m[5] > m[6]); dr = sum(1 for m in M if m[5] == m[6]); aw = 240 - hw - dr
goals = sum(int(m[5]) + int(m[6]) for m in M); hgoals = sum(int(m[5]) for m in M)
check('league W/D/L', (hw, dr, aw) == (lg['home_W'], lg['D'], lg['away_W']))
check('league goals', goals == lg['goals'] == L3['n_goals'] == sum(L3['lg_bins']))
sc = collections.Counter(f"{int(m[5])}-{int(m[6])}" for m in M)
btts = sum(1 for m in M if m[5] > 0 and m[6] > 0); o25 = sum(1 for m in M if m[5] + m[6] > 2); nil = sum(1 for m in M if m[5] + m[6] == 0)
check('btts/o25/0-0', (btts, o25, nil) == (lg['btts'], lg['o25'], lg['cs0']))
first_date, last_date = min(m[1] for m in M), max(m[1] for m in M)

# ---------- team metrics ----------
SU = {int(r[0]): dict(zip(L2['su_cols'], r)) for r in L2['su']}
SC = {int(r[0]): dict(zip(L2['sc_cols'], r)) for r in L2['sc']}
SP = {int(r[0]): dict(zip(L2['sp_cols'], r)) for r in L2['sp']}
PH = {int(r[0]): dict(zip(L1['phase_cols'], r[1:])) for r in L1['phase']}
FL = L3['team']
for i in IDS:
    check(f'shot xG L1=L2 {i}', abs(T1[i]['SHOT_XG'] / 30 - SU[i]['SHOT_XG']) < 0.002)
    check(f'shots_chk {i}', abs(FL[str(i)]['shots_chk'] - T1[i]['SHOT_XG']) < 0.01)
    check(f'GF = goals + opp own goals {i}', T[i]['GF'] == T1[i]['GOALS'] + T1[i]['A_OWNGOALS'])
    check(f'goal bins for {i}', sum(FL[str(i)]['for']) == T[i]['GF'])
    check(f'goal bins against {i}', sum(FL[str(i)]['against']) == T[i]['GA'])
    check(f'style matches snapshot {i}', [round(x, 4) for x in next(s for s in STYLE if s[0] == i)[1:]] == [round(x, 4) for x in next(s for s in SNAP['style'] if int(s[0]) == i)[1:]])

def team_row(i):
    s, u, c, p, ph, f = T1[i], SU[i], SC[i], SP[i], PH[i], FL[str(i)]
    reds = round((u['RED_CARD'] + u['SECOND_YELLOW_CARD']) * 30)
    return dict(
        id=i, P=T[i]['P'], W=T[i]['W'], D=T[i]['D'], L=T[i]['L'], GF=T[i]['GF'], GA=T[i]['GA'], raw=T[i]['pts'], ded=DED[i], pts=T[i]['pts'] - DED[i],
        ph=T[i]['ph'], pa=T[i]['pa'], gfh=T[i]['gfh'], gah=T[i]['gah'], gfa=T[i]['gfa'], gaa=T[i]['gaa'], p1=s['pts_h1'], p2=s['pts_h2'],
        xpts=s['xPts'], xg=s['SHOT_XG'], xga=s['A_SHOT_XG'], pxg=s['PACKING_XG'], pxga=s['A_PACKING_XG'], sh=s['SHOT_AT_GOAL_NUMBER'], sha=s['A_SHOT_AT_GOAL_NUMBER'],
        og_for=s['A_OWNGOALS'],
        xg_ph={k: s['SHOT_XG_AT_PHASE_' + k] for k in ('IN_POSSESSION', 'ATTACKING_TRANSITION', 'SET_PIECE', 'SECOND_BALL')},
        xga_ph={k: s['A_SHOT_XG_AT_PHASE_' + k] for k in ('IN_POSSESSION', 'ATTACKING_TRANSITION', 'SET_PIECE', 'SECOND_BALL')},
        g_ph={k: s['GOALS_AT_PHASE_' + k] for k in ('IN_POSSESSION', 'ATTACKING_TRANSITION', 'SET_PIECE', 'SECOND_BALL')},
        ga_ph={k: s['A_GOALS_AT_PHASE_' + k] for k in ('IN_POSSESSION', 'ATTACKING_TRANSITION', 'SET_PIECE', 'SECOND_BALL')},
        pen=[s['GOALS_BY_ACTION_PENALTY_KICK'], s['SHOT_XG_BY_ACTION_PENALTY_KICK'], s['A_GOALS_BY_ACTION_PENALTY_KICK'], s['A_SHOT_XG_BY_ACTION_PENALTY_KICK']],
        hdr=[s['GOALS_BY_ACTION_HEADER'], s['SHOT_XG_BY_ACTION_HEADER'], s['A_GOALS_BY_ACTION_HEADER'], s['A_SHOT_XG_BY_ACTION_HEADER']],
        lrs=[s['GOALS_BY_ACTION_LONG_RANGE_SHOT'], s['SHOT_XG_BY_ACTION_LONG_RANGE_SHOT'], s['A_GOALS_BY_ACTION_LONG_RANGE_SHOT'], s['A_SHOT_XG_BY_ACTION_LONG_RANGE_SHOT']],
        su={k: u[k] for k in L2['su_cols'][3:]}, sc={k: c[k] for k in L2['sc_cols'][2:]}, sp={k: p[k] for k in L2['sp_cols'][1:]},
        phase=ph, form=L1['form'][str(i)], flow=f, reds=reds,
        style=next(x for x in SNAP['style'] if int(x[0]) == i)[1:],   # full precision (L11); equals team-report STYLE at 4 dp (checked above)
    )
TEAMS = {i: team_row(i) for i in IDS}
red_list = collections.Counter(r[1] for r in REDS['rows'])
for i in IDS:
    check(f'red cards KPI vs event list {i}', TEAMS[i]['reds'] == red_list.get(i, 0))
check('43 dismissals', len(REDS['rows']) == 43)

# ---------- players ----------
names = {}
for sq, rows in FP['players'].items():
    for r in rows: names[(int(sq), r[0])] = r
P5 = {(r[0], r[1]): dict(zip(L5['cols'], r)) for r in L5['rows']}
def fpv(sq, pid): return names.get((sq, pid), [None, None, 0, 0, 0, 0, 0])
for sq, v in FP['summary_gf_fp_shotgoals_owngoalsCommitted'].items():
    sq = int(sq)
    check(f'fp summary GF {sq}', v[0] == T[sq]['GF'])
    check(f'fp sum {sq}', sum(r[3] for r in FP['players'][str(sq)]) == v[1])
    check(f'goals sum {sq}', abs(sum(x['GOALS'] for k, x in P5.items() if k[0] == sq) - v[2]) < 1e-6)
    check(f'shot goals = GF - opp OG {sq}', v[2] == T1[sq]['GOALS'])
POSAB = ['GK', 'CB', 'RB', 'LB', 'DM', 'CM', 'AM', 'RW', 'LW', 'ST']
def poslab(sq, pid, only=None):
    sh = P5[(sq, pid)]['shares']
    items = sorted(((k, v) for k, v in sh.items() if (only is None or k in only) and v >= 0.95), key=lambda x: -x[1])
    return [[k, v] for k, v in items[:3]]   # raw; rounded half-up only when displayed
lists = {}
for g in ['overall', 'CB', 'FB', 'CM', 'OM', 'ST', 'GK']:
    cols = L4[g + '_cols']; rows = [dict(zip(cols, r)) for r in L4[g]]
    n = {'overall': 20, 'CB': 20, 'FB': 20, 'CM': 20, 'OM': 20, 'ST': 10, 'GK': len(rows)}[g]
    only = {'CB': {'CB'}, 'FB': {'RB', 'LB'}, 'CM': {'DM', 'CM'}, 'OM': {'AM', 'RW', 'LW'}, 'ST': {'ST'}, 'GK': {'GK'}}.get(g)
    out = []
    key = 'GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG' if g == 'GK' else 'IMPECT_SCORE_PACKING'
    shown2 = lambda v: Decimal(repr(float(v))).quantize(Decimal('0.01'), ROUND_HALF_UP)
    while n < len(rows) and shown2(rows[n][key]) == shown2(rows[n - 1][key]): n += 1   # a tie at the cut-off is listed too
    check(f'{g} list cut-off not tied with the next row', n == len(rows) or shown2(rows[n][key]) != shown2(rows[n - 1][key]))
    for r in rows[:n]:
        sq, pid = int(r['squadId']), int(r['playerId'])
        p5 = P5[(sq, pid)]
        grp_share = sum(v for k, v in p5['shares'].items() if only is None or k in only)
        if g != 'overall': check(f'{g} share L4~L5 {pid}', abs(grp_share - (r.get('share_ps') or r['share'])) < 0.06)
        else: check(f'overall share {pid}', abs(p5['share'] - r['share']) < 0.06)
        f = fpv(sq, pid)
        d = dict(rk=r['rank'], sq=sq, id=pid, name=r['playerName'], share=r.get('share_ps') or r['share'], tot=p5['share'],
                 pos=poslab(sq, pid, None), goals=int(p5['GOALS']), pens=int(p5['GOALS_BY_ACTION_PENALTY_KICK']), fp=int(f[3]),
                 xg=p5['SHOT_XG'], xa=p5['EXPECTED_GOAL_ASSISTS'])
        for c in cols[7:]:
            if c != 'share_ps': d[c] = r[c]
        out.append(d)
    # rank check: sorted by score desc
    key = 'GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG' if g == 'GK' else 'IMPECT_SCORE_PACKING'
    check(f'{g} sorted', all(rows[k][key] >= rows[k + 1][key] for k in range(len(rows) - 1)))
    check(f'{g} min share >= 8', all((r.get('share_ps') or r['share']) >= 8 - 1e-6 for r in rows))
    lists[g] = dict(pool=L4['pool_' + g], rows=out)
# ---------- Impect squad rating, opponent levels, receiving zones (ad-hoc pull L8, iteration 1915) ----------
L8 = R('L8_team_extra')
check('L8 iteration 1915', L8['iterationId'] == 1915)
check('ISR dates bracket the season', L8['isr_dates'] == ['2026-03-03', '2026-11-10'] and L8['first_match'] == '2026-03-06')
for i in IDS:
    TEAMS[i]['isr0'] = L8['isr'][L8['isr_dates'][0]][str(i)]
    TEAMS[i]['isr1'] = L8['isr'][L8['isr_dates'][1]][str(i)]
    TEAMS[i]['isr_ser'] = [[d, L8['isr_series'][d][str(i)]] for d in sorted(L8['isr_series'])]
check('ISR in (0,1)', all(0 < TEAMS[i][k] < 1 for i in IDS for k in ('isr0', 'isr1')))
LEV = ['TOP', 'HIGH', 'AVERAGE', 'BOTTOM']
MC = L8['match_cols']; MR = [dict(zip(MC, r)) for r in L8['matches']]
check('480 team-matches', len(MR) == 480)
check('opponent level known for every match', all(r['opponentLevel'] in LEV for r in MR))
byk = {(r['matchId'], r['squadId']): r for r in MR}
check('team-match rows mirror', all((r['matchId'], r['opponentSquadId']) in byk and byk[(r['matchId'], r['opponentSquadId'])]['goalsTeam'] == r['goalsOpponent']
                                    and abs(byk[(r['matchId'], r['opponentSquadId'])]['xgT'] - r['xgO']) < 1e-9 for r in MR))
TROW = {r[0]: r for r in TABLE}
for i in IDS:
    rows = [r for r in MR if r['squadId'] == i]
    lv = {}
    for L in LEV:
        rr = [r for r in rows if r['opponentLevel'] == L]
        w = sum(1 for r in rr if r['goalsTeam'] > r['goalsOpponent']); d = sum(1 for r in rr if r['goalsTeam'] == r['goalsOpponent'])
        lv[L] = dict(n=len(rr), w=w, d=d, l=len(rr) - w - d, pts=3 * w + d, gf=sum(r['goalsTeam'] for r in rr), ga=sum(r['goalsOpponent'] for r in rr),
                     xg=sum(r['xgT'] for r in rr), xga=sum(r['xgO'] for r in rr))
    TEAMS[i]['lev'] = lv
    check(f'opp level matches = 30 {i}', sum(v['n'] for v in lv.values()) == 30)
    check(f'opp level points = points before deductions {i}', sum(v['pts'] for v in lv.values()) == RAWPTS[i])
    check(f'opp level goals = table GF/GA {i}', sum(v['gf'] for v in lv.values()) == TROW[i][4] and sum(v['ga'] for v in lv.values()) == TROW[i][5])
    check(f'opp level xG = season xG {i}', abs(sum(v['xg'] for v in lv.values()) - TEAMS[i]['xg']) < 0.01 and abs(sum(v['xga'] for v in lv.values()) - TEAMS[i]['xga']) < 0.01)
LEVN = {L: sum(TEAMS[i]['lev'][L]['n'] for i in IDS) for L in LEV}
check('level counts sum to 480', sum(LEVN.values()) == 480)
RZ = ['BTL', 'OUT_WIDE', 'FDR', 'IN_THE_BOX']
for i in IDS:
    rc = L8['recv'][str(i)]
    check(f'recv matches 30 {i}', rc['matches'] == 30)
    check(f'recv iteration = match mean {i}', all(abs(rc['own'][k] - rc['own_matchmean'][k]) < 0.01 for k in rc['own']))
    kk = lambda z: 'BYPASSED_OPPONENTS_RECEIVING_BY_ACTION_AVAILABILITY_' + z
    check(f'recv zones <= total {i}', sum(rc['own'][kk(z)] for z in RZ) <= rc['own']['BYPASSED_OPPONENTS_RECEIVING'] + 1e-6)
    TEAMS[i]['recv'] = {'own': {z: rc['own'][kk(z)] for z in RZ}, 'conc': {z: rc['conceded'][kk(z)] for z in RZ},
                        'own_n': {z: rc['own']['BYPASSED_OPPONENTS_RECEIVING_NUMBER_BY_ACTION_AVAILABILITY_' + z] for z in RZ}}
# league balance: every team-match is someone's opponent, so league own total = league conceded total
for z in RZ:
    check(f'recv league own = conceded {z}', abs(sum(TEAMS[i]['recv']['own'][z] for i in IDS) - sum(TEAMS[i]['recv']['conc'][z] for i in IDS)) < 0.05)

# ---------- shot xG, post-shot xG and goals for and against (ad-hoc pull L9, iteration 1915) ----------
L9 = R('L9_psxg')
check('L9 iteration 1915', L9['iterationId'] == 1915)
P9 = {int(r[0]): dict(zip(L9['cols'], r)) for r in L9['rows']}
check('L9 covers the 16 clubs', sorted(P9) == sorted(IDS))
for i in IDS:
    q = P9[i]
    check(f'L9 matches 30 {i}', q['matches'] == 30 and q['IT_matches'] == 30)
    check(f'L9 goals = table GF/GA {i}', q['goalsTeam'] == TROW[i][4] and q['goalsOpponent'] == TROW[i][5])
    check(f'L9 GF = goals + opponent own goals {i}', q['goalsTeam'] == q['GOALS'] + q['O_OWNGOALS'] and q['goalsOpponent'] == q['O_GOALS'] + q['OWNGOALS'])
    check(f'L9 opponent own goals = A_OWNGOALS {i}', q['O_OWNGOALS'] == TEAMS[i]['og_for'])
    check(f'L9 shot xG = season xG {i}', abs(q['SHOT_XG'] - TEAMS[i]['xg']) < 0.01 and abs(q['O_SHOT_XG'] - TEAMS[i]['xga']) < 0.01)
    check(f'L9 shots = season shots {i}', q['SHOT_AT_GOAL_NUMBER'] == TEAMS[i]['sh'] and q['O_SHOT_AT_GOAL_NUMBER'] == TEAMS[i]['sha'])
    check(f'L9 conceded = opponent values {i}', q['CONCEDED_GOALS'] == q['O_GOALS'] and abs(q['CONCEDED_POSTSHOT_XG'] - q['O_POSTSHOT_XG']) < 0.05
          and abs(q['CONCEDED_SHOT_XG'] - q['O_SHOT_XG']) < 0.05)
    check(f'L9 iteration per-match = match sums / 30 {i}', all(abs(q['IT_' + c] * 30 - q[c]) < 0.05 for c in ('SHOT_XG', 'POSTSHOT_XG', 'GOALS', 'SHOT_AT_GOAL_NUMBER_ON_TARGET')))
    check(f'L9 goals = successful shots {i}', q['GOALS'] == q['SHOT_AT_GOAL_NUMBER_SUCCESS'] and q['GOALS'] <= q['SHOT_AT_GOAL_NUMBER_ON_TARGET'] <= q['SHOT_AT_GOAL_NUMBER'])
    TEAMS[i]['fin'] = dict(g=int(q['GOALS']), xg=q['SHOT_XG'], ps=q['POSTSHOT_XG'], sot=int(q['SHOT_AT_GOAL_NUMBER_ON_TARGET']),
                           ga=int(q['O_GOALS']), xga=q['O_SHOT_XG'], psa=q['O_POSTSHOT_XG'], sota=int(q['O_SHOT_AT_GOAL_NUMBER_ON_TARGET']))
for a, b in (('g', 'ga'), ('ps', 'psa'), ('sot', 'sota'), ('xg', 'xga')):
    check(f'L9 league balance {a}', abs(sum(TEAMS[i]['fin'][a] for i in IDS) - sum(TEAMS[i]['fin'][b] for i in IDS)) < 0.01)
FIN = {k: round(sum(TEAMS[i]['fin'][k] for i in IDS), 4) for k in ('g', 'xg', 'ps', 'sot')}
# ---------- penalties (ad-hoc pull L10: every penalty kick event) -> non-penalty basis for the finishing page ----------
L10 = R('L10_pens')
check('L10 iteration 1915', L10['iterationId'] == 1915)
PK = [dict(zip(L10['cols'], r)) for r in L10['rows']]
PS10 = {int(r[0]): dict(zip(L10['sums_cols'], r)) for r in L10['sums']}
check('L10 penalties in regular periods only', all(r['periodId'] in (1, 2) for r in PK))
check('L10 penalty events unique', len({r['eventId'] for r in PK}) == len(PK))
check('L10 each penalty has its opponent', all((r['matchId'], r['opponentSquadId']) in byk and byk[(r['matchId'], r['squadId'])]['opponentSquadId'] == r['opponentSquadId'] for r in PK))
check('L10 result values', all(r['result'] in ('SUCCESS', 'FAIL') for r in PK))
check('L10 scored penalties have post-shot xG', all(r['POSTSHOT_XG'] is not None for r in PK if r['result'] == 'SUCCESS'))
def pk(i, side):
    rr = [r for r in PK if r['squadId' if side == 'for' else 'opponentSquadId'] == i]
    return dict(n=len(rr), g=sum(1 for r in rr if r['result'] == 'SUCCESS'), xg=sum(r['SHOT_XG'] for r in rr),
                ps=sum(r['POSTSHOT_XG'] or 0 for r in rr), sot=sum(1 for r in rr if r['POSTSHOT_XG'] is not None))
for i in IDS:
    a, b, q = pk(i, 'for'), pk(i, 'against'), PS10[i]
    check(f'L10 events = match-sum penalty children {i}', a['n'] == q['SHOT_AT_GOAL_NUMBER_BY_ACTION_PENALTY_KICK'] and a['g'] == q['GOALS_BY_ACTION_PENALTY_KICK'] and abs(a['xg'] - q['SHOT_XG_BY_ACTION_PENALTY_KICK']) < 0.01)
    check(f'L10 events = L2 penalty totals for/against {i}', a['g'] == TEAMS[i]['pen'][0] and abs(a['xg'] - TEAMS[i]['pen'][1]) < 0.01 and b['g'] == TEAMS[i]['pen'][2] and abs(b['xg'] - TEAMS[i]['pen'][3]) < 0.01)
    f = TEAMS[i]['fin']
    np_ = dict(g=f['g'] - a['g'], xg=f['xg'] - a['xg'], ps=f['ps'] - a['ps'], sot=f['sot'] - a['sot'],
               ga=f['ga'] - b['g'], xga=f['xga'] - b['xg'], psa=f['psa'] - b['ps'], sota=f['sota'] - b['sot'])
    check(f'L10 non-penalty values non-negative {i}', all(v > -1e-9 for v in np_.values()))
    TEAMS[i]['finnp'] = np_; TEAMS[i]['pk'] = dict(f=a, a=b)
check('L10 league penalty goals = league total', sum(1 for r in PK if r['result'] == 'SUCCESS') == sum(TEAMS[i]['pen'][0] for i in IDS))
PKL = dict(n=len(PK), g=sum(1 for r in PK if r['result'] == 'SUCCESS'), xg=round(sum(r['SHOT_XG'] for r in PK), 4),
           ps=round(sum(r['POSTSHOT_XG'] or 0 for r in PK), 4), sot=sum(1 for r in PK if r['POSTSHOT_XG'] is not None))
FINNP = {k: round(sum(TEAMS[i]['finnp'][k] for i in IDS), 4) for k in ('g', 'xg', 'ps', 'sot')}
check('L10 league non-penalty + penalties = all shots', all(abs(FINNP[k] + PKL[k] - FIN[k]) < 0.01 for k in ('g', 'xg', 'ps', 'sot')))

# ---------- Impect player profiles (published player_iteration_profile_scores, iteration 1915) ----------
# Best fit = highest published profile score among the profiles whose position set overlaps the list's
# position group AND in whose position set the player has >= 8 full-match equivalents (the report's floor).
# Profiles whose displayed whole percent equals the best one are all listed. None reached -> no profile shown.
L7 = R('L7_profiles')
check('profiles iteration 1915', L7['iterationId'] == 1915)
PGRP = {'CB': {'CENTRAL_DEFENDER'}, 'FB': {'RIGHT_WINGBACK_DEFENDER', 'LEFT_WINGBACK_DEFENDER'}, 'CM': {'DEFENSE_MIDFIELD', 'CENTRAL_MIDFIELD'},
        'OM': {'ATTACKING_MIDFIELD', 'RIGHT_WINGER', 'LEFT_WINGER'}, 'ST': {'CENTER_FORWARD'}, 'GK': {'GOALKEEPER'}}
def pct(v): return int(v * 100 + 0.5)  # half-up whole percent
for g, grp in PGRP.items():
    src = L7['lists'][g]
    check(f'profile list ids {g}', [[r['sq'], r['id']] for r in src['rows']] == [[r['sq'], r['id']] for r in lists[g]['rows']])
    check(f'profile set {g}', src['profiles'] == sorted(p for p, ps in L7['positions'].items() if set(ps) & grp))
    for r, pr in zip(lists[g]['rows'], src['rows']):
        check(f'profile scores in [0,1] {g} {r["id"]}', all(0 <= v <= 1 for v in pr['scores'].values()))
        cand = sorted(((v, p) for p, v in pr['scores'].items() if pr['setShare'].get(','.join(sorted(L7['positions'][p])), 0) >= 8), reverse=True)
        if not cand:
            r['prof'] = None; continue
        top = pct(cand[0][0])
        r['prof'] = [[p, pct(v)] for v, p in cand if pct(v) == top]
        r['prof_set'] = round(max(pr['setShare'][','.join(sorted(L7['positions'][p]))] for p, _ in r['prof']), 1)
check('profiles: one FB without a qualifying set', sum(1 for g in PGRP for r in lists[g]['rows'] if r['prof'] is None) == 1)

# scorers & final-pass assists (all players, per club entry)
allp = [dict(sq=k[0], id=k[1], name=names[k][1] if k in names else None, goals=int(v['GOALS']), pens=int(v['GOALS_BY_ACTION_PENALTY_KICK']), xg=v['SHOT_XG'],
             fp=int(fpv(*k)[3]), xa=v['EXPECTED_GOAL_ASSISTS'], share=v['share']) for k, v in P5.items()]
for p in allp:
    if p['goals'] or p['fp']: check(f'name present {p["id"]}', p['name'])
def top(key, n=20):
    s = sorted([p for p in allp if p[key] > 0], key=lambda p: (-p[key], p['name']))
    cut = s[n - 1][key]
    return [p for p in s if p[key] >= cut]
scorers, assisters = top('goals'), top('fp')
for p in scorers[:12]: check(f'scorer KPI == event goals {p["id"]}', p['goals'] == int(fpv(p['sq'], p['id'])[5]))

# ---------- assemble ----------
LD = dict(fin=FIN, finnp=FINNP, pkl=PKL, levn=LEVN, isr_dates=L8['isr_dates'], ids=IDS, name=NAME, en_s=EN_S, zh=ZH, zs=ZS, crest=CREST, teams=TEAMS, h2h=h2h_rows,
          league=dict(n=240, hw=hw, dr=dr, aw=aw, goals=goals, hgoals=hgoals, agoals=goals - hgoals, sc=sc.most_common(10), btts=btts, o25=o25, nil=nil,
                      bins=L3['lg_bins'], stop=L3['lg_stop'], first=L3['first_goal'], forms=L1['form_league'], n_start=L1['n_start_rows'],
                      corner_types=L2['corner_types'], lg_sp=L2['lg_sp'], first_date=first_date, last_date=last_date,
                      pens=[sum(TEAMS[i]['pen'][0] for i in IDS), round(sum(TEAMS[i]['pen'][1] for i in IDS), 2)],
                      hdr=[sum(TEAMS[i]['hdr'][0] for i in IDS), round(sum(TEAMS[i]['hdr'][1] for i in IDS), 2)],
                      lrs=[sum(TEAMS[i]['lrs'][0] for i in IDS), round(sum(TEAMS[i]['lrs'][1] for i in IDS), 2)],
                      og=sum(TEAMS[i]['og_for'] for i in IDS), reds=len(REDS['rows']), xg=round(sum(TEAMS[i]['xg'] for i in IDS), 2),
                      shots=sum(TEAMS[i]['sh'] for i in IDS)),
          lists=lists, scorers=scorers, assisters=assisters, sim_date=L6['sim_date'][:10], checks_failed=[c for c in chk if not c[1]], n_checks=len(chk))
open(f'{B}/data_league.js', 'w', encoding='utf8').write('// Generated by build_facts.py from raw Impect pulls (iteration 1915). Do not edit by hand.\nwindow.LD = ' + json.dumps(LD, ensure_ascii=False) + ';\n')
json.dump(LD, open(f'{B}/facts.json', 'w'), ensure_ascii=False, indent=0)
print('checks', len(chk), 'failed', sum(1 for c in chk if not c[1]))
