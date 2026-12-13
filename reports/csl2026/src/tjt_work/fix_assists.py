import json,re,sys
TEAMS={"por":1881,"she":1890,"gua":1882,"sdt":1884,"cdr":3513,"zhe":2938,"tjt":1889,"dal":10047,"yun":10046,"hen":1885,"qwc":6278,"qdh":5056}
lg=json.load(open('tjt_work/lg_fp.json'))
apply = len(sys.argv)>1 and sys.argv[1]=='apply'
def grab(txt,name):
    i=txt.index(name+': [')+len(name)+2
    depth=0
    for j in range(i,len(txt)):
        if txt[j]=='[':depth+=1
        elif txt[j]==']':
            depth-=1
            if depth==0: return i,j+1
for t,sq in TEAMS.items():
    fn=f'report/{t}/data_players.js'; txt=open(fn).read()
    rows={r[0]:r for r in lg['players'][str(sq)]}
    a,b=grab(txt,'players'); P=json.loads(txt[a:b])
    name2id={}
    ch=[]
    for r in P:
        name2id[r[1]]=r[0]
        lr=rows.get(r[0]); fp=lr[3] if lr else 0; g=lr[4] if lr else 0
        if lr and abs(lr[2]-r[7])>1e-9: print('  !! KPI mismatch',t,r[1],r[7],lr[2])
        if g!=r[6]: print('  !! goals differ',t,r[1],r[6],g)
        if fp!=r[7]: ch.append((r[1],r[7],fp))
        r[7]=fp
    # players in lg with fp but absent from P
    missing=[(x[1],x[3]) for x in lg['players'][str(sq)] if x[3]>0 and x[0] not in name2id.values()]
    ka,kb=grab(txt,'key'); K=json.loads(txt[ka:kb])
    kch=[]
    for k in K:
        pid=name2id[k[0]]; lr=rows.get(pid); fp=lr[3] if lr else 0
        if fp!=k[10]: kch.append((k[0],k[10],fp))
        k[10]=fp
    tot=lg['summary_gf_fp_shotgoals_owngoalsCommitted'][str(sq)]
    print(t,sq,'GF',tot[0],'fp total',tot[1],'| players changed:',ch,'| key changed:',kch,'| missing:',missing)
    if apply:
        newP='['+','.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in P)+']'
        newK='[\n'+',\n'.join(' '+json.dumps(k,ensure_ascii=False,separators=(',',':')) for k in K)+'\n]'
        txt=txt[:ka]+newK+txt[kb:]
        a,b=grab(txt,'players'); txt=txt[:a]+newP+txt[b:]
        txt=txt.replace('// players: id, name, main position, minutes, apps, starts, goals, assists,','// players: id, name, main position, minutes, apps, starts, goals, assists (final pass to scorer),')
        open(fn,'w').write(txt)
