# RC1
IT=1915
def run(SQ):
    out={}
    sd = load("squad_data", where={"iterationId": IT}, columns=["matchId","squadId","opponentSquadId","goalsTeam","goalsOpponent","home","date","matchDayIndex"])
    sums = load("squad_match_sums", where={"iterationId": IT}, columns=["matchId","squadId","SHOT_XG"])
    m = sd.merge(sums,on=["matchId","squadId"]).merge(sums.rename(columns={"squadId":"opponentSquadId","SHOT_XG":"xgA"}),on=["matchId","opponentSquadId"])
    p = m[m.squadId==SQ].sort_values("date")
    out["matches"]=p[["matchId","date","matchDayIndex","home","opponentSquadId","goalsTeam","goalsOpponent","SHOT_XG","xgA"]].assign(date=lambda d:d.date.astype(str)).round(3).values.tolist()
    mids=list(p.matchId)
    fm = load("match_formations", where={"iterationId": IT, "squadId": SQ})
    fm["t"]=fm.gameTime.str.slice(0,5)
    out["formations"]=fm[["matchId","t","formation"]].values.tolist()
    mc = load("match_coaches", where={"matchId": mids, "squadId": SQ}, columns=["matchId","coachId","coachName"]).merge(p[["matchId","date"]],on="matchId")
    out["coaches"]=mc.groupby(["coachId"]).date.agg(["min","max","count"]).astype(str).reset_index().values.tolist()
    Z=["FBR","CB","FBL","DM","WR","WL","CM","AM","IBWR","IBWL","IB"]
    cb=[f"BYPASSED_OPPONENTS_TO_PACKING_ZONE_{z}" for z in Z]; cw=[f"BALL_WIN_REMOVED_OPPONENTS_IN_PACKING_ZONE_{z}" for z in Z]; cl=[f"BALL_LOSS_REMOVED_TEAMMATES_FROM_PACKING_ZONE_{z}" for z in Z]
    s = load("squad_match_sums", where={"matchId": mids}, columns=["matchId","squadId"]+cb+cw+cl)
    own=s[s.squadId==SQ]; opp=s[s.squadId!=SQ]
    out["byp_own"]={z:round(own[c].mean(),2) for z,c in zip(Z,cb)}
    out["byp_opp"]={z:round(opp[c].mean(),2) for z,c in zip(Z,cb)}
    out["win_own"]={z:round(own[c].mean(),2) for z,c in zip(Z,cw)}
    out["loss_own"]={z:round(own[c].mean(),2) for z,c in zip(Z,cl)}
    la = load("squad_iteration_sums", where={"iterationId": IT}, columns=["squadId"]+cb)
    out["byp_rank"]={z:int((la[c]>la.loc[la.squadId==SQ,c].values[0]).sum()+1) for z,c in zip(Z,cb)}
    ev = load("events", where={"matchId": mids}, columns=["matchId","eventNumber","squadId","actionType","phase","startAdjCoordinatesX","startAdjCoordinatesY","endAdjCoordinatesX","endAdjCoordinatesY","BYPASSED_DEFENDERS","SHOT_XG","POSTSHOT_XG","result","periodId","gameTimeInSec","playerName"])
    ev=ev[ev.periodId<=4]
    PC={"IN_POSSESSION":"P","ATTACKING_TRANSITION":"T","SET_PIECE":"S","SECOND_BALL":"B"}
    lb = ev[(ev.BYPASSED_DEFENDERS>=3)&ev.endAdjCoordinatesX.notna()&ev.actionType.isin(["PASS","DRIBBLE","CORNER","FREE_KICK","THROW_IN","GOAL_KICK"])]
    def side(y): return "L" if y>11 else ("R" if y<-11 else "C")
    for own_,key in [(True,"lo"),(False,"lx")]:
        d = lb[(lb.squadId==SQ)==own_]
        out[key]="|".join(f"{int(round(r.startAdjCoordinatesX))},{int(round(r.startAdjCoordinatesY))},{int(round(r.endAdjCoordinatesX))},{int(round(r.endAdjCoordinatesY))},{PC.get(r.phase,'O')}{'d' if r.actionType=='DRIBBLE' else ''}" for r in d.itertuples())
        out[key+"_meta"]=[len(d), d.phase.map(PC).value_counts().to_dict(), d.endAdjCoordinatesY.apply(side).value_counts().to_dict(), d.playerName.value_counts().head(3).to_dict()]
    sh = ev[(ev.actionType=="SHOT")&ev.startAdjCoordinatesX.notna()].copy()
    sh["SHOT_XG"]=sh.SHOT_XG.fillna(0); sh["goal"]=(sh.result=="SUCCESS").astype(int)
    for own_,key in [(True,"so"),(False,"sx")]:
        d=sh[(sh.squadId==SQ)==own_]
        out[key]="|".join(f"{int(round(r.startAdjCoordinatesX))},{int(round(r.startAdjCoordinatesY))},{int(round(r.SHOT_XG*100))},{r.goal}{PC.get(r.phase,'O')}" for r in d.itertuples())
        out[key+"_sum"]=[len(d), round(d.SHOT_XG.sum(),2), round(d.POSTSHOT_XG.fillna(0).sum(),2), int(d.goal.sum())]
        out[key+"_ph"]={PC.get(k,'O'):[int(v.goal.size), round(v.SHOT_XG.sum(),2), int(v.goal.sum())] for k,v in d.groupby("phase")}
    out["shooters"]=sh[sh.squadId==SQ].groupby("playerName").agg(n=("goal","size"),xg=("SHOT_XG","sum"),g=("goal","sum")).sort_values("xg",ascending=False).head(6).round(2).reset_index().values.tolist()
    e2=ev[ev.periodId<=2].sort_values(["matchId","eventNumber"]).copy()
    e2["min"]=np.where(e2.periodId==1, e2.gameTimeInSec/60, 45+(e2.gameTimeInSec-10000)/60)
    g = e2[e2.actionType.isin(["GOAL","OWN_GOAL"])].copy()
    g["forT"]=np.where(g.actionType=="GOAL", g.squadId==SQ, g.squadId!=SQ)
    print("goal check", int(g.forT.sum()), int((~g.forT).sum()), int(p.goalsTeam.sum()), int(p.goalsOpponent.sum()))
    def b(r):
        mm=r["min"]
        if r["periodId"]==1: return 0 if mm<15 else (1 if mm<30 else 2)
        return 3 if mm<60 else (4 if mm<75 else 5)
    g["bin"]=g.apply(b,axis=1)
    out["gb_for"]=[int(((g.bin==i)&g.forT).sum()) for i in range(6)]
    out["gb_against"]=[int(((g.bin==i)&~g.forT).sum()) for i in range(6)]
    res=[]
    for mid,d in e2.groupby("matchId"):
        d=d.copy(); cur=0; sc=[]
        for r in d.itertuples():
            sc.append(cur)
            if r.actionType in ("GOAL","OWN_GOAL"):
                fp=(r.squadId==SQ) if r.actionType=="GOAL" else (r.squadId!=SQ); cur+= 1 if fp else -1
        d["gd"]=sc; d["dt"]=d.groupby("periodId")["min"].diff(-1).abs().fillna(0).clip(upper=3); res.append(d)
    E=pd.concat(res); E["state"]=np.where(E.gd>0,"Leading",np.where(E.gd<0,"Trailing","Level")); tot=E.dt.sum()
    st=[]
    for sname in ["Leading","Level","Trailing"]:
        d=E[E.state==sname]; mins=d.dt.sum()
        xf=d[(d.actionType=="SHOT")&(d.squadId==SQ)].SHOT_XG.sum(); xa=d[(d.actionType=="SHOT")&(d.squadId!=SQ)].SHOT_XG.sum()
        pas=d[d.actionType=="PASS"]
        st.append([sname, round(mins/tot,3), round(xf/mins*90,2), round(xa/mins*90,2), round((pas.squadId==SQ).mean(),3)])
    out["state"]=st
    for h in [1,2]:
        d=E[E.periodId==h]
        out[f"half{h}"]=[round(d[(d.actionType=="SHOT")&(d.squadId==SQ)].SHOT_XG.sum()/len(mids),2), round(d[(d.actionType=="SHOT")&(d.squadId!=SQ)].SHOT_XG.sum()/len(mids),2), int(((g.periodId==h)&g.forT).sum()), int(((g.periodId==h)&~g.forT).sum())]
    sub = load("match_substitutions", where={"matchId": mids, "squadId": SQ})
    on = sub[(sub.substitutionType=="SUB_ON")&(sub.gameTimeInSec<30000)].copy()
    on["min"]=np.where(on.gameTimeInSec<10000,on.gameTimeInSec/60,45+(on.gameTimeInSec-10000)/60)
    out["subs"]=[round(len(on)/len(mids),2), round(on.groupby("matchId")["min"].min().mean(),1), round(on["min"].mean(),1)]
    out["sub_pos"]=on.toPosition.value_counts().head(4).to_dict(); out["sub_players"]=on.playerName.value_counts().head(4).to_dict()
    out["red"]=sub[sub.substitutionType=="RED_CARD"][["matchId","playerName","gameTime"]].values.tolist()
    return out
result={str(q):run(q) for q in [15235,1884]}
