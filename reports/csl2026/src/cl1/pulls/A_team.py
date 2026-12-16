# CL1_PULL_A ad-hoc (China League One 2026, iteration 2452): L0 names, L1 team results/phase/formations, L2 team sums/scores/set pieces,
# L6 match list, L9 shot/post-shot xG, red cards, style of play, crests, sample coverage. Full precision (no rounding). Exported as one JSON.
IT = 2452
def J(o): return json.loads(json.dumps(o, default=lambda v: v.item() if hasattr(v, "item") else str(v)))
R = {"iterationId": IT}
# ---- L0
parents = ["SHOT_XG","GOALS","BYPASSED_OPPONENTS","BYPASSED_DEFENDERS","BALL_WIN_REMOVED_OPPONENTS","BYPASSED_OPPONENTS_RECEIVING","OFFENSIVE_TOUCHES","DEFENSIVE_TOUCHES","SHOT_AT_GOAL_NUMBER","BALL_LOSS_REMOVED_TEAMMATES"]
k = load("kpis", columns=["name","parentKpi"], where={"parentKpi": parents})
L0 = {p: [x.replace(p, "") for x in sorted(k[k.parentKpi == p].name) if ("PHASE" in x or "PITCH_POSITION" in x or "BY_ACTION" in x)] for p in parents}
L0["squad_scores"] = sorted(load("squad_scores", columns=["name"]).name)
L0["isc_cols"] = list(load("squad_iteration_scores", where={"iterationId": IT}).columns)
R["L0"] = L0
# ---- L1
sd = load("squad_data", where={"iterationId": IT}, columns=["matchId","squadId","opponentSquadId","goalsTeam","goalsOpponent","home","matchDayIndex","date"])
sd["pts"] = np.where(sd.goalsTeam > sd.goalsOpponent, 3, np.where(sd.goalsTeam == sd.goalsOpponent, 1, 0))
sd["W"] = (sd.pts == 3).astype(int); sd["D"] = (sd.pts == 1).astype(int); sd["L"] = (sd.pts == 0).astype(int)
ms = load("squad_match_scores", where={"iterationId": IT}, columns=["matchId","squadId","EXPECTED_POINTS_SHOT_XG","WIN_PROBABLITY_SHOT_XG","DRAW_PROBABILITY_SHOT_XG"])
PH = ["IN_POSSESSION","ATTACKING_TRANSITION","SET_PIECE","SECOND_BALL"]
cols = ["SHOT_XG","PACKING_XG","GOALS","OWNGOALS","SHOT_AT_GOAL_NUMBER"]+[f"SHOT_XG_AT_PHASE_{p}" for p in PH]+[f"GOALS_AT_PHASE_{p}" for p in PH]+[f"SHOT_AT_GOAL_NUMBER_AT_PHASE_{p}" for p in PH]+["SHOT_XG_BY_ACTION_PENALTY_KICK","GOALS_BY_ACTION_PENALTY_KICK","SHOT_XG_BY_ACTION_HEADER","GOALS_BY_ACTION_HEADER","SHOT_XG_BY_ACTION_LONG_RANGE_SHOT","GOALS_BY_ACTION_LONG_RANGE_SHOT"]
s = load("squad_match_sums", where={"iterationId": IT}, columns=["matchId","squadId"]+cols)
m = sd.merge(ms, on=["matchId","squadId"]).merge(s, on=["matchId","squadId"])
opp = s.rename(columns={c: "A_"+c for c in cols}).rename(columns={"squadId": "opponentSquadId"})
m = m.merge(opp, on=["matchId","opponentSquadId"])
g = m.groupby("squadId")
T = pd.DataFrame({"P": g.size(),"W": g.W.sum(),"D": g.D.sum(),"L": g.L.sum(),"GF": g.goalsTeam.sum(),"GA": g.goalsOpponent.sum(),"pts_raw": g.pts.sum(),
 "xPts": g.EXPECTED_POINTS_SHOT_XG.sum(),"xW": g.WIN_PROBABLITY_SHOT_XG.sum(),"xD": g.DRAW_PROBABILITY_SHOT_XG.sum()})
for c in cols: T[c] = g[c].sum(); T["A_"+c] = g["A_"+c].sum()
hm = m[m.home].groupby("squadId"); aw = m[~m.home].groupby("squadId")
T["pts_home"] = hm.pts.sum(); T["pts_away"] = aw.pts.sum(); T["n_home"] = hm.size(); T["n_away"] = aw.size()
T = T.fillna(0)
hh = m[m.home]
lr = {"home_W": int((hh.pts==3).sum()),"D": int((hh.pts==1).sum()),"away_W": int((hh.pts==0).sum()),"goals": int(hh.goalsTeam.sum()+hh.goalsOpponent.sum()),
      "home_goals": int(hh.goalsTeam.sum()),"away_goals": int(hh.goalsOpponent.sum()),
      "btts": int(((hh.goalsTeam>0)&(hh.goalsOpponent>0)).sum()),"o25": int(((hh.goalsTeam+hh.goalsOpponent)>2.5).sum()),"cs0": int(((hh.goalsTeam==0)&(hh.goalsOpponent==0)).sum()),
      "max_dates": [str(m.date.min()), str(m.date.max())], "n_matches": int(m.matchId.nunique()), "rows": len(m)}
