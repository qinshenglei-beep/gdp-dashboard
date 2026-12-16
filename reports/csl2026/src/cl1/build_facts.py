# China League One 2026 (Impect iteration 2452), sample edition: Impect has data for 162 of the 240 scheduled league matches.
# Build data_cl1.js / facts.json from the raw Impect pulls in raw/ only. Every number shown in the report comes from here.
# Team values are per match over each club's own sample (Impect's squad_iteration_* values are already sum / matches);
# asserts guard cross-source consistency. Adapted from ../league/build_facts.py (CSL 2026).
import json, collections, os
from decimal import Decimal, ROUND_HALF_UP
B = os.path.dirname(os.path.abspath(__file__))
R = lambda f: json.load(open(f'{B}/raw/{f}.json'))
A, FL3, C, D = R('A_team'), R('B_flow'), R('C_fp_pens'), R('D_players')
IT = 2452
L1, L2, L6, L9 = A['L1'], A['L2'], A['L6'], A['L9']
L4, L5, L7, L8 = D['L4'], D['L5'], D['L7'], D['L8']
FP, L10 = C['fp'], C['pens']
chk = []
def check(name, ok):
    chk.append([name, bool(ok)])
    if not ok: print('CHECK FAILED:', name)

# ---------- clubs ----------
SQ = {int(r[0]): dict(name=r[1], img=r[2]) for r in A['squads']}
# Chinese club names (report translation of the Impect names); listing order = pinyin order of the Chinese name (no league table in this edition)
ZH = {2117: "长春亚泰", 17819: "大连鲲城", 17834: "定南赣联", 17816: "佛山南狮", 17836: "广东广州豹", 17821: "广西恒宸", 3515: "梅州客家", 17832: "南京城市",
      5055: "南通支云", 17831: "陕西联合", 17818: "上海嘉定汇龙", 17814: "深圳青年人", 17813: "石家庄功夫", 17815: "苏州东吴", 17833: "无锡吴钩", 17835: "延边龙鼎"}
ZS = {2117: "长春", 17819: "大连", 17834: "定南", 17816: "佛山", 17836: "广州豹", 17821: "广西", 3515: "梅州", 17832: "南京",
      5055: "南通", 17831: "陕西", 17818: "嘉定", 17814: "深圳", 17813: "石家庄", 17815: "苏州", 17833: "无锡", 17835: "延边"}
EN_S = {2117: "Changchun", 17819: "Dalian K'un", 17834: "Dingnan", 17816: "Foshan", 17836: "GZ-Power", 17821: "Guangxi", 3515: "Meizhou", 17832: "Nanjing",
        5055: "Nantong", 17831: "Shaanxi", 17818: "Jiading", 17814: "Shenzhen Jrs", 17813: "Shijiazhuang", 17815: "Suzhou", 17833: "Wuxi", 17835: "Yanbian"}
IDS = list(ZH)
NAME = {i: SQ[i]['name'] for i in IDS}
CREST = {i: SQ[i]['img'] for i in IDS}
check('16 clubs, names for every Impect squad', sorted(IDS) == sorted(SQ) and len(IDS) == 16)
check('crest URLs present', all(CREST[i].startswith('https://') for i in IDS))

# ---------- sample coverage (schedule from match_data: every scheduled match, available or not) ----------
SCH = [dict(zip(['matchId', 'date', 'md', 'h', 'a', 'available', 'result', 'isrH', 'isrA'], r)) for r in L6['schedule']]
check('240 scheduled matches', len(SCH) == 240 and len({r['matchId'] for r in SCH}) == 240)
check('every club scheduled 30 times', all(sum(1 for r in SCH if i in (r['h'], r['a'])) == 30 for i in IDS))
AV = [r for r in SCH if r['available']]
NM = len(AV)
check('162 available matches', NM == 162 == L6['n'] == L1['league']['n_matches'] == L2['sp_matches'])
check('available = has a result (no played-but-missing and no result-without-data)', all((r['result'] is not None and r['result'] == r['result']) == bool(r['available']) for r in SCH))
isr_ok = lambda v: v is not None and v == v
NOISR = [r['matchId'] for r in SCH if not (isr_ok(r['isrH']) and isr_ok(r['isrA']))]
# Guangxi Hengchen has no Impect squad rating before its first match (matchday 1 v Dingnan, not in the sample): that one value is left out of the schedule mean
check('ISR known for every scheduled match except Guangxi on matchday 1', NOISR == [306937] and all(isr_ok(r['isrH']) and isr_ok(r['isrA']) for r in AV))
SAMPLE = {}
for i in IDS:
    allm = [r for r in SCH if i in (r['h'], r['a'])]; sm = [r for r in allm if r['available']]
    oi = lambda r: r['isrA'] if r['h'] == i else r['isrH']
    SAMPLE[i] = dict(n=len(sm), miss=len(allm) - len(sm), nh=sum(1 for r in sm if r['h'] == i), na=sum(1 for r in sm if r['a'] == i),
                     opp_isr_s=sum(oi(r) for r in sm) / len(sm), opp_isr_all=sum(oi(r) for r in allm if isr_ok(oi(r))) / sum(1 for r in allm if isr_ok(oi(r))),
                     n_isr_all=sum(1 for r in allm if isr_ok(oi(r))),
                     mds=sorted(r['md'] + 1 for r in sm))
