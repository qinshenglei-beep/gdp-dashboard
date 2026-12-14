IT=1915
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
rows=[]
for q in sorted(su.squadId.unique()):
    a=sp[sp.attackingSquadId==q]; d=sp[sp.defendingSquadId==q]
    r=[int(q)]
    for x in (a,d):
        for c in ["CORNER","FREE_KICK","THROW_IN"]:
            y=x[x.cat==c]; r+= [int(y.setPieceId.nunique()), int(y.setPieceSubPhase_GOALS.sum()), int(y.setPieceSubPhase_SHOT_AT_GOAL_NUMBER.sum()), round(float(y.setPieceSubPhase_SHOT_XG.sum()),3)]
    fa=a[a.cat.isin(["CORNER","FREE_KICK"])&a.setPieceSubPhaseFirstTouchWon.notna()].setPieceSubPhaseFirstTouchWon.astype(float).mean()
    fd=d[d.cat.isin(["CORNER","FREE_KICK"])&d.setPieceSubPhaseFirstTouchWon.notna()].setPieceSubPhaseFirstTouchWon.astype(float).mean()
    r+=[round(float(fa),4), round(float(1-fd),4)]
    rows.append(r)
spc=["squadId"]+[f"{s}_{c}_{k}" for s in ("att","def") for c in ("CORNER","FREE_KICK","THROW_IN") for k in ("n","g","sh","xg")]+["firstcontact_att","firstcontact_def"]
ct=sp[(sp.cat=="CORNER")&(sp.setPieceSubPhaseIndex==0)].groupby("setPieceSubPhaseCornerType").agg(n=("setPieceId","size"),xg=("setPieceSubPhase_SHOT_XG","sum"),g=("setPieceSubPhase_GOALS","sum")).round(2).reset_index().values.tolist()
lg_sp={c:[int(sp[sp.cat==c].setPieceId.nunique()), int(sp[sp.cat==c].setPieceSubPhase_GOALS.sum()), round(float(sp[sp.cat==c].setPieceSubPhase_SHOT_XG.sum()),2)] for c in ["CORNER","FREE_KICK","THROW_IN","GOAL_KICK"]}
result={"su_cols":list(su.columns),"su":su.round(4).values.tolist(),"sc_cols":list(sc.columns),"sc":sc.round(4).values.tolist(),"sp_cols":spc,"sp":rows,"corner_types":ct,"lg_sp":lg_sp}