PSC = ["OFFENSIVE_TOUCHES_AT_PHASE_IN_POSSESSION","DEFENSIVE_TOUCHES_AT_PHASE_OUT_OF_POSSESSION","OFFENSIVE_TOUCHES_AT_PHASE_ATTACKING_TRANSITION","DEFENSIVE_TOUCHES_AT_PHASE_DEFENSIVE_TRANSITION","OFFENSIVE_TOUCHES_AT_PHASE_SET_PIECE","DEFENSIVE_TOUCHES_AT_PHASE_SET_PIECE","OFFENSIVE_TOUCHES_AT_PHASE_SECOND_BALL","DEFENSIVE_TOUCHES_AT_PHASE_SECOND_BALL","OFFENSIVE_TOUCHES","DEFENSIVE_TOUCHES"]
pr = load("squad_match_sums", where={"iterationId": IT}, columns=["matchId","squadId"]+PSC)
ps = phase_shares(pr, by=("squadId",))
ps = ps.reset_index() if "squadId" not in ps.columns else ps
fm = load("match_formations", where={"iterationId": IT}, columns=["matchId","squadId","gameTimeInSec","formation"])
st = fm[fm.gameTimeInSec == 0]
R["L1"] = {"T_cols": ["squadId"]+list(T.columns), "T": T.reset_index().values.tolist(), "league": lr,
           "phase_cols": [c for c in ps.columns if c != "squadId"], "phase": ps[["squadId"]+[c for c in ps.columns if c != "squadId"]].values.tolist(),
           "form": {int(q): v.formation.value_counts().head(3).to_dict() for q, v in st.groupby("squadId")},
           "form_full": {int(q): v.formation.value_counts().to_dict() for q, v in st.groupby("squadId")},
           "form_league": st.formation.value_counts().to_dict(), "n_start_rows": len(st)}
