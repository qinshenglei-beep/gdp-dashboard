// Impect player / game-state / set-piece data, Shanghai Port, CSL 2026.
window.PD = {
// game state: state, share of time, xG for /90, xG against /90, share of passes
state: [["Leading",0.272,1.59,1.60,0.513],["Level",0.487,1.05,1.03,0.587],["Trailing",0.240,1.59,0.64,0.664]],
goals_bins_for: [2,7,12,16,6,13],
goals_bins_against: [8,5,2,6,10,6],
// per half: xG for per match-half, xG against per match-half, goals for, goals against
half1: [0.52,0.51,21,15], half2: [0.99,0.73,35,22],
subs_per_match: 5.03, first_sub_avg: 56.8, sub_avg: 71.7,
sub_positions: {"Attacking midfield":25,"Centre-forward":23,"Left-back":23,"Defensive midfield":21,"Centre-back":16},
sub_players: {"Lei Wu":20,"Shenchao Wang":13,"Xinxiang Li":12,"Zhurun Liu":12,"Xin Yue":11},
// players: id, name, main position, minutes, apps, starts, goals, assists (final pass to scorer), xG, xA, shot assists
players: [[16555,"Junling Yan","GOALKEEPER",2700,30,30,0,0,0,0.06,1],[39331,"Mateus Vital","DEFENSE_MIDFIELD",2572,30,29,2,5,3.99,4.42,41],[30068,"Zhen Wei","CENTRAL_DEFENDER",2510,29,29,4,0,2.62,0.78,5],[249837,"Alex Yang","RIGHT_WINGBACK_DEFENDER",2294,29,27,2,3,1.55,6.37,26],[206774,"Umidjan Yusup","CENTRAL_DEFENDER",2115,25,24,0,0,0.3,0.23,2],[57079,"Léo","CENTER_FORWARD",2019,26,24,14,4,10.09,4.04,28],[57815,"Prince Ampem","LEFT_WINGER",1760,24,21,7,5,4.6,5.33,20],[32106,"Shuai Li","LEFT_WINGBACK_DEFENDER",1510,23,16,1,4,1.16,3.48,19],[68881,"Zhurun Liu","ATTACKING_MIDFIELD",1315,26,14,3,3,3.0,2.97,18],[15645,"Óscar Melendo","DEFENSE_MIDFIELD",1233,15,15,1,5,0.42,3.39,19],[179096,"Jean Claude","DEFENSE_MIDFIELD",1153,16,14,2,1,1.23,0.85,5],[249123,"Xinxiang Li","RIGHT_WINGER",1128,26,14,5,2,4.26,1.81,8],[6674,"Tyias Browning","CENTRAL_DEFENDER",1097,16,12,1,0,0.43,0.14,1],[16653,"Lei Wu","RIGHT_WINGER",701,24,4,7,2,6.22,2.01,8],[113873,"Yongtao Lu","DEFENSE_MIDFIELD",698,15,9,0,0,0.54,0.26,4],[30890,"Yuan Zhang","DEFENSE_MIDFIELD",675,14,8,1,0,0.24,1.15,6],[15387,"Xin Yue","LEFT_WINGBACK_DEFENDER",524,17,6,1,1,0.22,1.24,8],[48367,"Zhen'ao Wang","LEFT_WINGBACK_DEFENDER",510,13,5,0,0,0.42,0.8,6],[272624,"Jiwen Kuai","ATTACKING_MIDFIELD",500,11,4,1,2,1.27,1.03,6],[16458,"Linpeng Zhang","CENTRAL_DEFENDER",491,12,4,0,0,0.07,0.07,0],[31599,"Shenchao Wang","CENTRAL_DEFENDER",397,16,3,1,1,0.49,0.14,1],[206785,"Shimeng Bao","LEFT_WINGBACK_DEFENDER",378,8,5,0,0,0.09,0.41,4],[16548,"Huan Fu","DEFENSE_MIDFIELD",354,10,4,0,0,0,0.18,2],[45717,"Gabrielzinho","LEFT_WINGER",345,5,5,1,2,1.41,1.49,8],[50516,"Ruofan Liu","ATTACKING_MIDFIELD",279,11,2,0,1,0.26,0.37,2],[82144,"Matt Orr","CENTER_FORWARD",210,6,2,1,0,0.39,0.33,1],[50309,"Shiyuan Yang","DEFENSE_MIDFIELD",94,4,0,0,0,0,0.03,0]],
// key players: season percentiles ("better than") in the league pool of their main position group (floor 8 full matches)
// name, group code, full-match equivalents, pool size, IMPECT, Offensive, Defensive, Progression, Receiving, goals, assists, below pool floor (1/0)
key: [
 ["Léo","CENTER_FORWARD",21.8,21,70,75,25,80,15,14,4,0],
 ["Prince Ampem","OM",18.5,47,59,59,52,20,48,7,5,0],
 ["Zhurun Liu","OM",10.3,47,41,43,37,22,78,3,3,0],
 ["Xinxiang Li","OM",8.4,47,30,30,57,2,89,5,2,0],
 ["Mateus Vital","CM",27.5,49,75,81,23,96,19,2,5,0],
 ["Óscar Melendo","CM",7.2,50,92,92,43,96,55,1,5,1],
 ["Jean Claude","CM",8.1,49,35,44,52,2,77,2,1,0],
 ["Alex Yang","RIGHT_WINGBACK_DEFENDER",24.6,20,100,89,89,95,84,2,3,0],
 ["Shuai Li","LEFT_WINGBACK_DEFENDER",16.8,18,82,94,35,71,100,1,4,0],
 ["Zhen Wei","CENTRAL_DEFENDER",27.8,52,90,86,73,88,69,4,0,0],
 ["Umidjan Yusup","CENTRAL_DEFENDER",23.5,52,69,33,86,55,35,0,0,0],
 ["Tyias Browning","CENTRAL_DEFENDER",12.2,52,84,43,92,20,88,1,0,0]
],
lead_scorers_xg: [["Léo",54,10.09,14],["Lei Wu",28,6.22,7],["Prince Ampem",37,4.6,7],["Xinxiang Li",32,4.26,5],["Mateus Vital",47,3.99,2],["Zhurun Liu",26,3.0,3],["Zhen Wei",15,2.62,4],["Alex Yang",12,1.55,2]],
// most frequent starting slots (starts)
xi: [
 {pos:"GK",name:"Junling Yan",starts:30,x:50,y:92},
 {pos:"RB",name:"Alex Yang",starts:26,x:86,y:72},
 {pos:"CB",name:"Zhen Wei",starts:29,x:64,y:78},
 {pos:"CB",name:"Umidjan Yusup",starts:24,x:36,y:78},
 {pos:"LB",name:"Shuai Li",starts:16,x:14,y:72},
 {pos:"DM",name:"Mateus Vital",starts:29,x:36,y:56},
 {pos:"DM",name:"Jean Claude",starts:14,x:64,y:56},
 {pos:"RW",name:"Xinxiang Li",starts:14,x:84,y:33},
 {pos:"AM",name:"Óscar Melendo",starts:15,x:50,y:38},
 {pos:"LW",name:"Prince Ampem",starts:21,x:16,y:33},
 {pos:"ST",name:"Léo",starts:24,x:50,y:14}
],
// ball losses: name, total, under pressure (>=50), critical
losses: [["Alex Yang",525,247,20],["Mateus Vital",433,150,33],["Zhen Wei",425,217,26],["Prince Ampem",338,159,16],["Zhurun Liu",274,145,13],["Shuai Li",255,76,10],["Léo",254,122,14],["Umidjan Yusup",248,138,19],["Xinxiang Li",210,137,7],["Junling Yan",198,49,12]],
loss_tot: [4701,2131,258],
// critical-loss grid per player: rows own/middle/final third, cols left/centre/right
crit: [
 {name:"Mateus Vital",pos:"DEFENSE_MIDFIELD",n:33,pc:0.886,g:[[4,2,0],[8,4,3],[7,4,1]]},
 {name:"Zhen Wei",pos:"CENTRAL_DEFENDER",n:26,pc:0.838,g:[[4,3,7],[2,4,5],[0,0,1]]},
 {name:"Alex Yang",pos:"RIGHT_WINGBACK_DEFENDER",n:20,pc:0.72,g:[[0,1,2],[0,1,7],[0,5,4]]},
 {name:"Umidjan Yusup",pos:"CENTRAL_DEFENDER",n:19,pc:0.913,g:[[6,5,1],[4,1,0],[1,1,0]]},
 {name:"Jean Claude",pos:"DEFENSE_MIDFIELD",n:16,pc:0.839,g:[[1,1,2],[5,3,1],[0,2,4]]}
],
crit_team_grid: [[23,27,18],[42,29,30],[30,32,27]],
crit_phase: {"In possession":139,"Attacking transition":64,"Set piece":37,"Second ball":18},
// pressers: name, presses, per 90, opponent ball losses forced
pressers: [["Alex Yang",490,19.2,95],["Zhen Wei",368,13.2,74],["Mateus Vital",355,12.4,64],["Zhurun Liu",274,18.7,49],["Prince Ampem",270,13.8,41],["Léo",261,11.6,30],["Umidjan Yusup",256,10.9,58],["Xinxiang Li",224,17.9,40],["Jean Claude",210,16.4,44]],
press_tot: [4202,719],
// set pieces: set pieces taken, goals, shots, xG
sp_att: {CORNER:[179,6,49,6.06],FREE_KICK:[452,2,36,3.25],THROW_IN:[613,1,14,0.94]},
sp_def: {CORNER:[120,8,53,5.33],FREE_KICK:[412,3,44,4.73],THROW_IN:[632,0,22,2.12]},
fc_att: 0.345, fc_def: 0.52,
// rank xG created, rank xG allowed (low=better), xG created, xG allowed, goals for, goals against, rank goals for, rank goals against
sp_rank: [11,9,10.25,12.17,9,11,13,7],
ctype_att: [["CORNER_NEAR_POST",83,2.87],["CORNER_CENTRAL",33,0.22],["CORNER_FAR_POST",23,1.97],["CORNER_OPEN_PLAY",19,0.49],["CORNER_VARIANT",15,0.36],["CORNER_OTHER",6,0.0]],
ctype_def: [["CORNER_NEAR_POST",44,1.77],["CORNER_FAR_POST",27,1.6],["CORNER_CENTRAL",17,0.3],["CORNER_OPEN_PLAY",12,0.19],["CORNER_VARIANT",11,0.11],["CORNER_OTHER",9,0.86]],
takers: [["Mateus Vital",198,3.72],["Shuai Li",78,2.2]],
corner_fc_won: 44,
receivers: [["Jean Claude",6,5,0.55,2],["Zhurun Liu",5,3,0.24,0],["Tyias Browning",4,1,0.28,1],["Zhen Wei",4,3,1.08,1],["Óscar Melendo",4,2,0.11,0]]
};
