# RC2
IT=1915
def run(SQ):
    out={}
    pm = load("player_match_sums", where={"iterationId": IT}, columns=["matchId","squadId","playerId","playerName","position","matchShare","GOALS","ASSISTS","SHOT_XG","EXPECTED_GOAL_ASSISTS","NUMBER_OF_PRESSES"])
    pm["grp"]=pm.position.map(lambda p: POSITION_TO_GROUP.get(p,p))
    floor=8
    ent = pm.groupby(["squadId","playerId","grp"]).matchShare.sum().reset_index()
    SC=["IMPECT_SCORE_PACKING","OFFENSIVE_IMPECT_SCORE_PACKING","DEFENSIVE_IMPECT_SCORE_PACKING","PROGRESSION_SCORE_PACKING","RECEIVING_SCORE_PACKING"]
    ps = load("player_iteration_scores", where={"iterationId": IT}, columns=["squadId","playerId","position","matchShare"]+SC)
    pps = load("player_iteration_position_scores", where={"iterationId": IT}, columns=["squadId","playerId","position","matchShare"]+SC)
    ps = ps[~ps.position.isin(["DEFENSE_MIDFIELD","CENTRAL_MIDFIELD","ATTACKING_MIDFIELD","RIGHT_WINGER","LEFT_WINGER"])]
    allsc = pd.concat([ps,pps]).rename(columns={"position":"grp"})
    allsc = allsc.merge(ent.rename(columns={"matchShare":"ms"}), on=["squadId","playerId","grp"], how="left")
    allsc["ms"]=allsc.ms.fillna(allsc.matchShare)
    pool = allsc[allsc.ms>=floor]
    port = pm[pm.squadId==SQ]
    tot = port.groupby(["playerId","playerName"]).agg(ms=("matchShare","sum"),apps=("matchId","nunique"),g=("GOALS","sum"),a=("ASSISTS","sum"),xg=("SHOT_XG","sum"),xa=("EXPECTED_GOAL_ASSISTS","sum")).reset_index()
    lu = load("match_lineups", where={"matchId": list(port.matchId.unique()), "squadId": SQ}, columns=["matchId","playerId","position","positionSide"])
    starts = lu[lu.position.notna()]
    tot = tot.merge(starts.groupby("playerId").matchId.nunique().rename("starts"), on="playerId", how="left").fillna({"starts":0})
    mainpos = port.groupby(["playerId","position"]).matchShare.sum().reset_index().sort_values("matchShare",ascending=False).drop_duplicates("playerId").set_index("playerId").position
    tot["mainpos"]=tot.playerId.map(mainpos); tot["mins"]=(tot.ms*90).round(0)
    tot=tot.sort_values("ms",ascending=False)
    out["players"]=tot[["playerId","playerName","mainpos","mins","apps","starts","g","a","xg","xa"]].head(20).round(2).values.tolist()
    nm=dict(zip(tot.playerId,tot.playerName))
    rows=[]
    pe = allsc[(allsc.squadId==SQ)&(allsc.grp!="GOALKEEPER")].sort_values("ms",ascending=False).drop_duplicates("playerId")
    pe = pe[pe.ms>=6]
    for _,r in pe.iterrows():
        peers = pool[(pool.grp==r.grp)&~((pool.playerId==r.playerId)&(pool.squadId==SQ))]
        rec=[nm.get(r.playerId), r.grp, round(r.ms,1), len(peers)+1]
        for c in SC:
            bt=better_than(peers[c].dropna().values, r[c], inverted=False); v=bt["percentile"]
            rec.append(None if v is None or pd.isna(v) else int(round(v)))
        rows.append(rec)
    out["key"]=rows
    ss = starts.groupby(["playerId","position","positionSide"]).matchId.nunique().reset_index(); ss=ss[ss.matchId>=3]
    ss["n"]=ss.playerId.map(nm)
    out["slots"]=ss[["n","position","positionSide","matchId"]].values.tolist()
    mids=list(port.matchId.unique())
    ev = load("events", where={"matchId": mids}, columns=["squadId","playerId","playerName","phase","startAdjCoordinatesX","startAdjCoordinatesY","pressure","BALL_LOSS_NUMBER","CRITICAL_BALL_LOSS_NUMBER","pressingPlayerId","pressingPlayerName","periodId","actionType","result"])
    ev=ev[ev.periodId<=4]; own=ev[ev.squadId==SQ]
    L=own[own.BALL_LOSS_NUMBER>0].copy(); L["up"]=(L.pressure>=50).astype(int); L["crit"]=(L.CRITICAL_BALL_LOSS_NUMBER>0).astype(int)
    bl=L.groupby(["playerId","playerName"]).agg(tot=("BALL_LOSS_NUMBER","sum"),up=("up","sum"),crit=("crit","sum")).reset_index().sort_values("tot",ascending=False)
    out["losses"]=bl.head(10)[["playerName","tot","up","crit"]].values.tolist()
    out["loss_tot"]=[int(L.BALL_LOSS_NUMBER.sum()), int(L.up.sum()), int(L.crit.sum())]
    C=L[L.crit==1].copy()
    C["third"]=np.where(C.startAdjCoordinatesX<-17.5,0,np.where(C.startAdjCoordinatesX<17.5,1,2)); C["lane"]=np.where(C.startAdjCoordinatesY>11,0,np.where(C.startAdjCoordinatesY<-11,2,1))
    top=list(C.playerId.value_counts().head(5).index)
    pas=own[own.actionType=="PASS"]
    cg=[]
    for p in top:
        d=C[C.playerId==p]; s=pas[pas.playerId==p].result
        cg.append([d.playerName.iloc[0], mainpos.get(p), len(d), round((s=="SUCCESS").sum()/max(1,s.isin(["SUCCESS","FAIL"]).sum()),3), [[int(((d.third==t)&(d.lane==l)).sum()) for l in range(3)] for t in range(3)]])
    out["crit"]=cg
    out["crit_team_grid"]=[[int(((C.third==t)&(C.lane==l)).sum()) for l in range(3)] for t in range(3)]
    out["crit_phase"]=C.phase.value_counts().to_dict()
    opp=ev[ev.squadId!=SQ]; pp_=set(own.playerId.unique())
    forced=opp[opp.pressingPlayerId.isin(pp_)&(opp.BALL_LOSS_NUMBER>0)].groupby("pressingPlayerName").size()
    pp=port.groupby("playerName").agg(pr=("NUMBER_OF_PRESSES","sum"),ms=("matchShare","sum")).reset_index(); pp["p90"]=pp.pr/pp.ms; pp["f"]=pp.playerName.map(forced).fillna(0)
    out["pressers"]=pp.sort_values("pr",ascending=False).head(9)[["playerName","pr","p90","f"]].round(1).values.tolist()
    out["press_tot"]=[int(pp.pr.sum()), int(forced.sum())]
    sp = load("set_pieces", where={"iterationId": IT}); sp["cat"]=sp.adjSetPieceCategory.replace({"CORNER_LEFT":"CORNER","CORNER_RIGHT":"CORNER"})
    def summ(d): return {c:[int(d[d.cat==c].setPieceId.nunique()), int(d[d.cat==c].setPieceSubPhase_GOALS.sum()), int(d[d.cat==c].setPieceSubPhase_SHOT_AT_GOAL_NUMBER.sum()), round(d[d.cat==c].setPieceSubPhase_SHOT_XG.sum(),2)] for c in ["CORNER","FREE_KICK","THROW_IN"]}
    att=sp[sp.attackingSquadId==SQ]; dfd=sp[sp.defendingSquadId==SQ]
    out["sp_att"]=summ(att); out["sp_def"]=summ(dfd)
    def cf(d):
        x=d[d.cat.isin(["CORNER","FREE_KICK"])&d.setPieceSubPhaseFirstTouchWon.notna()]; return x.setPieceSubPhaseFirstTouchWon.astype(float).mean()
    out["fc"]=[round(cf(att),3), round(1-cf(dfd),3)]
    spx=sp[sp.cat.isin(["CORNER","FREE_KICK","THROW_IN"])]
    ax=spx.groupby("attackingSquadId").setPieceSubPhase_SHOT_XG.sum(); dx=spx.groupby("defendingSquadId").setPieceSubPhase_SHOT_XG.sum()
    ag=spx.groupby("attackingSquadId").setPieceSubPhase_GOALS.sum(); dg=spx.groupby("defendingSquadId").setPieceSubPhase_GOALS.sum()
    out["sp_rank"]=[int((ax>ax[SQ]).sum()+1), int((dx<dx[SQ]).sum()+1), round(ax[SQ],2), round(dx[SQ],2), int(ag[SQ]), int(dg[SQ]), int((ag>ag[SQ]).sum()+1), int((dg<dg[SQ]).sum()+1)]
    def ctype(d):
        x=d[(d.cat=="CORNER")&(d.setPieceSubPhaseIndex==0)]
        return x.groupby("setPieceSubPhaseCornerType").agg(n=("setPieceId","size"),xg=("setPieceSubPhase_SHOT_XG","sum")).round(2).sort_values("n",ascending=False).reset_index().values.tolist()
    out["ct_att"]=ctype(att); out["ct_def"]=ctype(dfd)
    tk=att[att.cat.isin(["CORNER","FREE_KICK"])]
    out["takers"]=tk.groupby("setPieceSubPhaseMainEventPlayerName").agg(n=("setPieceSubPhaseId","size"),xg=("setPieceSubPhase_SHOT_XG","sum")).sort_values("n",ascending=False).head(4).round(2).reset_index().values.tolist()
    cw=att[(att.cat=="CORNER")&(att.setPieceSubPhaseFirstTouchWon==True)]
    out["fc_won"]=len(cw)
    out["receivers"]=cw.groupby("setPieceSubPhaseFirstTouchPlayerName").agg(n=("setPieceSubPhaseId","size"),sh=("setPieceSubPhase_SHOT_AT_GOAL_NUMBER","sum"),xg=("setPieceSubPhase_SHOT_XG","sum"),g=("setPieceSubPhase_GOALS","sum")).sort_values("n",ascending=False).head(5).round(2).reset_index().values.tolist()
    evc = load("events", where={"matchId": mids}, columns=["eventId","matchId","eventNumber","gameTime","periodId","squadId","playerId","playerName","actionType","action","result","passReceiverPlayerId"])
    evc=evc[evc.periodId<=4].sort_values(["matchId","eventNumber"])
    cards=evc[evc.actionType.isin(["RED_CARD","SECOND_YELLOW_CARD"])&(evc.squadId==SQ)]
    out["dismissals"]=cards[["matchId","playerName","actionType","gameTime"]].values.tolist()
    epk=load("event_player_kpis", where={"matchId":mids}, columns=["eventId","playerId","ASSISTS"])
    a=epk[epk.ASSISTS.fillna(0)>0].merge(evc[["eventId","matchId","eventNumber","squadId","playerId","actionType","passReceiverPlayerId"]].rename(columns={"playerId":"actor"}),on="eventId")
    a=a[a.squadId==SQ]
    fp={}
    for r in a.itertuples():
        sc=evc[(evc.matchId==r.matchId)&(evc.eventNumber>r.eventNumber)&(evc.actionType=="SHOT")&(evc.result=="SUCCESS")].head(1)
        if len(sc) and r.actor==r.playerId and r.actionType!="SHOT" and r.passReceiverPlayerId==sc.playerId.iloc[0]:
            fp[r.playerId]=fp.get(r.playerId,0)+1
    out["fp_assists"]={nm.get(k,str(k)):v for k,v in fp.items()}
    out["fp_total"]=int(sum(fp.values()))
    gs=evc[(evc.squadId==SQ)&(evc.actionType=="SHOT")&(evc.result=="SUCCESS")]
    out["scorers"]=gs.playerName.value_counts().to_dict()
    out["pens"]=gs[gs.action=="PENALTY_KICK"].playerName.value_counts().to_dict()
    pk=evc[(evc.actionType=="SHOT")&(evc.action=="PENALTY_KICK")]
    out["pk"]=[int(((pk.squadId==SQ)).sum()),int(((pk.squadId==SQ)&(pk.result=="SUCCESS")).sum()),int(((pk.squadId!=SQ)).sum()),int(((pk.squadId!=SQ)&(pk.result=="SUCCESS")).sum())]
    return out
result={str(q):run(q) for q in [15235,1884]}
