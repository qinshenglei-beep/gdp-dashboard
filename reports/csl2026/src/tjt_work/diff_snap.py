import json,re
txt=open('report/data_team.js').read()
def arr(name):
    i=txt.index(name+': [')+len(name)+2; d=0
    for j in range(i,len(txt)):
        if txt[j]=='[':d+=1
        elif txt[j]==']':
            d-=1
            if d==0: return json.loads(txt[i:j+1])
new=json.load(open('tjt_work/lg_snap_1213.json'))
names={r[0]:r[1] for r in arr('table')}
# table
old={r[0]:r[3:] for r in arr('table')}
for r in new['table']:
    if old[r[1]]!=r[4:]: print('TABLE',r[2],old[r[1]],r[4:])
# totals: id,n,GF,GA,xG,xGA,psxGA,shots
ot={r[0]:r for r in arr('totals')}
for r in new['totals']:
    o=ot[int(r[0])]
    for k,lab in [(2,'GF'),(3,'GA'),(4,'xG'),(5,'xGA'),(6,'psxGA'),(7,'shots')]:
        if abs(o[k]-r[k])>0.006: print('TOT',names[int(r[0])],lab,o[k],'->',r[k])
mc=arr('mcols'); m={r[0]:r for r in arr('m')}
for r in new['isu']:
    sq=int(r[0])
    for c,v in zip(new['isu_cols'][2:],r[2:]):
        if c in mc:
            o=m[sq][mc.index(c)]
            if abs(o-v)>1e-3: print('KPI',names[sq],c,o,'->',v)
mapsc={'PPDA':'PPDA','MEAN_PRESSURE_HEIGHT':'PRESSURE_HEIGHT','RATIO_PASSING_ACCURACY':'PASS_ACC','PXT_POSITIVE':'PXT_POSITIVE','FIELD_TILT':'FIELD_TILT','RATIO_BALL_POSSESSION':'POSSESSION','RATIO_AERIAL_DUELS':'AERIAL_RATIO','RATIO_GROUND_DUELS':'GROUND_RATIO','RATIO_SECOND_BALL_WINS':'SECOND_BALL_RATIO'}
for r in new['isc']:
    sq=int(r[0])
    for c,v in zip(new['isc_cols'][1:],r[1:]):
        o=m[sq][mc.index(mapsc[c])]
        if abs(o-v)>1e-3: print('SCORE',names[sq],c,o,'->',v)
os={r[0]:r for r in arr('style')}
st=['POSS','HEAVY','UNDERDOG','DIRECT','SAFETY','COUNTER']
for r in new['style']:
    sq=int(r[0])
    for i in range(1,7):
        if abs(os[sq][i]-r[i])>1e-3: print('STYLE',names[sq],st[i-1],os[sq][i],'->',r[i])