# ---- L2
C = ["BYPASSED_OPPONENTS","BYPASSED_DEFENDERS","SUFFERED_BYPASSED_OPPONENTS","SUFFERED_BYPASSED_DEFENDERS",
"BYPASSED_OPPONENTS_AT_PHASE_IN_POSSESSION","BYPASSED_OPPONENTS_AT_PHASE_ATTACKING_TRANSITION","BYPASSED_OPPONENTS_AT_PHASE_SET_PIECE","BYPASSED_OPPONENTS_AT_PHASE_SECOND_BALL",
"BYPASSED_DEFENDERS_AT_PHASE_ATTACKING_TRANSITION",
"BYPASSED_OPPONENTS_BY_ACTION_LOW_PASS","BYPASSED_OPPONENTS_BY_ACTION_CHIPPED_PASS","BYPASSED_OPPONENTS_BY_ACTION_DIAGONAL_PASS","BYPASSED_OPPONENTS_BY_ACTION_DRIBBLE","BYPASSED_OPPONENTS_BY_ACTION_HIGH_CROSS","BYPASSED_OPPONENTS_BY_ACTION_LOW_CROSS","BYPASSED_OPPONENTS_BY_ACTION_SHORT_AERIAL_PASS","BYPASSED_OPPONENTS_BY_ACTION_HEADER",
"BYPASSED_OPPONENTS_FROM_PITCH_POSITION_FIRST_THIRD","BYPASSED_OPPONENTS_FROM_PITCH_POSITION_MIDDLE_THIRD","BYPASSED_OPPONENTS_FROM_PITCH_POSITION_FINAL_THIRD",
"BYPASSED_OPPONENTS_RECEIVING_BY_ACTION_AVAILABILITY_BTL","BYPASSED_OPPONENTS_RECEIVING_BY_ACTION_AVAILABILITY_FDR","BYPASSED_OPPONENTS_RECEIVING_BY_ACTION_AVAILABILITY_OUT_WIDE","BYPASSED_OPPONENTS_RECEIVING_BY_ACTION_AVAILABILITY_IN_THE_BOX",
"BALL_WIN_NUMBER","BALL_WIN_REMOVED_OPPONENTS","BALL_WIN_REMOVED_OPPONENTS_IN_PITCH_POSITION_FIRST_THIRD","BALL_WIN_REMOVED_OPPONENTS_IN_PITCH_POSITION_MIDDLE_THIRD","BALL_WIN_REMOVED_OPPONENTS_IN_PITCH_POSITION_FINAL_THIRD","BALL_WIN_REMOVED_OPPONENTS_IN_PITCH_POSITION_OPPONENT_BOX","BALL_WIN_REMOVED_OPPONENTS_AT_PHASE_DEFENSIVE_TRANSITION",
"BALL_LOSS_NUMBER","BALL_LOSS_REMOVED_TEAMMATES","CRITICAL_BALL_LOSS_NUMBER","REVERSE_PLAY_NUMBER",
"NUMBER_OF_PRESSES","NUMBER_OF_PRESSES_BUILD_UP","NUMBER_OF_PRESSES_BETWEEN_THE_LINES","NUMBER_OF_PRESSES_COUNTER_PRESS",
"SECOND_BALL_START","SECOND_BALL_WIN","WON_AERIAL_DUELS","LOST_AERIAL_DUELS","WON_GROUND_DUELS","LOST_GROUND_DUELS",
"PXT_PASS","PXT_DRIBBLE","PXT_SETPIECE","PACKING_XG","CONCEDED_PACKING_XG","SHOT_XG","CONCEDED_SHOT_XG","SHOT_AT_GOAL_NUMBER",
"SUCCESSFUL_PASSES","UNSUCCESSFUL_PASSES","NUMBER_OF_FOULS","NUMBER_OF_FOULS_WON","YELLOW_CARD","RED_CARD","SECOND_YELLOW_CARD","NUMBER_OF_OFFSIDES","SHOT_ASSISTS","EXPECTED_GOAL_ASSISTS"]
su = load("squad_iteration_sums", where={"iterationId": IT}, columns=["squadId","matches"]+C)
sc = load("squad_iteration_scores", where={"iterationId": IT})
sc = sc.drop(columns=[c for c in ["iterationId","squadName"] if c in sc.columns])
sp = load("set_pieces", where={"iterationId": IT}, columns=["matchId","setPieceId","setPieceSubPhaseIndex","adjSetPieceCategory","attackingSquadId","defendingSquadId","setPieceSubPhase_GOALS","setPieceSubPhase_SHOT_XG","setPieceSubPhase_SHOT_AT_GOAL_NUMBER","setPieceSubPhaseFirstTouchWon","setPieceSubPhaseCornerType"])
sp["cat"] = sp.adjSetPieceCategory.replace({"CORNER_LEFT": "CORNER","CORNER_RIGHT": "CORNER"})
rows = []
for q in sorted(su.squadId.unique()):
    a = sp[sp.attackingSquadId == q]; d = sp[sp.defendingSquadId == q]
    r = [int(q)]
    for x in (a, d):
        for c in ["CORNER","FREE_KICK","THROW_IN"]:
            y = x[x.cat == c]; r += [int(y.setPieceId.nunique()), int(y.setPieceSubPhase_GOALS.sum()), int(y.setPieceSubPhase_SHOT_AT_GOAL_NUMBER.sum()), float(y.setPieceSubPhase_SHOT_XG.sum())]
    fa = a[a.cat.isin(["CORNER","FREE_KICK"]) & a.setPieceSubPhaseFirstTouchWon.notna()].setPieceSubPhaseFirstTouchWon.astype(float).mean()
    fd = d[d.cat.isin(["CORNER","FREE_KICK"]) & d.setPieceSubPhaseFirstTouchWon.notna()].setPieceSubPhaseFirstTouchWon.astype(float).mean()
    r += [float(fa), float(1-fd)]
    rows.append(r)
spc = ["squadId"]+[f"{s_}_{c}_{k_}" for s_ in ("att","def") for c in ("CORNER","FREE_KICK","THROW_IN") for k_ in ("n","g","sh","xg")]+["firstcontact_att","firstcontact_def"]
ct = sp[(sp.cat=="CORNER")&(sp.setPieceSubPhaseIndex==0)].groupby("setPieceSubPhaseCornerType").agg(n=("setPieceId","size"),xg=("setPieceSubPhase_SHOT_XG","sum"),g=("setPieceSubPhase_GOALS","sum")).reset_index().values.tolist()
lg_sp = {c: [int(sp[sp.cat==c].setPieceId.nunique()), int(sp[sp.cat==c].setPieceSubPhase_GOALS.sum()), float(sp[sp.cat==c].setPieceSubPhase_SHOT_XG.sum())] for c in ["CORNER","FREE_KICK","THROW_IN","GOAL_KICK"]}
R["L2"] = {"su_cols": list(su.columns), "su": su.values.tolist(), "sc_cols": list(sc.columns), "sc": sc.values.tolist(), "sp_cols": spc, "sp": rows, "corner_types": ct, "lg_sp": lg_sp,
           "sp_matches": int(sp.matchId.nunique())}