check('sample team-matches = 2 x matches', sum(SAMPLE[i]['n'] for i in IDS) == 2 * NM)
check('missing team-matches = 2 x 78', sum(SAMPLE[i]['miss'] for i in IDS) == 2 * (240 - NM))
MDN = collections.Counter(r['md'] for r in AV)

# ---------- results-derived figures (sample) ----------
M = L6['matches']  # id, date, matchday idx, home, away, hg, ag, score
check('L6 match list = available schedule rows', sorted(m[0] for m in M) == sorted(r['matchId'] for r in AV))
T = {i: dict(P=0, W=0, D=0, L=0, GF=0, GA=0, pts=0, ph=0, pa=0) for i in IDS}
for m in M:
    h, a, hg, ag = m[3], m[4], int(m[5]), int(m[6])
    check(f'scores are whole {m[0]}', hg == m[5] and ag == m[6])
    for t, gf, ga, home in ((h, hg, ag, 1), (a, ag, hg, 0)):
        r = T[t]; r['P'] += 1; r['GF'] += gf; r['GA'] += ga
        p = 3 if gf > ga else 1 if gf == ga else 0
        r['W' if p == 3 else 'D' if p == 1 else 'L'] += 1; r['pts'] += p
        if home: r['ph'] += p
        else: r['pa'] += p
TC = L1['T_cols']; T1 = {int(r[0]): dict(zip(TC, r)) for r in L1['T']}
for i in IDS:
    r, s = T[i], T1[i]
    check(f'L1 vs results {i}', (r['P'], r['W'], r['D'], r['L'], r['GF'], r['GA'], r['pts'], r['ph'], r['pa']) == (s['P'], s['W'], s['D'], s['L'], s['GF'], s['GA'], s['pts_raw'], s['pts_home'], s['pts_away']))
    check(f'sample size = schedule count {i}', r['P'] == SAMPLE[i]['n'] and s['n_home'] == SAMPLE[i]['nh'] and s['n_away'] == SAMPLE[i]['na'])

# ---------- league totals (sample) ----------
lg = L1['league']
hw = sum(1 for m in M if m[5] > m[6]); dr = sum(1 for m in M if m[5] == m[6]); aw = NM - hw - dr
goals = sum(int(m[5]) + int(m[6]) for m in M); hgoals = sum(int(m[5]) for m in M)
check('league W/D/L', (hw, dr, aw) == (lg['home_W'], lg['D'], lg['away_W']))
check('league goals', goals == lg['goals'] == FL3['n_goals'] == sum(FL3['lg_bins']))
sc = collections.Counter(f"{int(m[5])}-{int(m[6])}" for m in M)
btts = sum(1 for m in M if m[5] > 0 and m[6] > 0); o25 = sum(1 for m in M if m[5] + m[6] > 2); nil = sum(1 for m in M if m[5] + m[6] == 0)
check('btts/o25/0-0', (btts, o25, nil) == (lg['btts'], lg['o25'], lg['cs0']))
first_date, last_date = min(m[1] for m in M), max(m[1] for m in M)
check('first-goal matches = matches with a goal', FL3['first_goal']['matches_with_goal'] == NM - nil)

