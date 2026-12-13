import json
A=json.load(open('cq_1.json')); B=json.load(open('cq_2.json'))
import os; D=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'report', 'cq') + '/'
j=lambda x: json.dumps(x,ensure_ascii=False,separators=(',',':'))
M=[[m[0],m[1],m[2],m[3],m[4],int(m[5]),int(m[6]),m[7],m[8]] for m in A['matches']]
open(D+'team.js','w').write(f'''// Chongqing Tongliang Long (squad 15235), CSL 2026. Overrides the focal-team parts of the league data.
TD.matches = {j(M).replace('True','true').replace('False','false')};
window.CFG = {{
  SQ: 15235,
  splitAt: 15,
  boxes: [[0,15],[15,30]],
  formations: [["5-4-1 (flat)",13,0],["5-2-2-1",12,0],["4-4-2 (flat)",2,0],["5-3-2",1,0],["5-2-1-2",1,0],["4-2-3-1",1,0]],
  xiShape: "5-4-1"
}};
''')
sb=lambda s:s
ph=lambda d:'{'+','.join(f'{k}:{j(d[k])}' for k in ['T','P','B','S'] if k in d)+'}'
zz=lambda d:'{'+','.join(f'{k}:{v}' for k,v in d.items())+'}'
open(D+'data_events.js','w').write(f'''// Impect events, Chongqing Tongliang Long, CSL 2026 (iteration 1915), 30 league matches.
// lb: "sx,sy,ex,ey,phase[d=dribble]"; shots: "x,y,xG*100,goal+phase"
(function(){{
const LO="{A['lo']}";
const LX="{A['lx']}";
const SO="{A['so']}";
const SX="{A['sx']}";
const lb=s=>s.split("|").map(t=>{{const a=t.split(",");return [+a[0],+a[1],+a[2],+a[3],a[4][0],a[4].length>1?1:0];}});
const sh=s=>s.split("|").map(t=>{{const a=t.split(",");const z=a[3];return [+a[0],+a[1],+a[2],+z[0],z[1]];}});
window.EV={{
 lb_own:lb(LO), lb_opp:lb(LX),
 sh_own:sh(SO), sh_opp:sh(SX),
  sh_own_sum:{{shots:{A['so_sum'][0]},xg:{A['so_sum'][1]},psxg:{A['so_sum'][2]},goals:{A['so_sum'][3]}}}, sh_opp_sum:{{shots:{A['sx_sum'][0]},xg:{A['sx_sum'][1]},psxg:{A['sx_sum'][2]},goals:{A['sx_sum'][3]}}},
  sh_own_byphase:{ph(A['so_ph'])},
  sh_opp_byphase:{ph(A['sx_ph'])},
 zones:{{
  byp_own:{zz(A['byp_own'])},
  byp_opp:{zz(A['byp_opp'])},
  win_own:{zz(A['win_own'])},
  loss_own:{zz(A['loss_own'])}
 }}
}};
}})();
''')
fa=B['fp_assists']
gl={p[1]:int(p[6]) for p in B['players']}
pl=[[p[0],p[1],p[2],int(p[3]),p[4],int(p[5]),int(p[6]),fa.get(p[1],0),p[8],p[9]] for p in B['players']]
key=[k+[gl.get(k[0],0),fa.get(k[0],0),0] for k in B['key'][:12]]
xi=[("GK","Haoyang Yao",29,50,91),("RWB","Mingshi Liu",14,89,56),("CB","Lucão",17,71,73),("CB","Michael Ngadeu",23,50,71),("CB","Yingkai Zhang",19,29,73),("LWB","Xiaoqiang He",23,11,56),
("DM","Ibrahim Amadou",14,62,47),("DM","Zhenquan Li",9,38,47),("RW","Alexandru Cîmpanu",12,82,29),("LW","Yuwang Xiang",8,18,29),("ST","Landry Dimata",19,50,13)]
crit=[{'name':c[0],'pos':c[1],'n':c[2],'pc':c[3],'g':c[4]} for c in B['crit']]
st=[[s[0],s[1],s[2],s[3],s[4]] for s in A['state']]
rec=[[r[0],int(r[1]),int(r[2]),r[3],int(r[4])] for r in B['receivers'][:4]]
tk=[B['takers'][0],B['takers'][1]]
out=f'''// Impect player / game-state / set-piece data, Chongqing Tongliang Long, CSL 2026.
window.PD = {{
state: {j(st)},
goals_bins_for: {j(A['gb_for'])},
goals_bins_against: {j(A['gb_against'])},
half1: {j(A['half1'])}, half2: {j(A['half2'])},
subs_per_match: {A['subs'][0]}, first_sub_avg: {A['subs'][1]}, sub_avg: {A['subs'][2]},
players: {j(pl)},
key: [
''' + ',\n'.join(' '+j(k) for k in key) + '''
],
xi: [
''' + ',\n'.join(' {pos:"%s",name:"%s",starts:%d,x:%d,y:%d}'%x for x in xi) + f'''
],
losses: {j([[l[0],int(l[1]),l[2],l[3]] for l in B['losses']])},
loss_tot: {j(B['loss_tot'])},
crit: [
''' + ',\n'.join(' {name:%s,pos:%s,n:%d,pc:%s,g:%s}'%(j(c['name']),j(c['pos']),c['n'],c['pc'],j(c['g'])) for c in crit) + f'''
],
pressers: {j([[p[0],int(p[1]),p[2],int(p[3])] for p in B['pressers']])},
press_tot: {j(B['press_tot'])},
sp_att: {{CORNER:{j(B['sp_att']['CORNER'])},FREE_KICK:{j(B['sp_att']['FREE_KICK'])},THROW_IN:{j(B['sp_att']['THROW_IN'])}}},
sp_def: {{CORNER:{j(B['sp_def']['CORNER'])},FREE_KICK:{j(B['sp_def']['FREE_KICK'])},THROW_IN:{j(B['sp_def']['THROW_IN'])}}},
fc_att: {B['fc'][0]}, fc_def: {B['fc'][1]},
sp_rank: {j(B['sp_rank'])},
ctype_att: {j(B['ct_att'][:6])},
ctype_def: {j(B['ct_def'][:6])},
takers: {j(tk)},
corner_fc_won: {B['fc_won']},
receivers: {j(rec)}
}};
'''
open(D+'data_players.js','w').write(out)
print('done')
