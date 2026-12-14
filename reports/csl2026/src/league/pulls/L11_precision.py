# PRECISION_PULL_L11 : ad-hoc full-precision re-read (no rounding) of values the report stores rounded (L1 T/phase, L2 su/sc/corner types, styles, L4 lists, L5 shares, FB profile of Xiaoqiang He)
IT=1915
R={}
# ---- L1 team totals and phase shares (same logic as the L1 pull, no rounding)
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
PSC=["OFFENSIVE_TOUCHES_AT_PHASE_IN_POSSESSION","DEFENSIVE_TOUCHES_AT_PHASE_OUT_OF_POSSESSION","OFFENSIVE_TOUCHES_AT_PHASE_ATTACKING_TRANSITION","DEFENSIVE_TOUCHES_AT_PHASE_DEFENSIVE_TRANSITION","OFFENSIVE_TOUCHES_AT_PHASE_SET_PIECE","DEFENSIVE_TOUCHES_AT_PHASE_SET_PIECE","OFFENSIVE_TOUCHES_AT_PHASE_SECOND_BALL","DEFENSIVE_TOUCHES_AT_PHASE_SECOND_BALL","OFFENSIVE_TOUCHES","DEFENSIVE_TOUCHES"]
pr=load("squad_match_sums",where={"iterationId":IT},columns=["matchId","squadId"]+PSC)
ps=phase_shares(pr,by=("squadId",))
R["T_cols"]=["squadId"]+list(T.columns); R["T"]=T.reset_index().values.tolist()
R["phase_cols"]=list(ps.columns); R["phase"]=ps.reset_index().values.tolist() if "squadId" not in ps.columns else ps.values.tolist()
# ---- L2 squad iteration sums / scores, corner types (no rounding)
C=["BYPASSED_OPPONENTS","BYPASSED_DEFENDERS","SUFFERED_BYPASSED_OPPONENTS","SUFFERED_BYPASSED_DEFENDERS",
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
su=load("squad_iteration_sums",where={"iterationId":IT},columns=["squadId","matches"]+C)
sc=load("squad_iteration_scores",where={"iterationId":IT})
sc=sc.drop(columns=[c for c in ["iterationId","squadName"] if c in sc.columns])
sp=load("set_pieces",where={"iterationId":IT},columns=["matchId","setPieceId","setPieceSubPhaseIndex","adjSetPieceCategory","attackingSquadId","defendingSquadId","setPieceSubPhase_GOALS","setPieceSubPhase_SHOT_XG","setPieceSubPhase_SHOT_AT_GOAL_NUMBER","setPieceSubPhaseFirstTouchWon","setPieceSubPhaseCornerType"])
sp["cat"]=sp.adjSetPieceCategory.replace({"CORNER_LEFT":"CORNER","CORNER_RIGHT":"CORNER"})
ct=sp[(sp.cat=="CORNER")&(sp.setPieceSubPhaseIndex==0)].groupby("setPieceSubPhaseCornerType").agg(n=("setPieceId","size"),xg=("setPieceSubPhase_SHOT_XG","sum"),g=("setPieceSubPhase_GOALS","sum")).reset_index().values.tolist()
R["su_cols"]=list(su.columns); R["su"]=su.values.tolist(); R["sc_cols"]=list(sc.columns); R["sc"]=sc.values.tolist(); R["corner_types"]=ct
sty = load("squad_iteration_style_of_play", where={"iterationId": IT}, columns=["squadId","POSSESSION_AND_CONTROL","HEAVY_METAL","UNDERDOG_PRESSING","DIRECT_AERIAL","SAFETY_FIRST","COUNTER_ATTACKING"], names=False)
R["style"]=sty.values.tolist()
# ---- L4 position lists (same logic as the L4 pull, no rounding, 40 rows per list)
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
res=R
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

# ---- L5 player totals and position shares (same logic as the L5 pull, no rounding)
ids=[264,1868,1982,3181,3534,3821,4110,5125,5299,5434,5586,5614,6475,6521,6674,6949,8312,8606,9257,11072,11165,11221,11317,11357,14943,15387,15409,15645,15803,15827,16349,16466,16555,16570,16642,16652,16653,16666,16754,16774,16787,17232,21286,22238,22997,30068,30145,30205,30521,30770,30890,31599,31637,31782,32106,32233,33585,37543,37624,38119,38540,38830,39286,39331,40258,40848,44119,44488,44858,45130,45486,45592,45657,45717,45726,47472,49948,50240,50241,50253,50256,50277,50283,50284,50291,50299,50304,50308,50310,50313,50319,50326,50327,50333,50336,50342,50343,50346,50347,50348,50350,50355,50366,50367,50370,50382,50388,50412,50421,50422,50428,50436,50444,50448,50452,50473,50475,50481,50494,50500,50503,50508,50509,50516,50518,50520,50533,50540,50549,50558,50559,50561,50563,50698,50715,50778,51258,51309,51368,51696,51786,52077,52088,52107,52126,52374,52875,52943,55408,57079,57554,57815,62342,63280,66403,66405,66406,66408,66411,66517,66519,66524,66571,66579,66626,67438,67520,67579,68226,68881,78777,79418,79465,79468,79689,80114,82144,82145,82148,82155,82172,82173,82175,82983,82988,82991,82994,82996,83476,88416,92710,93806,100976,103231,103244,103301,103777,110170,113822,113870,113882,113954,115275,115444,115456,115462,115464,115470,115509,115510,115519,116953,117218,120162,129816,135634,149461,149464,168386,171776,177434,177439,177441,177447,177448,177452,177454,177455,177456,177472,177473,177478,177483,177487,177492,177496,177500,177501,177512,179096,184072,187725,201533,202983,206774,206862,207330,207701,223120,223121,224284,232519,247856,247857,248091,248128,248503,249123,249837,252133,272624,276089,277040,277059,277776,321984,331662,332798,332807,333892,333893,333894,333895,333897,333900,333943,333944,334779,338903,338936,342191,362910]
M=["GOALS","SHOT_XG","EXPECTED_GOAL_ASSISTS","ASSISTS","SHOT_AT_GOAL_NUMBER","GOALS_BY_ACTION_PENALTY_KICK"]
su=load("player_iteration_sums",where={"iterationId":IT,"playerId":ids},columns=["squadId","playerId","position","matchShare"]+M,names=False)
for c in M: su[c]=su[c]*su.matchShare
A={"GOALKEEPER":"GK","CENTRAL_DEFENDER":"CB","RIGHT_WINGBACK_DEFENDER":"RB","LEFT_WINGBACK_DEFENDER":"LB","DEFENSE_MIDFIELD":"DM","CENTRAL_MIDFIELD":"CM","ATTACKING_MIDFIELD":"AM","RIGHT_WINGER":"RW","LEFT_WINGER":"LW","CENTER_FORWARD":"ST"}
rows=[]
for (q,p),d in su.groupby(["squadId","playerId"]):
    sh={A[r.position]:float(r.matchShare) for r in d.itertuples()}
    mg=main_position_group(d.set_index("position").matchShare)
    t=d[["matchShare"]+M].sum()
    rows.append([int(q),int(p),float(t.matchShare)]+[float(t[c]) for c in M]+[str(mg),sh])
R["p5"]={"cols":["squadId","playerId","share"]+M+["main_group","shares"],"rows":rows}
# ---- profile scores of Xiaoqiang He (15235, 82175) in the FB-related profile sets
prof = load("player_profiles")
pset = prof.groupby("profile")["positions"].first().apply(lambda s: set(s)).to_dict()
pps = load("player_iteration_profile_scores", where={"iterationId": IT, "playerId": 82175})
sub = pps[pps["squadId"] == 15235]
rel = sorted(p for p, s in pset.items() if s & {"RIGHT_WINGBACK_DEFENDER", "LEFT_WINGBACK_DEFENDER"})
scx = {}
for p in rel:
    v = sub[p].dropna()
    if len(v): scx[p] = float(v.iloc[0])
R["he_profile"] = {"sq": 15235, "id": 82175, "scores": scx, "setShare": {r["positions"]: float(r["matchShare"]) for _, r in sub.iterrows()}}
result = R