# ---------- team metrics ----------
SU = {int(r[0]): dict(zip(L2['su_cols'], r)) for r in L2['su']}
SC = {int(r[0]): dict(zip(L2['sc_cols'], r)) for r in L2['sc']}
SP = {int(r[0]): dict(zip(L2['sp_cols'], r)) for r in L2['sp']}
PH = {int(r[0]): dict(zip(L1['phase_cols'], r[1:])) for r in L1['phase']}
STY = {int(r[0]): r for r in A['style']}
FL = FL3['team']
for i in IDS:
    n = T[i]['P']
    check(f'iteration matches = sample {i}', SU[i]['matches'] == n and SC[i]['matches'] == n and STY[i][1] == n)
    check(f'shot xG L1 = L2 x matches {i}', abs(T1[i]['SHOT_XG'] - SU[i]['SHOT_XG'] * n) < 1e-3)
    check(f'shots_chk {i}', abs(FL[str(i)]['shots_chk'] - T1[i]['SHOT_XG']) < 5e-4)
    check(f'GF = goals + opp own goals {i}', T[i]['GF'] == T1[i]['GOALS'] + T1[i]['A_OWNGOALS'])
    check(f'goal bins for {i}', sum(FL[str(i)]['for']) == T[i]['GF'])
    check(f'goal bins against {i}', sum(FL[str(i)]['against']) == T[i]['GA'])
    check(f'phase rows over the sample {i}', PH[i]['matches'] == n and all(0 <= v <= 1 for k, v in PH[i].items() if k != 'matches'))
    check(f'style values in [0,1] {i}', all(0 <= v <= 1 for v in STY[i][2:]))
    st = FL[str(i)]['state']
    check(f'game-state minutes ~ 90+ per match {i}', 90 * n <= sum(v[0] for v in st.values()) <= 105 * n)
    check(f'first-goal/trailed counts within sample {i}', FL[str(i)]['first'][0] <= n and FL[str(i)]['cb'][0] <= n)

def team_row(i):
    s, u, c, p, ph, f = T1[i], SU[i], SC[i], SP[i], PH[i], FL[str(i)]
    n = T[i]['P']
    reds = round((u['RED_CARD'] + u['SECOND_YELLOW_CARD']) * n)
    return dict(
        id=i, P=n, W=T[i]['W'], D=T[i]['D'], L=T[i]['L'], GF=T[i]['GF'], GA=T[i]['GA'], raw=T[i]['pts'], ph=T[i]['ph'], pa=T[i]['pa'],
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
        phase=ph, form=L1['form'][str(i)], flow=f, reds=reds, style=STY[i][2:], sample=SAMPLE[i],
    )
check('sc cols start squadId, matches', L2['sc_cols'][:2] == ['squadId', 'matches'] and L2['su_cols'][:3] == ['squadId', 'squadName', 'matches'])
TEAMS = {i: team_row(i) for i in IDS}
for i in IDS: TEAMS[i]['form_full'] = {k: v for k, v in L1['form_full'][str(i)].items()}
# three most-used formations; when 3rd place is tied, show only the untied ones and a note "n more formations, v starts each"
for i in IDS:
    ff = sorted(L1['form_full'][str(i)].items(), key=lambda kv: (-kv[1], kv[0]))
    if len(ff) > 3 and ff[2][1] == ff[3][1]:
        TEAMS[i]['form'] = {k: v for k, v in ff if v > ff[2][1]}; TEAMS[i]['form_tie'] = [sum(v == ff[2][1] for k, v in ff), ff[2][1]]
    else:
        TEAMS[i]['form'] = dict(ff[:3]); TEAMS[i]['form_tie'] = None
        check(f'top-3 formations agree with Impect order {i}', sorted(ff[:3]) == sorted(L1['form'][str(i)].items()))
for i in IDS:
    check(f'whole-number counts {i}', all(abs(v - round(v)) < 1e-9 for v in (TEAMS[i]['og_for'], *TEAMS[i]['pen'][0::2], *TEAMS[i]['hdr'][0::2], *TEAMS[i]['lrs'][0::2], *TEAMS[i]['g_ph'].values(), *TEAMS[i]['ga_ph'].values())))
    check(f'phase goals = goals {i}', sum(TEAMS[i]['g_ph'].values()) == T1[i]['GOALS'])
    check(f'red-card KPI is whole {i}', abs((SU[i]['RED_CARD'] + SU[i]['SECOND_YELLOW_CARD']) * T[i]['P'] - TEAMS[i]['reds']) < 1e-4)
RC = [dict(zip(A['reds']['cols'], r)) for r in A['reds']['rows']]
red_list = collections.Counter(r['squadId'] for r in RC)
for i in IDS:
    check(f'red cards KPI vs event list {i}', TEAMS[i]['reds'] == red_list.get(i, 0))
