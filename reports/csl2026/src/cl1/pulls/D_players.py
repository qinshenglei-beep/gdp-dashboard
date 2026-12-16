# CL1_PULL_D (iteration 2452): L4 player lists (portal Analysis floor), L5 player season totals and position shares (all players),
# L7 published profile scores for the L4 list rows, L8 ISR / opponent levels / receiving zones. Same code as the CSL pulls, no rounding.
IT=2452
IDS = sorted(int(x) for x in load("squads", where={"iterationId": IT}, columns=["squadId"]).squadId)
n=int(squad_match_count([IT]).iloc[0])
fl=int(portal_min_games(n, portal="analysis"))
print("n",n,"floor",fl)
K=["GOALS","SHOT_XG","EXPECTED_GOAL_ASSISTS","BYPASSED_OPPONENTS","BYPASSED_DEFENDERS","BYPASSED_DEFENDERS_RECEIVING","BALL_WIN_REMOVED_OPPONENTS","BALL_LOSS_REMOVED_TEAMMATES","NUMBER_OF_PRESSES","WON_AERIAL_DUELS","LOST_AERIAL_DUELS","CONCEDED_GOALS","CONCEDED_POSTSHOT_XG","SHOT_AT_GOAL_NUMBER","PXT_PASS","PXT_DRIBBLE"]
S=["IMPECT_SCORE_PACKING","OFFENSIVE_IMPECT_SCORE_PACKING","DEFENSIVE_IMPECT_SCORE_PACKING","RATIO_PASSING_ACCURACY","RATIO_AERIAL_DUELS","GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG","GK_CAUGHT_AND_PUNCHED_HIGH_BALLS_PERCENT","GK_SUCCESSFUL_LAUNCHES_PERCENT"]
su=load("player_iteration_sums",where={"iterationId":IT},columns=["squadId","playerId","position","matchShare"]+K)
sc=load("player_iteration_scores",where={"iterationId":IT},columns=["squadId","playerId","position","matchShare"]+S)
pp=load("player_iteration_position_scores",where={"iterationId":IT},columns=["squadId","playerId","position","matchShare","IMPECT_SCORE_PACKING","OFFENSIVE_IMPECT_SCORE_PACKING","DEFENSIVE_IMPECT_SCORE_PACKING","RATIO_PASSING_ACCURACY"])
nm=load("players",where={"iterationId":IT},columns=["playerId","playerName","birthdate"]).drop_duplicates("playerId")
x=su.merge(sc.drop(columns=["matchShare"]),on=["squadId","playerId","position"],how="left")
def agg(df):
    df=df.copy(); w=df.matchShare; keys=[df.squadId,df.playerId]
    out=df.groupby(["squadId","playerId"]).matchShare.sum().rename("share").to_frame()
    for c in K+S:
        ok=df[c].notna()
        num=(df[c].where(ok,0)*w).groupby(keys).sum()
        den=(w.where(ok,0)).groupby(keys).sum()
        out[c]=num/den.replace(0,np.nan)
    d2=df.sort_values("matchShare",ascending=False)
    d2["lab"]=d2.position.str.slice(0,4)+":"+d2.matchShare.round(1).astype(str)
    out["pos"]=d2.groupby(["squadId","playerId"]).lab.agg(",".join)
    return out.reset_index()
GR={"CB":["CENTRAL_DEFENDER"],"FB":["RIGHT_WINGBACK_DEFENDER","LEFT_WINGBACK_DEFENDER"],"CM":["DEFENSE_MIDFIELD","CENTRAL_MIDFIELD"],"OM":["ATTACKING_MIDFIELD","RIGHT_WINGER","LEFT_WINGER"],"ST":["CENTER_FORWARD"],"GK":["GOALKEEPER"]}
res={"n":n,"floor":fl}
def fin(t,rc):
    t=t.merge(nm,on="playerId",how="left")
    t["birthdate"]=t.birthdate.astype(str)
    t=t.sort_values(rc,ascending=False)
    t["rank"]=t[rc].rank(ascending=False,method="min").astype(int)
    return t
