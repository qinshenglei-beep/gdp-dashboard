# TEAM_PULL_L8 : ad-hoc pull for the league report (iteration 1915)
IT = 1915
IDS = [1881,1882,1884,1885,1889,1890,2938,3513,3514,5056,6278,6279,10046,10047,15234,15235]
# --- ISR (men's pool) on the last rating date before the season and the first after the final round
r = load("squad_ratings", where={"squadId": IDS})
r = r[r["ratingPool"] == "men"]
r["d"] = r["ratingDate"].dt.strftime("%Y-%m-%d")
dates = sorted(x for x in r["d"].unique() if "2026-03-01" <= x <= "2026-11-15")
isr = {d: {int(s): float(v) for s, v in r[r["d"] == d][["squadId", "isr"]].values} for d in ["2026-03-03", "2026-11-10"]}
monthly = [d for d in dates if d[8:] in ("01", "15")]
series = {d: {int(s): float(v) for s, v in r[r["d"] == d][["squadId", "isr"]].values} for d in monthly}
# --- per match rows: opponent level, score, shot xG both sides
ol = match_opponent_levels(IT)
sd = load("squad_data", where={"iterationId": IT, "available": True}, columns=["matchId", "squadId", "opponentSquadId", "goalsTeam", "goalsOpponent"])
xs = load("squad_match_sums", where={"iterationId": IT}, columns=["matchId", "squadId", "SHOT_XG"])
m = sd.merge(ol[["matchId", "squadId", "opponentRating", "opponentLevel"]], on=["matchId", "squadId"], how="left")
m = m.merge(xs.rename(columns={"SHOT_XG": "xgT"}), on=["matchId", "squadId"], how="left")
m = m.merge(xs.rename(columns={"squadId": "opponentSquadId", "SHOT_XG": "xgO"}), on=["matchId", "opponentSquadId"], how="left")
assert len(m) == 480 and m["xgT"].notna().all() and m["xgO"].notna().all()
rows = [[int(a.matchId), int(a.squadId), int(a.opponentSquadId), a.opponentLevel, round(float(a.opponentRating), 6) if pd.notna(a.opponentRating) else None,
         int(a.goalsTeam), int(a.goalsOpponent), round(float(a.xgT), 6), round(float(a.xgO), 6)] for a in m.itertuples()]
# --- receiving zones: own (iteration per-match values) and conceded (opponents' values in the squad's matches)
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
result = {"iterationId": IT, "isr_dates": ["2026-03-03", "2026-11-10"], "isr": isr, "isr_series": series,
          "first_match": str(sd.merge(load("match_data", where={"iterationId": IT}, columns=["matchId", "date"]), on="matchId")["date"].min())[:10],
          "match_cols": ["matchId", "squadId", "opponentSquadId", "opponentLevel", "opponentRating", "goalsTeam", "goalsOpponent", "xgT", "xgO"],
          "matches": rows, "recv": recv}