check('dismissal rows = card events', len(RC) == A['reds']['card_events'])
fm_full = {int(k): v for k, v in L1['form_full'].items()}
for i in IDS:
    check(f'starting formations = sample {i}', sum(fm_full[i].values()) == T[i]['P'])
check('league starts = 2 x matches', L1['n_start_rows'] == 2 * NM == sum(L1['form_league'].values()))

# ---------- players ----------
FLOOR = L4['floor']
check('portal Analysis floor: ceil(0.25 x most matches of any club)', L4['n'] == max(T[i]['P'] for i in IDS) == 26 and FLOOR == 7)
names = {}
for sq, rows in FP['players'].items():
    for r in rows: names[(int(sq), r[0])] = r
P5 = {(r[0], r[1]): dict(zip(L5['cols'], r)) for r in L5['rows']}
CNT = ('GOALS', 'ASSISTS', 'SHOT_AT_GOAL_NUMBER', 'GOALS_BY_ACTION_PENALTY_KICK')
check('L5 counts are whole numbers within 0.01', all(abs(v[c] - round(v[c])) < 0.01 for v in P5.values() for c in CNT))
for v in P5.values():
    for c in CNT: v[c] = round(v[c])
def fpv(sq, pid): return names.get((sq, pid), [None, None, 0, 0, 0, 0, 0])
for sq, v in FP['summary_gf_fp_shotgoals_owngoalsCommitted'].items():
    sq = int(sq)
    check(f'fp summary GF {sq}', v[0] == T[sq]['GF'])
    check(f'fp sum {sq}', sum(r[3] for r in FP['players'][str(sq)]) == v[1])
    check(f'goals sum {sq}', sum(x['GOALS'] for k, x in P5.items() if k[0] == sq) == v[2])
    check(f'shot goals = GF - opp OG {sq}', v[2] == T1[sq]['GOALS'])
    check(f'final-pass assists <= goals {sq}', v[1] <= v[2])
check('fp summary covers 16 clubs', len(FP['summary_gf_fp_shotgoals_owngoalsCommitted']) == 16)
for (sq, pid), r in names.items():
    check(f'player event goals = KPI goals {pid}', r[4] == P5[(sq, pid)]['GOALS'] if (sq, pid) in P5 else r[4] == 0)
def poslab(sq, pid):
    sh = P5[(sq, pid)]['shares']
    items = sorted(((k, v) for k, v in sh.items() if v >= 0.95), key=lambda x: -x[1])
    return [[k, v] for k, v in items[:3]]
shown2 = lambda v: Decimal(repr(float(v))).quantize(Decimal('0.01'), ROUND_HALF_UP)
lists = {}
for g in ['overall', 'CB', 'FB', 'CM', 'OM', 'ST', 'GK']:
    cols = L4[g + '_cols']; rows = [dict(zip(cols, r)) for r in L4[g]]
    pool = L4['pool_' + g]
    n = min({'overall': 20, 'CB': 20, 'FB': 20, 'CM': 20, 'OM': 20, 'ST': 10, 'GK': pool}[g], pool)
    only = {'CB': {'CB'}, 'FB': {'RB', 'LB'}, 'CM': {'DM', 'CM'}, 'OM': {'AM', 'RW', 'LW'}, 'ST': {'ST'}, 'GK': {'GK'}}.get(g)
    key = 'GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG' if g == 'GK' else 'IMPECT_SCORE_PACKING'
    check(f'{g} pulled rows cover the list', len(rows) >= n and (len(rows) == pool or len(rows) == 40))
    while n < len(rows) and shown2(rows[n][key]) == shown2(rows[n - 1][key]): n += 1   # a tie at the cut-off is listed too
    check(f'{g} list cut-off not tied with the next row', n == len(rows) or shown2(rows[n][key]) != shown2(rows[n - 1][key]))
    check(f'{g} sorted', all(rows[k][key] >= rows[k + 1][key] for k in range(len(rows) - 1)))
    check(f'{g} min share >= floor', all(r['share'] >= FLOOR - 1e-9 for r in rows))
    out = []
    for r in rows[:n]:
        sq, pid = int(r['squadId']), int(r['playerId'])
        p5 = P5[(sq, pid)]
        grp_share = sum(v for k, v in p5['shares'].items() if only is None or k in only)
        if g == 'overall': check(f'overall share = player share {pid}', abs(p5['share'] - p5['shares'].get('GK', 0) - r['share']) < 0.01)
        else: check(f'{g} share L4 = L5 {pid}', abs(grp_share - r['share']) < 1e-3 and (g not in ('CM', 'OM') or abs(r['share_ps'] - r['share']) < 1e-4))
        f = fpv(sq, pid)
        d = dict(rk=r['rank'], sq=sq, id=pid, name=r['playerName'], share=r['share'], tot=p5['share'],
                 pos=poslab(sq, pid), goals=p5['GOALS'], pens=p5['GOALS_BY_ACTION_PENALTY_KICK'], fp=int(f[3]),
                 xg=p5['SHOT_XG'], xa=p5['EXPECTED_GOAL_ASSISTS'])
        for c in cols[7:]:
            if c != 'share_ps': d[c] = r[c]
        out.append(d)
    lists[g] = dict(pool=pool, rows=out)