# ---- L6 match list (available only) + full schedule
md = load("match_data", where={"iterationId": IT}, columns=["matchId","date","matchDayIndex","homeSquadId","awaySquadId","homeSquadGoals","awaySquadGoals","matchResult","available","isrHome","isrAway"], names=False)
av = md[md.available == True]
R["L6"] = {"n": len(av), "matches": av.assign(date=av.date.astype(str))[["matchId","date","matchDayIndex","homeSquadId","awaySquadId","homeSquadGoals","awaySquadGoals","matchResult"]].sort_values(["matchDayIndex","matchId"]).values.tolist(),
           "schedule": md.assign(date=md.date.astype(str))[["matchId","date","matchDayIndex","homeSquadId","awaySquadId","available","matchResult","isrHome","isrAway"]].sort_values(["matchDayIndex","matchId"]).values.tolist()}
# ---- L9 shot xG, post-shot xG, goals
K = ["SHOT_XG","POSTSHOT_XG","GOALS","OWNGOALS","SHOT_AT_GOAL_NUMBER","SHOT_AT_GOAL_NUMBER_ON_TARGET","SHOT_AT_GOAL_NUMBER_SUCCESS","CONCEDED_SHOT_XG","CONCEDED_POSTSHOT_XG","CONCEDED_GOALS"]
sd9 = load("squad_data", where={"iterationId": IT, "available": True}, columns=["matchId","squadId","opponentSquadId","goalsTeam","goalsOpponent"])
ms9 = load("squad_match_sums", where={"iterationId": IT}, columns=["matchId","squadId"]+K, names=False)
m9 = sd9.merge(ms9, on=["matchId","squadId"], how="left")
o9 = ms9[["matchId","squadId"]+K].rename(columns={c: "O_"+c for c in K}).rename(columns={"squadId": "opponentSquadId"})
m9 = m9.merge(o9, on=["matchId","opponentSquadId"], how="left")
tot = m9.groupby("squadId").agg(matches=("matchId","nunique"), goalsTeam=("goalsTeam","sum"), goalsOpponent=("goalsOpponent","sum"), **{c: (c,"sum") for c in K}, **{"O_"+c: ("O_"+c,"sum") for c in K}).reset_index()
it9 = load("squad_iteration_sums", where={"iterationId": IT}, columns=["squadId","matches"]+K, names=False).rename(columns={c: "IT_"+c for c in K}).rename(columns={"matches": "IT_matches"})
o = tot.merge(it9, on="squadId", how="left")
R["L9"] = {"iterationId": IT, "cols": list(o.columns), "rows": o.values.tolist(), "missing": int(m9[K].isna().sum().sum()+m9[["O_"+c for c in K]].isna().sum().sum())}
# ---- red cards (dismissals incl. second yellows)
sb = load("match_substitutions", where={"iterationId": IT, "substitutionType": "RED_CARD"}, columns=["matchId","squadId","playerId","playerName","gameTime","gameTimeInSec","substitutionType"])
ev = load("events", where={"iterationId": IT, "actionType": ["RED_CARD","SECOND_YELLOW_CARD"]}, columns=["matchId","squadId","playerId","actionType","gameTime","gameTimeInSec"], names=False)
sb = sb.merge(ev[["matchId","playerId","actionType","gameTime"]].rename(columns={"gameTime": "cardTime"}), on=["matchId","playerId"], how="left")
mc = match_context(sb["matchId"])[["matchId","matchDayIndex"]] if len(sb) else pd.DataFrame(columns=["matchId","matchDayIndex"])
sb = sb.merge(mc, on="matchId", how="left")
R["reds"] = {"cols": ["squadId","matchDayIndex","matchId","playerId","playerName","gameTime","cardTime","actionType"], "rows": sb.sort_values(["squadId","matchDayIndex"])[["squadId","matchDayIndex","matchId","playerId","playerName","gameTime","cardTime","actionType"]].values.tolist(),
             "card_events": len(ev)}
# ---- style of play, squads, crests
sty = load("squad_iteration_style_of_play", where={"iterationId": IT}, columns=["squadId","matches","POSSESSION_AND_CONTROL","HEAVY_METAL","UNDERDOG_PRESSING","DIRECT_AERIAL","SAFETY_FIRST","COUNTER_ATTACKING"], names=False)
R["style"] = sty.values.tolist()
sq = load("squads", where={"iterationId": IT}, columns=["squadId","squadName","squadImageUrl"])
R["squads"] = sq.values.tolist()
R = J(R)
js = json.dumps(R)
x = save_dataframe(pd.DataFrame({"json": [js]}), "cl1_A_team", file_format="csv")
result = {"url": x["download_url"], "bytes": len(js), "L1_rows": lr["rows"], "matches": lr["n_matches"], "sp_matches": R["L2"]["sp_matches"], "L9_missing": R["L9"]["missing"], "reds": len(R["reds"]["rows"]), "card_events": R["reds"]["card_events"]}
