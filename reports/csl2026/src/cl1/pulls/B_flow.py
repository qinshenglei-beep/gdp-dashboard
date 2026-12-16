# CL1_PULL_B (L3 game flow, iteration 2452): same code as the CSL L3 pull, no rounding, exported as JSON
IT=2452
ev=load("events",where={"iterationId":IT,"actionType":["GOAL","OWN_GOAL","SHOT","FINAL_WHISTLE"]},columns=["matchId","eventNumber","squadId","actionType","periodId","gameTimeInSec","SHOT_XG","result"],names=False)
ev=ev[ev.periodId<=2]
sd=load("squad_data",where={"iterationId":IT},columns=["matchId","squadId","opponentSquadId","goalsTeam","goalsOpponent"],names=False)
opp=dict(zip(zip(sd.matchId,sd.squadId),sd.opponentSquadId))
ev["min"]=np.where(ev.periodId==1,ev.gameTimeInSec/60,45+(ev.gameTimeInSec-10000)/60)
G=ev[ev.actionType.isin(["GOAL","OWN_GOAL"])].copy()
G["ben"]=[q if a=="GOAL" else opp[(m,q)] for m,q,a in zip(G.matchId,G.squadId,G.actionType)]
G["con"]=[opp[(m,b)] for m,b in zip(G.matchId,G.ben)]
chk=G.groupby("ben").size(); sdg=sd.groupby("squadId").goalsTeam.sum()
print("goals",len(G),"mismatch",int((chk.reindex(sdg.index).fillna(0)!=sdg).sum()))
def b(p,mm):
    if p==1: return 0 if mm<15 else (1 if mm<30 else 2)
    return 3 if mm<60 else (4 if mm<75 else 5)
G["bin"]=[b(p,mm) for p,mm in zip(G.periodId,G["min"])]
G["stop"]=((G.periodId==1)&(G["min"]>=45))|((G.periodId==2)&(G["min"]>=90))
sq=sorted(sd.squadId.unique())
fw=ev[ev.actionType=="FINAL_WHISTLE"].groupby(["matchId","periodId"])["min"].max()
SH=ev[ev.actionType=="SHOT"].copy(); SH["SHOT_XG"]=SH.SHOT_XG.fillna(0)
first=[]
CB=[]  # rows: q, trail, ptsTrail, lead, ptsLead
ST=[]  # rows: q, state, mins, xgf, xga
for mid,d in sd.groupby("matchId"):
    a,bq=list(d.squadId)
    gm=G[G.matchId==mid].sort_values(["periodId","gameTimeInSec"])
    fin={r.squadId:(r.goalsTeam,r.goalsOpponent) for r in d.itertuples()}
    if len(gm):
        f=gm.iloc[0].ben
        gf,ga=fin[f]; first.append((f, 3 if gf>ga else (1 if gf==ga else 0)))
    for q in (a,bq):
        gd=0;trail=False;lead=False
        for r in gm.itertuples():
            gd=gd+(1 if r.ben==q else -1)
            trail=trail or gd<0; lead=lead or gd>0
        gf,ga=fin[q]; pts=3 if gf>ga else (1 if gf==ga else 0)
        CB.append((q,int(trail),pts if trail else 0,int(lead),pts if lead else 0))
    for p in (1,2):
        end=fw.get((mid,p), 45.0 if p==1 else 90.0)
        start=0.0 if p==1 else 45.0
        gp=G[(G.matchId==mid)&(G.periodId==p)].sort_values("gameTimeInSec")
        g0=G[(G.matchId==mid)&(G.periodId<p)]
        gd0=int((g0.ben==a).sum()-(g0.ben!=a).sum())
        cuts=[start]+list(gp["min"])+[max(end,gp["min"].max() if len(gp) else end)]
        gds=[gd0]
        for r in gp.itertuples(): gds.append(gds[-1]+(1 if r.ben==a else -1))
        sp=SH[(SH.matchId==mid)&(SH.periodId==p)]
        for i in range(len(cuts)-1):
            lo,hi=cuts[i],cuts[i+1]; g_=gds[i]
            ss=sp[(sp["min"]>=lo)&(sp["min"]<hi)] if i<len(cuts)-2 else sp[sp["min"]>=lo]
            for q,sign in ((a,1),(bq,-1)):
                s_="Leading" if g_*sign>0 else ("Trailing" if g_*sign<0 else "Level")
                ST.append((q,s_,hi-lo,float(ss[ss.squadId==q].SHOT_XG.sum()),float(ss[ss.squadId!=q].SHOT_XG.sum())))
fp=pd.DataFrame(first,columns=["q","pts"])
cb=pd.DataFrame(CB,columns=["q","trail","pt","lead","pl"]).groupby("q").sum()
st=pd.DataFrame(ST,columns=["q","s","mins","xgf","xga"]).groupby(["q","s"]).sum()
res={"lg_bins":[int((G.bin==i).sum()) for i in range(6)],"lg_stop":int(G.stop.sum()),"n_goals":len(G),
 "first_goal":{"matches_with_goal":len(fp),"W":int((fp.pts==3).sum()),"D":int((fp.pts==1).sum()),"L":int((fp.pts==0).sum())},"team":{}}
for q in sq:
    res["team"][int(q)]={"for":[int(((G.ben==q)&(G.bin==i)).sum()) for i in range(6)],"against":[int(((G.con==q)&(G.bin==i)).sum()) for i in range(6)],
      "stop_for":int(((G.ben==q)&G.stop).sum()),"stop_against":int(((G.con==q)&G.stop).sum()),
      "first":[int((fp.q==q).sum()), int(fp[fp.q==q].pts.sum())],
      "cb":[int(x) for x in cb.loc[q].values],
      "state":{s:[float(st.loc[(q,s)].mins),float(st.loc[(q,s)].xgf),float(st.loc[(q,s)].xga)] for s in ["Leading","Level","Trailing"] if (q,s) in st.index},
      "shots_chk":float(SH[SH.squadId==q].SHOT_XG.sum())}
js=json.dumps(res)
x=save_dataframe(pd.DataFrame({"json":[js]}),"cl1_B_flow",file_format="csv")
result={"url":x["download_url"],"bytes":len(js),"n_goals":res["n_goals"],"first":res["first_goal"]}