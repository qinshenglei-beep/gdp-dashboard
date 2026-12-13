import json
exec(open('tjt_work/diff_snap.py').read().split('new=json.load')[0])
new=json.load(open('tjt_work/lg_snap_1213.json'))
names={r[0]:r[1] for r in arr('table')}
mc=arr('mcols'); inv=set(arr('inverted'))
old={r[0]:dict(zip(mc,r)) for r in arr('m')}
import copy; nw=copy.deepcopy(old)
for r in new['isu']:
    for c,v in zip(new['isu_cols'][2:],r[2:]):
        if c in mc: nw[int(r[0])][c]=v
def ranks(d,c):
    rev = c not in inv
    s=sorted(d, key=lambda k:d[k][c], reverse=rev)
    return {k:i+1 for i,k in enumerate(s)}
for c in mc[1:]:
    ro=ranks(old,c); rn=ranks(nw,c)
    for k in ro:
        if ro[k]!=rn[k]: print(c,names[k],ro[k],'->',rn[k], round(old[k][c],3),'->',round(nw[k][c],3))
# styles
st=['POSSESSION_AND_CONTROL','HEAVY_METAL','UNDERDOG_PRESSING','DIRECT_AERIAL','SAFETY_FIRST','COUNTER_ATTACKING']
os={r[0]:r for r in arr('style')}; ns={int(r[0]):r for r in new['style']}
for i,s in enumerate(st,1):
    ro={k:j+1 for j,k in enumerate(sorted(os,key=lambda k:-os[k][i]))}; rn={k:j+1 for j,k in enumerate(sorted(ns,key=lambda k:-ns[k][i]))}
    for k in ro:
        if ro[k]!=rn[k]: print('STYLE',s,names[k],ro[k],'->',rn[k],os[k][i],'->',ns[k][i])