allf=agg(x[x.position!="GOALKEEPER"])
q=allf[allf.share>=fl]
res["pool_overall"]=len(q)
t=fin(q,"IMPECT_SCORE_PACKING")
res["overall_cols"]=["rank","squadId","playerId","playerName","birthdate","pos","share","IMPECT_SCORE_PACKING","OFFENSIVE_IMPECT_SCORE_PACKING","DEFENSIVE_IMPECT_SCORE_PACKING","GOALS","SHOT_XG","EXPECTED_GOAL_ASSISTS","BYPASSED_OPPONENTS","BALL_WIN_REMOVED_OPPONENTS"]
res["overall"]=t.head(40)[res["overall_cols"]].values.tolist()
for g,P in GR.items():
    a=agg(x[x.position.isin(P)])
    if g in ("CM","OM"):
        o=pp[pp.position==g][["squadId","playerId","matchShare","IMPECT_SCORE_PACKING","OFFENSIVE_IMPECT_SCORE_PACKING","DEFENSIVE_IMPECT_SCORE_PACKING","RATIO_PASSING_ACCURACY"]].rename(columns={"matchShare":"share_ps"})
        a=a.drop(columns=["IMPECT_SCORE_PACKING","OFFENSIVE_IMPECT_SCORE_PACKING","DEFENSIVE_IMPECT_SCORE_PACKING","RATIO_PASSING_ACCURACY"]).merge(o,on=["squadId","playerId"],how="left")
    q=a[a.share>=fl]
    res["pool_"+g]=len(q)
    rc="GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG" if g=="GK" else "IMPECT_SCORE_PACKING"
    t=fin(q,rc)
    if g=="GK":
        cols=["rank","squadId","playerId","playerName","birthdate","pos","share","GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG","CONCEDED_GOALS","CONCEDED_POSTSHOT_XG","GK_CAUGHT_AND_PUNCHED_HIGH_BALLS_PERCENT","GK_SUCCESSFUL_LAUNCHES_PERCENT","RATIO_PASSING_ACCURACY","IMPECT_SCORE_PACKING"]
    else:
        cols=["rank","squadId","playerId","playerName","birthdate","pos","share","IMPECT_SCORE_PACKING","OFFENSIVE_IMPECT_SCORE_PACKING","DEFENSIVE_IMPECT_SCORE_PACKING","RATIO_PASSING_ACCURACY","RATIO_AERIAL_DUELS"]+[c for c in K if c not in ("CONCEDED_GOALS","CONCEDED_POSTSHOT_XG")]
        if g in ("CM","OM"): cols=cols+["share_ps"]
    res[g+"_cols"]=cols
    res[g]=t.head(40)[cols].values.tolist()
L4R=res
M=["GOALS","SHOT_XG","EXPECTED_GOAL_ASSISTS","ASSISTS","SHOT_AT_GOAL_NUMBER","GOALS_BY_ACTION_PENALTY_KICK"]
su=load("player_iteration_sums",where={"iterationId":IT},columns=["squadId","playerId","position","matchShare"]+M,names=False)
for c in M: su[c]=su[c]*su.matchShare
A={"GOALKEEPER":"GK","CENTRAL_DEFENDER":"CB","RIGHT_WINGBACK_DEFENDER":"RB","LEFT_WINGBACK_DEFENDER":"LB","DEFENSE_MIDFIELD":"DM","CENTRAL_MIDFIELD":"CM","ATTACKING_MIDFIELD":"AM","RIGHT_WINGER":"RW","LEFT_WINGER":"LW","CENTER_FORWARD":"ST"}
rows=[]
for (q,p),d in su.groupby(["squadId","playerId"]):
    sh={A[r.position]:float(r.matchShare) for r in d.itertuples()}
    mg=main_position_group(d.set_index("position").matchShare)
    t=d[["matchShare"]+M].sum()
    rows.append([int(q),int(p),float(t.matchShare)]+[float(t[c]) for c in M]+[str(mg),sh])
L5R={"cols":["squadId","playerId","share"]+M+["main_group","shares"],"rows":rows}
LISTS = {g: [[int(r[1]), int(r[2])] for r in L4R[g]] for g in ["CB","FB","CM","OM","ST","GK"]}
GROUP = {"CB": {"CENTRAL_DEFENDER"}, "FB": {"RIGHT_WINGBACK_DEFENDER", "LEFT_WINGBACK_DEFENDER"},
         "CM": {"DEFENSE_MIDFIELD", "CENTRAL_MIDFIELD"}, "OM": {"ATTACKING_MIDFIELD", "RIGHT_WINGER", "LEFT_WINGER"},
         "ST": {"CENTER_FORWARD"}, "GK": {"GOALKEEPER"}}
prof = load("player_profiles")
pset = prof.groupby("profile")["positions"].first().apply(lambda s: set(s)).to_dict()
ps = load("player_iteration_profile_scores", where={"iterationId": IT})
labels = {}
for p in pset:
    lab = {}
    for lg in ["en", "de"]:
        try:
            lab[lg] = metric_label(p, lang=lg)
        except Exception as e:
            lab[lg] = None
    labels[p] = lab
out = {}
for g, prs in LISTS.items():
    rel = sorted(p for p, s in pset.items() if s & GROUP[g])
    rows = []
    for sq, pid in prs:
        sub = ps[(ps["squadId"] == sq) & (ps["playerId"] == pid)]
        sc = {}
        for p in rel:
            v = sub[p].dropna()
            assert len(v) <= 1, (g, sq, pid, p)
            if len(v): sc[p] = float(v.iloc[0])
        ms = {r["positions"]: float(r["matchShare"]) for _, r in sub.iterrows()}
        rows.append({"sq": sq, "id": pid, "scores": sc, "setShare": ms})
    out[g] = {"profiles": rel, "rows": rows}
