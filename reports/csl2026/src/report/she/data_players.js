// Impect player / game-state / set-piece data, Shanghai Shenhua, CSL 2026.
window.PD = {
state: [["Leading",0.384,1.94,1.55,0.436],["Level",0.351,1.78,1.44,0.526],["Trailing",0.265,1.81,1.05,0.574]],
goals_bins_for: [9,6,12,13,16,11],
goals_bins_against: [8,6,9,4,8,15],
half1: [0.90,0.77,27,23], half2: [1.17,0.78,40,27],
subs_per_match: 4.1, first_sub_avg: 57.0, sub_avg: 71.9,
// id, name, main position, minutes, apps, starts, goals, assists, xG, xA
players: [[67579,"Qinghao Xue","GOALKEEPER",2700,30,30,0,1,0,0.1],[52875,"Rafael Ratão","CENTER_FORWARD",2488,29,29,20,1,19.23,5.35],[50500,"Chenjie Zhu","CENTRAL_DEFENDER",2488,28,28,4,2,2.06,0.88],[16466,"Xi Wu","CENTRAL_MIDFIELD",2362,29,28,5,4,4.68,3.48],[45592,"Wilson Manafá","RIGHT_WINGBACK_DEFENDER",2263,26,26,0,6,1.03,4.75],[82148,"Shinichi Chan","LEFT_WINGBACK_DEFENDER",2255,27,26,3,2,2.36,4.38],[50509,"Haijian Wang","DEFENSE_MIDFIELD",1992,29,22,1,1,1.16,1.13],[50549,"Tianyi Gao","CENTRAL_MIDFIELD",1945,29,27,2,10,2.14,9.06],[177492,"Shunkai Jin","CENTRAL_DEFENDER",1488,20,18,2,0,1.44,0.15],[5299,"João Carlos Teixeira","ATTACKING_MIDFIELD",1385,20,17,5,6,5.95,5.25],[50559,"Pengfei Xie","LEFT_WINGER",1238,27,12,3,4,2.16,3.45],[187725,"Luis Asué","RIGHT_WINGER",1224,15,15,8,5,5.19,4.66],[50508,"Haoyang Xu","LEFT_WINGER",956,24,7,2,1,2.42,1.94],[177452,"Zexiang Yang","RIGHT_WINGBACK_DEFENDER",953,25,9,1,0,0.82,0.88],[50241,"Shuai Yang","CENTRAL_DEFENDER",606,13,4,1,0,0.63,0.04],[57581,"Songyi Li","CENTRAL_DEFENDER",593,9,6,0,0,0.45,0.09],[45486,"Makhtar Gueye","CENTER_FORWARD",516,7,7,5,2,4.93,1.82],[223120,"Haoyu Yang","CENTRAL_MIDFIELD",515,16,4,1,0,1.31,0.6],[276038,"Qipeng Wu","DEFENSE_MIDFIELD",473,11,4,0,0,0.03,0.04],[223121,"Chengyu Liu","CENTER_FORWARD",452,13,4,1,0,2.14,0.46]],
// name, group code, full-match equivalents, pool, IMPECT, Offensive, Defensive, Progression, Receiving, goals, assists, below floor
key: [
 ["Rafael Ratão","CENTER_FORWARD",22.4,21,45,45,60,45,25,20,1,0],
 ["Luis Asué","OM",7.6,48,98,98,89,64,98,8,5,1],
 ["João Carlos Teixeira","OM",11.7,47,83,78,87,78,67,5,6,0],
 ["Pengfei Xie","OM",11.1,47,63,63,30,54,59,3,4,0],
 ["Tianyi Gao","CM",15.2,49,92,88,54,88,79,2,10,0],
 ["Xi Wu","CM",25.8,49,90,90,46,92,67,5,4,0],
 ["Haijian Wang","CM",21.1,49,48,19,96,15,35,1,1,0],
 ["Wilson Manafá","RIGHT_WINGBACK_DEFENDER",22.2,20,89,95,53,100,68,0,6,0],
 ["Shinichi Chan","LEFT_WINGBACK_DEFENDER",23.5,18,76,82,47,82,47,3,2,0],
 ["Chenjie Zhu","CENTRAL_DEFENDER",27.5,52,67,96,47,63,92,4,2,0],
 ["Shunkai Jin","CENTRAL_DEFENDER",16.4,52,57,73,57,37,82,2,0,0],
 ["Haoyang Xu","OM",9.1,47,22,39,7,33,80,2,1,0]
],
xi: [
 {pos:"GK",name:"Qinghao Xue",starts:30,x:50,y:92},
 {pos:"RB",name:"Wilson Manafá",starts:26,x:86,y:72},
 {pos:"CB",name:"Shunkai Jin",starts:18,x:64,y:78},
 {pos:"CB",name:"Chenjie Zhu",starts:28,x:36,y:78},
 {pos:"LB",name:"Shinichi Chan",starts:26,x:14,y:72},
 {pos:"DM",name:"Haijian Wang",starts:22,x:50,y:61},
 {pos:"CM",name:"Tianyi Gao",starts:27,x:78,y:47},
 {pos:"CM",name:"Xi Wu",starts:28,x:22,y:47},
 {pos:"AM",name:"João Carlos Teixeira",starts:17,x:50,y:34},
 {pos:"ST",name:"Luis Asué",starts:15,x:70,y:13},
 {pos:"ST",name:"Rafael Ratão",starts:29,x:30,y:13}
],
losses: [["Wilson Manafá",495,209,26],["Tianyi Gao",480,182,27],["Shinichi Chan",479,192,16],["Xi Wu",384,182,21],["Rafael Ratão",345,193,13],["Chenjie Zhu",250,156,12],["Haijian Wang",248,152,16],["João Carlos Teixeira",248,124,16],["Qinghao Xue",246,42,11],["Luis Asué",245,158,8]],
loss_tot: [4688,2287,217],
crit: [
 {name:"Tianyi Gao",pos:"CENTRAL_MIDFIELD",n:27,pc:0.788,g:[[2,0,0],[4,4,8],[2,2,5]]},
 {name:"Wilson Manafá",pos:"RIGHT_WINGBACK_DEFENDER",n:26,pc:0.787,g:[[0,2,6],[0,1,6],[1,2,8]]},
 {name:"Xi Wu",pos:"CENTRAL_MIDFIELD",n:21,pc:0.806,g:[[0,5,0],[7,4,0],[1,3,1]]},
 {name:"João Carlos Teixeira",pos:"ATTACKING_MIDFIELD",n:16,pc:0.834,g:[[0,1,0],[3,3,0],[5,2,2]]},
 {name:"Shinichi Chan",pos:"LEFT_WINGBACK_DEFENDER",n:16,pc:0.754,g:[[4,2,1],[5,0,0],[2,2,0]]}
],
pressers: [["Tianyi Gao",475,22.0,81],["Rafael Ratão",426,15.4,56],["Wilson Manafá",362,14.4,73],["Xi Wu",322,12.3,66],["Haijian Wang",320,14.5,60],["Luis Asué",319,23.5,35],["Pengfei Xie",314,22.8,61],["João Carlos Teixeira",277,18.0,47],["Shinichi Chan",274,10.9,57]],
press_tot: [4540,774],
sp_att: {CORNER:[174,10,74,8.13],FREE_KICK:[347,5,33,2.75],THROW_IN:[548,3,20,2.47]},
sp_def: {CORNER:[158,6,58,8.47],FREE_KICK:[402,1,45,3.70],THROW_IN:[548,1,20,0.72]},
fc_att: 0.373, fc_def: 0.599,
sp_rank: [4,11,13.35,12.89,18,8,1,3],
ctype_att: [["CORNER_CENTRAL",49,3.5],["CORNER_NEAR_POST",49,0.36],["CORNER_FAR_POST",48,2.28],["CORNER_OPEN_PLAY",14,0.31],["CORNER_VARIANT",10,0.31],["CORNER_OTHER",4,0.0]],
ctype_def: [["CORNER_NEAR_POST",48,2.5],["CORNER_CENTRAL",42,1.15],["CORNER_FAR_POST",33,1.89],["CORNER_OPEN_PLAY",20,0.99],["CORNER_VARIANT",9,0.24],["CORNER_OTHER",7,0.86]],
takers: [["Tianyi Gao",191,6.74],["Shinichi Chan",39,0.49]],
corner_fc_won: 60,
receivers: [["Chenjie Zhu",14,15,3.18,5],["Rafael Ratão",9,6,0.45,1],["Songyi Li",6,4,0.45,0],["Makhtar Gueye",5,6,0.56,1],["Xi Wu",5,1,0.04,0]]
};