# ---------- Impect squad rating, opponent levels, receiving zones (L8) ----------
check('L8 iteration', L8['iterationId'] == IT)
check('ISR dates bracket the schedule', L8['isr_dates'][0] < L8['sched_dates'][0] and L8['isr_dates'][1] > L8['sched_dates'][1]
      and L8['sched_dates'] == [min(r['date'] for r in SCH), max(r['date'] for r in SCH)])
for i in IDS:
    TEAMS[i]['isr0'] = L8['isr'][L8['isr_dates'][0]].get(str(i))   # None: Impect had no squad rating for the club before the season
    TEAMS[i]['isr1'] = L8['isr'][L8['isr_dates'][1]][str(i)]
check('ISR in (0,1)', all(TEAMS[i]['isr0'] is None or 0 < TEAMS[i]['isr0'] < 1 for i in IDS) and all(0 < TEAMS[i]['isr1'] < 1 for i in IDS))
check('only one club without a pre-season rating', [i for i in IDS if TEAMS[i]['isr0'] is None] == [17821])
LEV = ['TOP', 'HIGH', 'AVERAGE', 'BOTTOM']
MC = L8['match_cols']; MR = [dict(zip(MC, r)) for r in L8['matches']]
check('team-match rows = 2 x matches', len(MR) == 2 * NM)
check('opponent level known for every match', all(r['opponentLevel'] in LEV for r in MR))
byk = {(r['matchId'], r['squadId']): r for r in MR}
check('team-match rows mirror', all((r['matchId'], r['opponentSquadId']) in byk and byk[(r['matchId'], r['opponentSquadId'])]['goalsTeam'] == r['goalsOpponent']
                                    and abs(byk[(r['matchId'], r['opponentSquadId'])]['xgT'] - r['xgO']) < 1e-9 for r in MR))
for i in IDS:
    rows = [r for r in MR if r['squadId'] == i]
    lv = {}
    for L in LEV:
        rr = [r for r in rows if r['opponentLevel'] == L]
        w = sum(1 for r in rr if r['goalsTeam'] > r['goalsOpponent']); d = sum(1 for r in rr if r['goalsTeam'] == r['goalsOpponent'])
        lv[L] = dict(n=len(rr), w=w, d=d, l=len(rr) - w - d, pts=3 * w + d, gf=sum(r['goalsTeam'] for r in rr), ga=sum(r['goalsOpponent'] for r in rr),
                     xg=sum(r['xgT'] for r in rr), xga=sum(r['xgO'] for r in rr))
    TEAMS[i]['lev'] = lv
    check(f'opp level matches = sample {i}', sum(v['n'] for v in lv.values()) == T[i]['P'])
    check(f'opp level points = sample points {i}', sum(v['pts'] for v in lv.values()) == T[i]['pts'])
    check(f'opp level goals = sample GF/GA {i}', sum(v['gf'] for v in lv.values()) == T[i]['GF'] and sum(v['ga'] for v in lv.values()) == T[i]['GA'])
    check(f'opp level xG = sample xG {i}', abs(sum(v['xg'] for v in lv.values()) - TEAMS[i]['xg']) < 0.01 and abs(sum(v['xga'] for v in lv.values()) - TEAMS[i]['xga']) < 0.01)
