IT=1915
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
res["overall"]=t.head(30)[res["overall_cols"]].round(4).values.tolist()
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
    res[g]=t.head(30 if g!="GK" else 40)[cols].round(4).values.tolist()
result=res