import sys
E={
('cq','en'):[
 ('"0.86 – 1.16"','"0.88 – 1.15"',1),
 ('Shot-based xG was 0.86 per match (16th) and xG against 1.16 (3rd).','Shot-based xG was 0.88 per match (16th) and xG against 1.15 (3rd).',1),
 ('1.03 goals (16th) and 0.86 shot-based xG per match (16th)','1.03 goals (16th) and 0.88 shot-based xG per match (16th)',1),
 ('35 goals conceded (fewest in the league) and 1.16 xG against per match (3rd)','35 goals conceded (fewest in the league) and 1.15 xG against per match (3rd)',1),
 ('16th for goals (1.03), shot-based xG (0.86) and packing xG (0.85) per match. 31 goals from 25.9 xG.','16th for goals (1.03), shot-based xG (0.88) and packing xG (0.85) per match. 31 goals from 26.3 xG.',1),
 ('3rd for xG against (1.16) per match','3rd for xG against (1.15) per match',1),
 ('xG per match 0.86 for, 1.16 against.','xG per match 0.88 for, 1.15 against.',1),
 ('xG per match 0.82 → 0.90; xG against per match 1.09 → 1.22.','xG per match 0.85 → 0.90; xG against per match 1.08 → 1.22.',1),
 ('Trailing (24%): 0.98 and 0.99.','Trailing (24%): 1.04 and 0.97.',1),
 ('10 goals scored from 8.51 xG; 9 conceded from 10.43 xG.','10 goals scored from 8.49 xG; 9 conceded from 10.24 xG.',1),
 ('heavy metal 18 (16th), direct and aerial 14 (16th)','heavy metal 19 (16th), direct and aerial 13 (16th)',None)],
('cq','zh'):[
 ('"0.86 – 1.16"','"0.88 – 1.15"',1),
 ('场均射门 xG 0.86，列联赛第 16；场均被 xG 1.16，列第 3。','场均射门 xG 0.88，列联赛第 16；场均被 xG 1.15，列第 3。',1),
 ('场均射门 xG 0.86（第 16）','场均射门 xG 0.88（第 16）',1),
 ('场均被 xG 1.16（第 3）','场均被 xG 1.15（第 3）',1),
 ('射门 xG（0.86）和 Packing xG（0.85）均列第 16。全季 xG 25.9，进 31 球。','射门 xG（0.88）和 Packing xG（0.85）均列第 16。全季 xG 26.3，进 31 球。',1),
 ('场均被 xG 第 3（1.16）','场均被 xG 第 3（1.15）',1),
 ('场均 xG 0.86，场均被 xG 1.16。','场均 xG 0.88，场均被 xG 1.15。',1),
 ('场均 xG 0.82 → 0.90；场均被 xG 1.09 → 1.22。','场均 xG 0.85 → 0.90；场均被 xG 1.08 → 1.22。',1),
 ('落后时（24%）：0.98 与 0.99。','落后时（24%）：1.04 与 0.97。',1),
 ('进攻转换阶段进 10 球（xG 8.51），对手转换阶段失 9 球（xG 10.43）。','进攻转换阶段进 10 球（xG 8.49），对手转换阶段失 9 球（xG 10.24）。',1),
 ('重金属足球 18（第 16）','重金属足球 19（第 16）',None),('直接与高空球 14（第 16）','直接与高空球 13（第 16）',None)],
('sdt','en'):[
 ('"1.93 – 1.63","2nd for xG, 11th for xG against"','"1.93 – 1.65","2nd for xG, 12th for xG against"',1),
 ('They conceded 49 goals (9th) and 1.63 xG per match (11th).','They conceded 49 goals (9th) and 1.65 xG per match (12th).',1),
 ('"49 goals conceded (9th) and 1.63 xG against per match (11th); 11th for defenders bypassed against','"49 goals conceded (9th) and 1.65 xG against per match (12th); 11th for defenders bypassed against',1),
 ('9th for goals conceded (1.63) and 11th for xG against (1.63) per match.','9th for goals conceded (1.63) and 12th for xG against (1.65) per match.',1),
 ('xG per match 1.89 → 2.02.','xG per match 1.88 → 2.02.',1),
 ('xG against per match: 1.62 in matches 1–20 and 1.66 in m','xG against per match: 1.64 in matches 1–20 and 1.66 in m',1),
 ('xG against: 1.62 and 1.66. 11th for xG against and for defenders bypassed against.','xG against: 1.64 and 1.66. 12th for xG against, 11th for defenders bypassed against.',1),
 ('2.24 xG for and 1.78 xG against per 90','2.23 xG for and 1.81 xG against per 90',1),
 ('Yang Liu: 515 ','Yang Liu: 516 ',2),
 ('Yang Liu (515)','Yang Liu (516)',1),
 ('Zeca: 9 goals from 11.0 xG.','Zeca: 9 goals from 10.9 xG.',1),
 ('3rd for packing xG (1.88)','3rd for packing xG (1.87)',1),
 ('heavy metal 67 (4th)','heavy metal 66 (4th)',None),
 ('safety first 45, both 10th','safety first 44, both 10th',None)],
('sdt','zh'):[
 ('"1.93 – 1.63","xG 第 2，被 xG 第 11"','"1.93 – 1.65","xG 第 2，被 xG 第 12"',1),
 ('失球 49 个（第 9），场均被 xG 1.63（第 11）。','失球 49 个（第 9），场均被 xG 1.65（第 12）。',1),
 ('失球 49 个（第 9），场均被 xG 1.63（第 11）；被越过后卫人数第 11。','失球 49 个（第 9），场均被 xG 1.65（第 12）；被越过后卫人数第 11。',1),
 ('场均失球（1.63）第 9，场均被 xG（1.63）第 11。','场均失球（1.63）第 9，场均被 xG（1.65）第 12。',1),
 ('场均 xG 1.89 → 2.02。','场均 xG 1.88 → 2.02。',1),
 ('场均被 xG：第 1–20 场 1.62，第 21–30 场 1.66。','场均被 xG：第 1–20 场 1.64，第 21–30 场 1.66。',1),
 ('场均被 xG：1.62 和 1.66。被 xG 与被越过后卫人数均排第 11。','场均被 xG：1.64 和 1.66。被 xG 排第 12，被越过后卫人数排第 11。',1),
 ('每 90 分钟 xG 2.24、被 xG 1.78。','每 90 分钟 xG 2.23、被 xG 1.81。',1),
 ('丢失球权 515 次','丢失球权 516 次',2),
 ('刘洋（515 次）','刘洋（516 次）',1),
 ('泽卡：11.0 xG 打进 9 球。','泽卡：10.9 xG 打进 9 球。',1),
 ('Packing xG（1.88）','Packing xG（1.87）',1),
 ('重金属足球 67（第 4）','重金属足球 66（第 4）',None),
 ('安全第一 45，均为第 10','安全第一 44，均为第 10',None)],
('zhe','en'):[
 ('"5th for xG, 12th for xG against"','"5th for xG, 11th for xG against"',1),
 ('1.64 xG against per match (12th)','1.64 xG against per match (11th)',1),
 ('12th for goals conceded (1.80) and for xG against (1.64) per match.','12th for goals conceded (1.80) and 11th for xG against (1.64) per match.',1),
 ('Safety first 49 (9th), heavy metal 45 (11th)','Safety first 51 (9th), heavy metal 44 (11th)',None)],
('zhe','zh'):[
 ('"xG 第 5，被 xG 第 12"','"xG 第 5，被 xG 第 11"',1),
 ('场均被 xG 1.64（第 12）','场均被 xG 1.64（第 11）',1),
 ('80）和被 xG（1.64）均列第 12。','80）列第 12，被 xG（1.64）列第 11。',1),
 ('安全第一 49（第 9），重金属足球 45（','安全第一 51（第 9），重金属足球 44（',None)],
('tjt','en'):[('Direct and aerial 43 (11th)','Direct and aerial 44 (11th)',None)],
('tjt','zh'):[('直接与高空球 43（第 11）','直接与高空球 44（第 11）',None)],
('yun','en'):[('direct and aerial 29 (14th)','direct and aerial 30 (14th)',None)],
('yun','zh'):[('直接与高空球 29（第 14）','直接与高空球 30（第 14）',None)],
}
apply=len(sys.argv)>1
for (t,l),L in E.items():
    fn=f'{t}/text_{l}.js'; s=open(fn).read()
    for o,n,c in L:
        k=s.count(o)
        if (c is None and k<1) or (c is not None and k!=c): print('COUNT',t,l,k,'expected',c,'|',o)
        s=s.replace(o,n)
    if apply: open(fn,'w').write(s)