LEVN = {L: sum(TEAMS[i]['lev'][L]['n'] for i in IDS) for L in LEV}
check('level counts sum to team-matches', sum(LEVN.values()) == 2 * NM)
RZ = ['BTL', 'OUT_WIDE', 'FDR', 'IN_THE_BOX']
for i in IDS:
    rc = L8['recv'][str(i)]
    check(f'recv matches = sample {i}', rc['matches'] == T[i]['P'])
    check(f'recv iteration = match mean {i}', all(abs(rc['own'][k] - rc['own_matchmean'][k]) < 0.01 for k in rc['own']))
    kk = lambda z: 'BYPASSED_OPPONENTS_RECEIVING_BY_ACTION_AVAILABILITY_' + z
    check(f'recv zones <= total {i}', sum(rc['own'][kk(z)] for z in RZ) <= rc['own']['BYPASSED_OPPONENTS_RECEIVING'] + 1e-6)
    TEAMS[i]['recv'] = {'own': {z: rc['own'][kk(z)] for z in RZ}, 'conc': {z: rc['conceded'][kk(z)] for z in RZ},
                        'own_n': {z: rc['own']['BYPASSED_OPPONENTS_RECEIVING_NUMBER_BY_ACTION_AVAILABILITY_' + z] for z in RZ}}
for z in RZ:
    check(f'recv league own = conceded {z}', abs(sum(TEAMS[i]['recv']['own'][z] * T[i]['P'] for i in IDS) - sum(TEAMS[i]['recv']['conc'][z] * T[i]['P'] for i in IDS)) < 0.1)

# ---------- shot xG, post-shot xG and goals (L9) ----------
check('L9 iteration', L9['iterationId'] == IT and L9['missing'] == 0)
P9 = {int(r[0]): dict(zip(L9['cols'], r)) for r in L9['rows']}
check('L9 covers the 16 clubs', sorted(P9) == sorted(IDS))
for i in IDS:
    q = P9[i]; n = T[i]['P']
    check(f'L9 matches = sample {i}', q['matches'] == n and q['IT_matches'] == n)
    check(f'L9 goals = sample GF/GA {i}', q['goalsTeam'] == T[i]['GF'] and q['goalsOpponent'] == T[i]['GA'])
    check(f'L9 GF = goals + opponent own goals {i}', q['goalsTeam'] == q['GOALS'] + q['O_OWNGOALS'] and q['goalsOpponent'] == q['O_GOALS'] + q['OWNGOALS'])
    check(f'L9 opponent own goals = A_OWNGOALS {i}', q['O_OWNGOALS'] == TEAMS[i]['og_for'])
    check(f'L9 shot xG = season xG {i}', abs(q['SHOT_XG'] - TEAMS[i]['xg']) < 0.01 and abs(q['O_SHOT_XG'] - TEAMS[i]['xga']) < 0.01)
    check(f'L9 shots = season shots {i}', q['SHOT_AT_GOAL_NUMBER'] == TEAMS[i]['sh'] and q['O_SHOT_AT_GOAL_NUMBER'] == TEAMS[i]['sha'])
    check(f'L9 conceded = opponent values {i}', q['CONCEDED_GOALS'] == q['O_GOALS'] and abs(q['CONCEDED_POSTSHOT_XG'] - q['O_POSTSHOT_XG']) < 0.05
          and abs(q['CONCEDED_SHOT_XG'] - q['O_SHOT_XG']) < 0.05)
    check(f'L9 iteration per-match = match sums / n {i}', all(abs(q['IT_' + c] * n - q[c]) < 0.05 for c in ('SHOT_XG', 'POSTSHOT_XG', 'GOALS', 'SHOT_AT_GOAL_NUMBER_ON_TARGET')))
    check(f'L9 goals = successful shots {i}', q['GOALS'] == q['SHOT_AT_GOAL_NUMBER_SUCCESS'] and q['GOALS'] <= q['SHOT_AT_GOAL_NUMBER_ON_TARGET'] <= q['SHOT_AT_GOAL_NUMBER'])
    TEAMS[i]['fin'] = dict(g=int(q['GOALS']), xg=q['SHOT_XG'], ps=q['POSTSHOT_XG'], sot=int(q['SHOT_AT_GOAL_NUMBER_ON_TARGET']),
                           ga=int(q['O_GOALS']), xga=q['O_SHOT_XG'], psa=q['O_POSTSHOT_XG'], sota=int(q['O_SHOT_AT_GOAL_NUMBER_ON_TARGET']))