L7R = {"iterationId": IT, "labels": labels, "positions": {p: sorted(s) for p, s in pset.items()}, "lists": out}
r = load("squad_ratings", where={"squadId": IDS})
r = r[r["ratingPool"] == "men"]
r["d"] = r["ratingDate"].dt.strftime("%Y-%m-%d")
dates = sorted(x for x in r["d"].unique() if "2026-03-01" <= x <= "2026-11-15")
sched = load("match_data", where={"iterationId": IT}, columns=["date"])
first_sched, last_sched = str(sched.date.min())[:10], str(sched.date.max())[:10]
D0 = max(x for x in r["d"].unique() if x < first_sched); D1 = min(x for x in r["d"].unique() if x > last_sched)
isr = {d: {int(s): float(v) for s, v in r[r["d"] == d][["squadId", "isr"]].values} for d in [D0, D1]}
monthly = [d for d in dates if d[8:] in ("01", "15")]
series = {d: {int(s): float(v) for s, v in r[r["d"] == d][["squadId", "isr"]].values} for d in monthly}
ol = match_opponent_levels(IT)
sd = load("squad_data", where={"iterationId": IT, "available": True}, columns=["matchId", "squadId", "opponentSquadId", "goalsTeam", "goalsOpponent"])
xs = load("squad_match_sums", where={"iterationId": IT}, columns=["matchId", "squadId", "SHOT_XG"])
m = sd.merge(ol[["matchId", "squadId", "opponentRating", "opponentLevel"]], on=["matchId", "squadId"], how="left")
m = m.merge(xs.rename(columns={"SHOT_XG": "xgT"}), on=["matchId", "squadId"], how="left")
m = m.merge(xs.rename(columns={"squadId": "opponentSquadId", "SHOT_XG": "xgO"}), on=["matchId", "opponentSquadId"], how="left")
assert len(m) == 2 * m["matchId"].nunique() and m["xgT"].notna().all() and m["xgO"].notna().all()
rows = [[int(a.matchId), int(a.squadId), int(a.opponentSquadId), a.opponentLevel, float(a.opponentRating) if pd.notna(a.opponentRating) else None,
         int(a.goalsTeam), int(a.goalsOpponent), float(a.xgT), float(a.xgO)] for a in m.itertuples()]
RC = ["BYPASSED_OPPONENTS_RECEIVING"] + ["BYPASSED_OPPONENTS_RECEIVING_BY_ACTION_AVAILABILITY_" + z for z in ["BTL", "OUT_WIDE", "FDR", "IN_THE_BOX"]]
RN = ["BYPASSED_OPPONENTS_RECEIVING_NUMBER_BY_ACTION_AVAILABILITY_" + z for z in ["BTL", "OUT_WIDE", "FDR", "IN_THE_BOX"]]
it = load("squad_iteration_sums", where={"iterationId": IT}, columns=["squadId", "matches"] + RC + RN)
ms = load("squad_match_sums", where={"iterationId": IT}, columns=["matchId", "squadId"] + RC + RN)
own_m = ms.groupby("squadId")[RC + RN].mean()
opp = sd[["matchId", "squadId", "opponentSquadId"]].merge(ms.rename(columns={"squadId": "opponentSquadId"}), on=["matchId", "opponentSquadId"])
conc = opp.groupby("squadId")[RC + RN].mean()
recv = {}
for s in IDS:
    row = it[it["squadId"] == s].iloc[0]
    recv[s] = {"matches": int(row["matches"]), "own": {c: float(row[c]) for c in RC + RN},
               "own_matchmean": {c: float(own_m.loc[s, c]) for c in RC + RN}, "conceded": {c: float(conc.loc[s, c]) for c in RC + RN}}
L8R = {"iterationId": IT, "isr_dates": [D0, D1], "sched_dates": [first_sched, last_sched], "isr": isr, "isr_series": series,
          "first_match": str(sd.merge(load("match_data", where={"iterationId": IT}, columns=["matchId", "date"]), on="matchId")["date"].min())[:10],
          "match_cols": ["matchId", "squadId", "opponentSquadId", "opponentLevel", "opponentRating", "goalsTeam", "goalsOpponent", "xgT", "xgO"],
          "matches": rows, "recv": recv}
js=json.dumps({"L4": L4R, "L5": L5R, "L7": L7R, "L8": L8R}, default=lambda v: v.item() if hasattr(v,"item") else str(v))
x=save_dataframe(pd.DataFrame({"json":[js]}),"cl1_D_players",file_format="csv")
result={"url":x["download_url"],"bytes":len(js),"n":L4R["n"],"floor":L4R["floor"],"pools":{k:v for k,v in L4R.items() if k.startswith("pool_")},"L5":len(L5R["rows"]),"isr_dates":L8R["isr_dates"],"sched":L8R["sched_dates"]}
