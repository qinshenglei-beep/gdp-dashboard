IT=1915
sd=load("squad_data",where={"iterationId":IT},columns=["matchId","squadId","opponentSquadId","goalsTeam","goalsOpponent","home","matchDayIndex","date"])
sd["pts"]=np.where(sd.goalsTeam>sd.goalsOpponent,3,np.where(sd.goalsTeam==sd.goalsOpponent,1,0))
sd["W"]=(sd.pts==3).astype(int);sd["D"]=(sd.pts==1).astype(int);sd["L"]=(sd.pts==0).astype(int)
sd["h1"]=sd.matchDayIndex<15
ms=load("squad_match_scores",where={"iterationId":IT},columns=["matchId","squadId","EXPECTED_POINTS_SHOT_XG","WIN_PROBABLITY_SHOT_XG","DRAW_PROBABILITY_SHOT_XG"])
PH=["IN_POSSESSION","ATTACKING_TRANSITION","SET_PIECE","SECOND_BALL"]
cols=["SHOT_XG","PACKING_XG","GOALS","OWNGOALS","SHOT_AT_GOAL_NUMBER"]+[f"SHOT_XG_AT_PHASE_{p}" for p in PH]+[f"GOALS_AT_PHASE_{p}" for p in PH]+[f"SHOT_AT_GOAL_NUMBER_AT_PHASE_{p}" for p in PH]+["SHOT_XG_BY_ACTION_PENALTY_KICK","GOALS_BY_ACTION_PENALTY_KICK","SHOT_XG_BY_ACTION_HEADER","GOALS_BY_ACTION_HEADER","SHOT_XG_BY_ACTION_LONG_RANGE_SHOT","GOALS_BY_ACTION_LONG_RANGE_SHOT"]
s=load("squad_match_sums",where={"iterationId":IT},columns=["matchId","squadId"]+cols)
m=sd.merge(ms,on=["matchId","squadId"]).merge(s,on=["matchId","squadId"])
opp=s.rename(columns={c:"A_"+c for c in cols}).rename(columns={"squadId":"opponentSquadId"})
m=m.merge(opp,on=["matchId","opponentSquadId"])
print("rows",len(m), "matches", m.matchId.nunique())
g=m.groupby("squadId")
T=pd.DataFrame({"P":g.size(),"W":g.W.sum(),"D":g.D.sum(),"L":g.L.sum(),"GF":g.goalsTeam.sum(),"GA":g.goalsOpponent.sum(),"pts_raw":g.pts.sum(),
 "xPts":g.EXPECTED_POINTS_SHOT_XG.sum(),"xW":g.WIN_PROBABLITY_SHOT_XG.sum(),"xD":g.DRAW_PROBABILITY_SHOT_XG.sum()})
for c in cols: T[c]=g[c].sum(); T["A_"+c]=g["A_"+c].sum()
hm=m[m.home].groupby("squadId"); aw=m[~m.home].groupby("squadId")
T["pts_home"]=hm.pts.sum();T["pts_away"]=aw.pts.sum();T["GF_home"]=hm.goalsTeam.sum();T["GA_home"]=hm.goalsOpponent.sum();T["GF_away"]=aw.goalsTeam.sum();T["GA_away"]=aw.goalsOpponent.sum()
T["pts_h1"]=m[m.h1].groupby("squadId").pts.sum();T["pts_h2"]=m[~m.h1].groupby("squadId").pts.sum()
T["n_h1"]=m[m.h1].groupby("squadId").size()
# league result split
hh=m[m.home]
lr={"home_W":int((hh.pts==3).sum()),"D":int((hh.pts==1).sum()),"away_W":int((hh.pts==0).sum()),"goals":int(hh.goalsTeam.sum()+hh.goalsOpponent.sum()),"home_goals":int(hh.goalsTeam.sum()),"away_goals":int(hh.goalsOpponent.sum()),
    "scorelines":hh.assign(sl=hh.goalsTeam.astype(int).astype(str)+"-"+hh.goalsOpponent.astype(int).astype(str)).sl.value_counts().head(8).to_dict(),
    "btts":int(((hh.goalsTeam>0)&(hh.goalsOpponent>0)).sum()),"o25":int(((hh.goalsTeam+hh.goalsOpponent)>2.5).sum()),"cs0":int(((hh.goalsTeam==0)&(hh.goalsOpponent==0)).sum()),
    "max_dates":[str(m.date.min()),str(m.date.max())]}
# phase shares
PSC=["OFFENSIVE_TOUCHES_AT_PHASE_IN_POSSESSION","DEFENSIVE_TOUCHES_AT_PHASE_OUT_OF_POSSESSION","OFFENSIVE_TOUCHES_AT_PHASE_ATTACKING_TRANSITION","DEFENSIVE_TOUCHES_AT_PHASE_DEFENSIVE_TRANSITION","OFFENSIVE_TOUCHES_AT_PHASE_SET_PIECE","DEFENSIVE_TOUCHES_AT_PHASE_SET_PIECE","OFFENSIVE_TOUCHES_AT_PHASE_SECOND_BALL","DEFENSIVE_TOUCHES_AT_PHASE_SECOND_BALL","OFFENSIVE_TOUCHES","DEFENSIVE_TOUCHES"]
pr=load("squad_match_sums",where={"iterationId":IT},columns=["matchId","squadId"]+PSC)
ps=phase_shares(pr,by=("squadId",))
fm=load("match_formations",where={"iterationId":IT},columns=["matchId","squadId","gameTimeInSec","formation"])
st=fm[fm.gameTimeInSec==0]
F={int(k):v.formation.value_counts().head(3).to_dict() for k,v in st.groupby("squadId")}
Fl=st.formation.value_counts().to_dict()
nspell=fm.groupby(["matchId","squadId"]).size()
result={"T_cols":["squadId"]+list(T.columns),"T":T.round(3).reset_index().values.tolist(),"league":lr,"phase_cols":list(ps.columns),"phase":ps.round(4).reset_index().values.tolist() if "squadId" not in ps.columns else ps.round(4).values.tolist(),"form":F,"form_league":Fl,"formation_changes_mean":round(float(nspell.mean()),3),"n_start_rows":len(st)}