for a, b in (('g', 'ga'), ('ps', 'psa'), ('sot', 'sota'), ('xg', 'xga')):
    check(f'L9 league balance {a}', abs(sum(TEAMS[i]['fin'][a] for i in IDS) - sum(TEAMS[i]['fin'][b] for i in IDS)) < 0.01)
FIN = {k: sum(TEAMS[i]['fin'][k] for i in IDS) for k in ('g', 'xg', 'ps', 'sot')}
# ---------- penalties (L10: every penalty kick event) -> non-penalty basis ----------
check('L10 iteration', L10['iterationId'] == IT)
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
    a, b, q = pk(i, 'for'), pk(i, 'against'), PS10.get(i, {'SHOT_AT_GOAL_NUMBER_BY_ACTION_PENALTY_KICK': 0, 'GOALS_BY_ACTION_PENALTY_KICK': 0, 'SHOT_XG_BY_ACTION_PENALTY_KICK': 0})
    check(f'L10 events = match-sum penalty children {i}', a['n'] == q['SHOT_AT_GOAL_NUMBER_BY_ACTION_PENALTY_KICK'] and a['g'] == q['GOALS_BY_ACTION_PENALTY_KICK'] and abs(a['xg'] - q['SHOT_XG_BY_ACTION_PENALTY_KICK']) < 0.01)
    check(f'L10 events = L1 penalty totals for/against {i}', a['g'] == TEAMS[i]['pen'][0] and abs(a['xg'] - TEAMS[i]['pen'][1]) < 0.01 and b['g'] == TEAMS[i]['pen'][2] and abs(b['xg'] - TEAMS[i]['pen'][3]) < 0.01)
    f = TEAMS[i]['fin']
    np_ = dict(g=f['g'] - a['g'], xg=f['xg'] - a['xg'], ps=f['ps'] - a['ps'], sot=f['sot'] - a['sot'],
               ga=f['ga'] - b['g'], xga=f['xga'] - b['xg'], psa=f['psa'] - b['ps'], sota=f['sota'] - b['sot'])
    check(f'L10 non-penalty values non-negative {i}', all(v > -1e-9 for v in np_.values()))
    TEAMS[i]['finnp'] = np_; TEAMS[i]['pk'] = dict(f=a, a=b)
check('L10 league penalty goals = league total', sum(1 for r in PK if r['result'] == 'SUCCESS') == sum(TEAMS[i]['pen'][0] for i in IDS))
PKL = dict(n=len(PK), g=sum(1 for r in PK if r['result'] == 'SUCCESS'), xg=sum(r['SHOT_XG'] for r in PK),
           ps=sum(r['POSTSHOT_XG'] or 0 for r in PK), sot=sum(1 for r in PK if r['POSTSHOT_XG'] is not None))
FINNP = {k: sum(TEAMS[i]['finnp'][k] for i in IDS) for k in ('g', 'xg', 'ps', 'sot')}
check('L10 league non-penalty + penalties = all shots', all(abs(FINNP[k] + PKL[k] - FIN[k]) < 0.01 for k in ('g', 'xg', 'ps', 'sot')))

# ---------- Impect player profiles (published player_iteration_profile_scores) ----------
# Best fit = highest published profile score among the profiles whose position set overlaps the list's position group AND in whose
# position set the player has >= FLOOR full-match equivalents. Profiles whose displayed whole percent equals the best one are all listed.
check('profiles iteration', L7['iterationId'] == IT)
PGRP = {'CB': {'CENTRAL_DEFENDER'}, 'FB': {'RIGHT_WINGBACK_DEFENDER', 'LEFT_WINGBACK_DEFENDER'}, 'CM': {'DEFENSE_MIDFIELD', 'CENTRAL_MIDFIELD'},
        'OM': {'ATTACKING_MIDFIELD', 'RIGHT_WINGER', 'LEFT_WINGER'}, 'ST': {'CENTER_FORWARD'}, 'GK': {'GOALKEEPER'}}
