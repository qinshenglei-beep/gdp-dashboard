# CL1_PULL_C (iteration 2452): final-pass assists per player (same code as the CSL lg_fp pull) + every penalty kick (CSL L10 code). No rounding.
IT=2452
mids = list(load("squad_data", where={"iterationId": IT}, columns=["matchId"]).matchId.unique())
evc = load("events", where={"iterationId": IT}, columns=["eventId","matchId","eventNumber","periodId","squadId","playerId","actionType","action","result","passReceiverPlayerId"], names=False)
evc = evc[evc.periodId<=4]
shots = evc[(evc.actionType=="SHOT")&(evc.result=="SUCCESS")][["matchId","eventNumber","playerId","squadId","action"]].rename(columns={"playerId":"shooter","squadId":"shSquad"})
epk = load("event_player_kpis", where={"iterationId": IT}, columns=["eventId","playerId","ASSISTS"], names=False)
a = epk[epk.ASSISTS.fillna(0)>0].merge(evc[["eventId","matchId","eventNumber","squadId","playerId","actionType","passReceiverPlayerId"]].rename(columns={"playerId":"actor"}),on="eventId")
a = a.sort_values("eventNumber"); sh2 = shots.sort_values("eventNumber")
m = pd.merge_asof(a, sh2.rename(columns={"eventNumber":"shotEv"}), left_on="eventNumber", right_on="shotEv", by="matchId", direction="forward", allow_exact_matches=False)
m["fp"] = (m.actor==m.playerId)&(m.actionType!="SHOT")&(m.passReceiverPlayerId==m.shooter)
fp = m[m.fp].groupby(["squadId","playerId"]).size().rename("fp").reset_index()
pm = load("player_match_sums", where={"iterationId": IT}, columns=["squadId","playerId","ASSISTS","GOALS"], names=False)
kp = pm.groupby(["squadId","playerId"])[["ASSISTS","GOALS"]].sum().reset_index()
sc = shots.groupby(["shSquad","shooter"]).size().rename("shotgoals").reset_index().rename(columns={"shSquad":"squadId","shooter":"playerId"})
pk = shots[shots.action=="PENALTY_KICK"].groupby(["shSquad","shooter"]).size().rename("pens").reset_index().rename(columns={"shSquad":"squadId","shooter":"playerId"})
allp = kp.merge(fp,on=["squadId","playerId"],how="outer").merge(sc,on=["squadId","playerId"],how="outer").merge(pk,on=["squadId","playerId"],how="outer").fillna(0)
names = load("players", where={"iterationId": IT}, columns=["playerId","playerName"]).drop_duplicates("playerId")
allp = allp.merge(names,on="playerId",how="left")
allp = allp[(allp.ASSISTS>0)|(allp.fp>0)|(allp.shotgoals>0)|(allp.GOALS>0)]
og = evc[evc.actionType=="OWN_GOAL"].groupby("squadId").size().to_dict()
res = {}
for sq,g in allp.groupby("squadId"):
    res[int(sq)] = [[int(r.playerId), r.playerName, float(r.ASSISTS), int(r.fp), int(r.shotgoals), float(r.GOALS), int(r.pens)] for r in g.sort_values(["fp","shotgoals"],ascending=False).itertuples()]
sd = load("squad_data", where={"iterationId": IT}, columns=["matchId","squadId","goalsTeam"])
gf = sd.groupby("squadId").goalsTeam.sum().to_dict()
summary = {int(k): [int(gf[k]), int(sum(x[3] for x in v)), int(sum(x[4] for x in v)), int(og.get(k,0))] for k,v in res.items()}
print("n matches", len(mids), "events", len(evc))
FPR = {"summary_gf_fp_shotgoals_owngoalsCommitted": summary, "players": res}

ev = load("events", where={"iterationId": IT, "actionType": "SHOT", "action": "PENALTY_KICK"},
          columns=["matchId", "eventId", "periodId", "gameTime", "squadId", "playerId", "result", "SHOT_XG", "POSTSHOT_XG"], names=False)
sd = load("squad_data", where={"iterationId": IT, "available": True}, columns=["matchId", "squadId", "opponentSquadId"])
ev = ev.merge(sd, on=["matchId", "squadId"], how="left").sort_values(["matchId", "eventId"])
print("penalties", len(ev), "results", ev["result"].value_counts().to_dict(), "postshot NaN", int(ev["POSTSHOT_XG"].isna().sum()))
ms = load("squad_match_sums", where={"iterationId": IT}, columns=["squadId", "GOALS_BY_ACTION_PENALTY_KICK", "SHOT_XG_BY_ACTION_PENALTY_KICK", "SHOT_AT_GOAL_NUMBER_BY_ACTION_PENALTY_KICK"], names=False)
agg = ms.groupby("squadId").sum().reset_index()
cols = ["matchId", "eventId", "periodId", "gameTime", "squadId", "opponentSquadId", "playerId", "result", "SHOT_XG", "POSTSHOT_XG"]
def clean(v):
    return None if (isinstance(v, float) and math.isnan(v)) else v
rows = [[clean(v) for v in r] for r in ev[cols].values.tolist()]
PKR = {"iterationId": IT, "cols": cols, "rows": rows, "sums_cols": list(agg.columns), "sums": agg.values.tolist()}

js=json.dumps({"fp": FPR, "pens": PKR}, default=lambda v: v.item() if hasattr(v,"item") else str(v))
x=save_dataframe(pd.DataFrame({"json":[js]}),"cl1_C_fp_pens",file_format="csv")
result={"url":x["download_url"],"bytes":len(js),"pens":len(PKR["rows"])}
