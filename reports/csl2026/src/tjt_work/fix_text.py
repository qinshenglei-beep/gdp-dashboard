import json,sys
lg=json.load(open('tjt_work/lg_fp.json'))['summary_gf_fp_shotgoals_owngoalsCommitted']
TEAMS={"por":(1881,"Shanghai Port","上海海港"),"she":(1890,"Shanghai Shenhua","上海申花"),"gua":(1882,"Beijing Guoan","北京国安"),"sdt":(1884,"Shandong Taishan","山东泰山"),"cdr":(3513,"Chengdu Rongcheng","成都蓉城"),"zhe":(2938,"Zhejiang","浙江队"),"tjt":(1889,"Tianjin Jinmen Tiger","天津津门虎"),"dal":(10047,"Dalian Yingbo","大连英博"),"yun":(10046,"Yunnan Yukun","云南玉昆"),"hen":(1885,"Henan Songshan Longmen","河南队"),"qwc":(6278,"Qingdao West Coast","青岛西海岸"),"qdh":(5056,"Qingdao Hainiu","青岛海牛")}
E={ # (lang, old, new)
"she":[("en","Tianyi Gao: 12 assists; Manafá and Asué: 8 each.","Tianyi Gao: 10 assists; Manafá: 6; Asué: 5."),
       ("en","Asué: 8 goals and 8 assists in 1,224 minutes.","Asué: 8 goals and 5 assists in 1,224 minutes."),
       ("zh","高天意（Tianyi Gao）12 次助攻；马纳法（Manafá）和阿苏埃（Asué）各 8 次。","高天意（Tianyi Gao）10 次助攻；马纳法（Manafá）6 次，阿苏埃（Asué）5 次。"),
       ("zh","阿苏埃 1,224 分钟 8 球 8 助攻。","阿苏埃 1,224 分钟 8 球 5 助攻。")],
"gua":[("en","Serginho 6 goals and 10 assists.","Serginho 6 goals and 8 assists."),
       ("en","7 goals and 4 assists in 1,352 minutes","7 goals and 3 assists in 1,352 minutes"),
       ("zh","6 球 10 助攻。","6 球 8 助攻。"),
       ("zh","1,352 分钟 7 球 4 助攻","1,352 分钟 7 球 3 助攻")],
"sdt":[("en","from 12.6 xG, plus 10 assists","from 12.6 xG, plus 8 assists"),
       ("en","Cryzan: 20 goals from 12.6 xG and 10 assists. Qazaishvili: 12 assists and 10 goals.","Cryzan: 20 goals from 12.6 xG and 8 assists. Qazaishvili: 10 assists and 10 goals."),
       ("zh","12.6 xG，另有 10 次助攻","12.6 xG，另有 8 次助攻"),
       ("zh","12.6 xG 打进 20 球，10 次助攻。","12.6 xG 打进 20 球，8 次助攻。"),
       ("zh","12 次助攻、10 球。","10 次助攻、10 球。")],
"zhe":[("en","\"13 + 17\"","\"13 + 15\""),
       ("en","scored 13 goals and made 17 assists","scored 13 goals and made 15 assists"),
       ("en","Alexandru Mitriță: 13 goals and 17 assists.","Alexandru Mitriță: 13 goals and 15 assists."),
       ("en","Yudong Wang: 9 goals and 8 assists","Yudong Wang: 9 goals and 7 assists"),
       ("en","13 goals and 17 assists; 76 shots","13 goals and 15 assists; 76 shots"),
       ("zh","\"13 + 17\"","\"13 + 15\""),
       ("zh","打进 13 球、送出 17 次助攻","打进 13 球、送出 15 次助攻"),
       ("zh","米特里策：13 球 17 次助攻。","米特里策：13 球 15 次助攻。"),
       ("zh","9 球 8 次助攻。","9 球 7 次助攻。"),
       ("zh","13 球 17 次助攻；射门 76 次","13 球 15 次助攻；射门 76 次")],
"tjt":[("en","\"12 + 9\"","\"12 + 4\""),
       ("en","Alberto Quiles: 12 goals and 9 assists. Xadas: 9 goals and 12 assists;","Alberto Quiles: 12 goals and 4 assists. Xadas: 9 goals and 10 assists;"),
       ("en","Xadas: 9 goals, 12 assists, 179","Xadas: 9 goals, 10 assists, 179"),
       ("en","12 goals, 9 assists, 485 presses","12 goals, 4 assists, 485 presses"),
       ("zh","\"12 + 9\"","\"12 + 4\""),
       ("zh","12 球 9 次助攻。沙达斯（Xadas）：9 球 12 次","12 球 4 次助攻。沙达斯（Xadas）：9 球 10 次"),
       ("zh","沙达斯：9 球 12 次助攻","沙达斯：9 球 10 次助攻"),
       ("zh","12 球 9 次助攻，压迫 485 次","12 球 4 次助攻，压迫 485 次")],
"dal":[("en","Frank Acheampong: 12 goals and 6 assists. Nicolae Stanciu: 10 goals and 7 assists;","Frank Acheampong: 12 goals and 4 assists. Nicolae Stanciu: 10 goals and 5 assists;"),
       ("en","Nicolae Stanciu: 10 goals, 7 assists, 232","Nicolae Stanciu: 10 goals, 5 assists, 232"),
       ("zh","12 球 6 次助攻。","12 球 4 次助攻。"),
       ("zh","10 球 7 次助攻；Cephas","10 球 5 次助攻；Cephas"),
       ("zh","斯坦丘：10 球 7 次助攻","斯坦丘：10 球 5 次助攻")],
"yun":[("en","\"23 + 10\"","\"23 + 9\""),
       ("en","Oscar Taty Maritu: 23 goals and 10 assists. Cléber: 14 goals; Alexandru Ioniță: 14 assists.","Oscar Taty Maritu: 23 goals and 9 assists. Cléber: 14 goals; Alexandru Ioniță: 13 assists."),
       ("en","Alexandru Ioniță: 14 assists and 142","Alexandru Ioniță: 13 assists and 142"),
       ("zh","\"23 + 10\"","\"23 + 9\""),
       ("zh","23 球 10 次助攻。","23 球 9 次助攻。"),
       ("zh","：14 次助攻。\"","：13 次助攻。\""),
       ("zh","Ioniță：14 次助攻，定位球","Ioniță：13 次助攻，定位球")],
"hen":[("en","\"15 + 7\"","\"15 + 5\""),
       ("en","Gustavo: 15 goals and 7 assists. Bruno Nazário: 10 goals and 7 assists.","Gustavo: 15 goals and 5 assists. Bruno Nazário: 10 goals and 6 assists."),
       ("en","from 14.5 xG and 7 assists. Bruno Nazário: 10 goals, 7 assists","from 14.5 xG and 5 assists. Bruno Nazário: 10 goals, 6 assists"),
       ("zh","\"15 + 7\"","\"15 + 5\""),
       ("zh","Gustavo：15 球 7 次助攻。Bruno Nazário：10 球 7 次助攻","Gustavo：15 球 5 次助攻。Bruno Nazário：10 球 6 次助攻"),
       ("zh","（xG 14.5），7 次助攻。Bruno Nazário：10 球 7 次助攻","（xG 14.5），5 次助攻。Bruno Nazário：10 球 6 次助攻")],
"qwc":[("zh","Aziz Yakubu 和 Nélson da Luz：各 7 球 7 次助攻。","Aziz Yakubu：7 球 6 次助攻；Nélson da Luz：7 球 5 次助攻。"),("zh","Aziz Yakubu 和 Nélson da Luz：各 7 球 7 次助攻。","Aziz Yakubu：7 球 6 次助攻；Nélson da Luz：7 球 5 次助攻。"),("en","Aziz Yakubu and Nélson da Luz: 7 goals and 7 assists each.","Aziz Yakubu: 7 goals and 6 assists; Nélson da Luz: 7 goals and 5 assists."),
       ("en","Aziz Yakubu and Nélson da Luz: 7 goals and 7 assists each.","Aziz Yakubu: 7 goals and 6 assists; Nélson da Luz: 7 goals and 5 assists."),
       ("en","Haifeng Ding v Liaoning (61'), Rezende v Beijing (61')","Haifeng Ding v Liaoning (62'), Rezende v Beijing (62')"),
       ("zh","Haifeng Ding（第 61 分钟）、主场对北京国安 Rezende（第 61 分钟）","Haifeng Ding（第 62 分钟）、主场对北京国安 Rezende（第 62 分钟）")],
"qdh":[("en","\"8 + 4\"","\"8 + 3\""),
       ("en","Yaw Yeboah: 8 goals and 4 assists.","Yaw Yeboah: 8 goals and 3 assists."),
       ("en","Yaw Yeboah: 8 goals, 4 assists.","Yaw Yeboah: 8 goals, 3 assists."),
       ("en","Qiao Wang v Dalian (90+1')","Qiao Wang v Dalian (90+2')"),
       ("en","Yangyang Jin v Liaoning (66')","Yangyang Jin v Liaoning (67')"),
       ("zh","\"8 + 4\"","\"8 + 3\""),
       ("zh","Yaw Yeboah：8 球 4 次助攻。Malcom Edjouma：6 球；","Yaw Yeboah：8 球 3 次助攻。Malcom Edjouma：6 球；"),
       ("zh","Yaw Yeboah：8 球 4 次助攻。Malcom Edjouma：6 球 2","Yaw Yeboah：8 球 3 次助攻。Malcom Edjouma：6 球 2"),
       ("zh","Qiao Wang（第 90+1 分钟）","Qiao Wang（第 90+2 分钟）"),
       ("zh","Yangyang Jin（第 66 分钟）","Yangyang Jin（第 67 分钟）")],
}
apply=len(sys.argv)>1
for t,(sq,en,zh) in TEAMS.items():
    gf,fp=lg[str(sq)][0],lg[str(sq)][1]
    for lang in ("en","zh"):
        fn=f'report/{t}/text_{lang}.js'; s=open(fn).read()
        for L,o,n in E.get(t,[]):
            if L!=lang: continue
            c=s.count(o)
            if c<1: print('NOTFOUND',t,lang,o); continue
            s=s.replace(o,n,1)
        if 'labels:' in s: print('labels exists',t,lang)
        else:
            cap = (f'Minutes = full-match equivalents × 90. Assists = final pass to the goalscorer ({fp} of {en}\'s {gf} goals); xA is Impect\'s expected goal-assist KPI.' if lang=='en'
                   else f'出场分钟 = 折合整场数 × 90。助攻 = 进球前最后一传（{zh} {gf} 球中 {fp} 球有助攻）；xA 为 Impect 的预期助攻指标。球员姓名沿用 Impect 数据库写法。')
            s=s.replace('window.T = {','window.T = {\nlabels: {minsCap: '+json.dumps(cap,ensure_ascii=False)+'},',1)
        if apply: open(fn,'w').write(s)