def pct(v): return int(v * 100 + 0.5)  # half-up whole percent
NOPROF = 0
for g, grp in PGRP.items():
    src = L7['lists'][g]
    check(f'profile list ids {g}', [[r['sq'], r['id']] for r in src['rows']][:len(lists[g]['rows'])] == [[r['sq'], r['id']] for r in lists[g]['rows']])
    check(f'profile set {g}', src['profiles'] == sorted(p for p, ps in L7['positions'].items() if set(ps) & grp))
    for r, pr in zip(lists[g]['rows'], src['rows']):
        check(f'profile scores in [0,1] {g} {r["id"]}', all(0 <= v <= 1 for v in pr['scores'].values()))
        cand = sorted(((v, p) for p, v in pr['scores'].items() if pr['setShare'].get(','.join(sorted(L7['positions'][p])), 0) >= FLOOR), reverse=True)
        if not cand:
            r['prof'] = None; NOPROF += 1; continue
        top = pct(cand[0][0])
        r['prof'] = [[p, pct(v)] for v, p in cand if pct(v) == top]

# ---------- goals and final-pass assists per 90 (sample matches; players with >= FLOOR full matches for one club) ----------
allp = [dict(sq=k[0], id=k[1], name=names[k][1] if k in names else None, goals=v['GOALS'], pens=v['GOALS_BY_ACTION_PENALTY_KICK'], xg=v['SHOT_XG'],
             fp=int(fpv(*k)[3]), xa=v['EXPECTED_GOAL_ASSISTS'], share=v['share']) for k, v in P5.items()]
for p in allp:
    if p['goals'] or p['fp']: check(f'name present {p["id"]}', p['name'])
elig = [p for p in allp if p['share'] >= FLOOR - 1e-9]
for p in elig: p['g90'] = p['goals'] / p['share']; p['a90'] = p['fp'] / p['share']
def top90(key, cnt, n=20):
    s = sorted([p for p in elig if p[cnt] > 0], key=lambda p: (-float(shown2(p[key])), p['name']))
    cut = shown2(s[n - 1][key])
    return [p for p in s if shown2(p[key]) >= cut]
scorers, assisters = top90('g90', 'goals'), top90('a90', 'fp')
check('per-90 lists sorted on displayed value', all(shown2(a['g90']) >= shown2(b['g90']) for a, b in zip(scorers, scorers[1:])) and all(shown2(a['a90']) >= shown2(b['a90']) for a, b in zip(assisters, assisters[1:])))
check('per-90 eligible players listed with names', all(p['name'] for p in scorers + assisters))

# ---------- assemble ----------
LD = dict(fin=FIN, finnp=FINNP, pkl=PKL, levn=LEVN, isr_dates=L8['isr_dates'], ids=IDS, name=NAME, en_s=EN_S, zh=ZH, zs=ZS, crest=CREST, teams=TEAMS,
          floor=FLOOR, nm=NM, nsched=240, sched=[min(r['date'] for r in SCH), max(r['date'] for r in SCH)], md_n=[MDN.get(k, 0) for k in range(30)], noprof=NOPROF, elig=len(elig),
          league=dict(n=NM, hw=hw, dr=dr, aw=aw, goals=goals, hgoals=hgoals, agoals=goals - hgoals, sc=sc.most_common(10), btts=btts, o25=o25, nil=nil,
                      bins=FL3['lg_bins'], stop=FL3['lg_stop'], first=FL3['first_goal'], forms=L1['form_league'], n_start=L1['n_start_rows'],
                      corner_types=L2['corner_types'], lg_sp=L2['lg_sp'], first_date=first_date, last_date=last_date,
                      pens=[sum(TEAMS[i]['pen'][0] for i in IDS), sum(TEAMS[i]['pen'][1] for i in IDS)],
                      hdr=[sum(TEAMS[i]['hdr'][0] for i in IDS), sum(TEAMS[i]['hdr'][1] for i in IDS)],
                      lrs=[sum(TEAMS[i]['lrs'][0] for i in IDS), sum(TEAMS[i]['lrs'][1] for i in IDS)],
                      og=sum(TEAMS[i]['og_for'] for i in IDS), reds=len(RC), xg=sum(TEAMS[i]['xg'] for i in IDS),
                      shots=sum(TEAMS[i]['sh'] for i in IDS)),
          lists=lists, scorers=scorers, assisters=assisters, checks_failed=[c for c in chk if not c[1]], n_checks=len(chk))
open(f'{B}/data_cl1.js', 'w', encoding='utf8').write('// Generated by build_facts.py from raw Impect pulls (China League One 2026, iteration 2452). Do not edit by hand.\nwindow.LD = ' + json.dumps(LD, ensure_ascii=False) + ';\n')
json.dump(LD, open(f'{B}/facts.json', 'w'), ensure_ascii=False, indent=0)
print('checks', len(chk), 'failed', sum(1 for c in chk if not c[1]))
