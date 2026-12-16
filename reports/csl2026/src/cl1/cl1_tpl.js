// China League One 2026 sample-edition renderer (Chinese and English; language from T.lang), adapted from ../league/league_tpl.js.
// Reads window.LD (data), window.RK (rankings), window.T (text). No numbers are typed here. Team values are per match over each club's sample.
const KOL = false, ZHL = T.lang === "zh";
const U = ZHL ? {
  club: "球队", P: "赛", W: "胜", D: "平", L: "负", GF: "进", GA: "失", GD: "净胜", raw: "场上积分", ded: "扣分", pts: "积分", xg: "场均 xG", xga: "场均被 xG", xpts: "xPts",
  home: "主场", away: "客场", h1: "第 1–15 轮", h2: "第 16–30 轮", player: "球员", pos: "位置", fm: "折合场次", score: "IMPECT", off: "进攻", def: "防守", goals: "进球", ast: "助攻",
  styles: ["控球主导", "重金属足球", "积极逼抢压迫", "直接与高空球", "安全第一", "防守反击"], avg: "联赛平均",
  pos_: {GK: "门将", CB: "中卫", RB: "右后卫", LB: "左后卫", DM: "后腰", CM: "中场", AM: "前腰", RW: "右边锋", LW: "左边锋", ST: "中锋"},
  ph6: ["本队阵地进攻", "本队进攻转换", "对手阵地进攻", "对手进攻转换", "二点球（双方）", "定位球（双方）"],
  ph4: {IN_POSSESSION: "阵地进攻", ATTACKING_TRANSITION: "进攻转换", SECOND_BALL: "二点球", SET_PIECE: "定位球"},
  act: {LOW_PASS: "地面传球", CHIPPED_PASS: "挑传", DIAGONAL_PASS: "斜长传", DRIBBLE: "带球", HIGH_CROSS: "高空传中", LOW_CROSS: "低平传中", SHORT_AERIAL_PASS: "短距离空中传球", HEADER: "头球"},
  thirds: ["本方三区", "中场三区", "进攻三区", "对方禁区", "其余区域"],
  bins: ["1–15", "16–30", "31–45+", "46–60", "61–75", "76–90+"],
  ctype: {CORNER_NEAR_POST: "近门柱", CORNER_CENTRAL: "中路", CORNER_FAR_POST: "远门柱", CORNER_OPEN_PLAY: "短传 / 打成运动战", CORNER_VARIANT: "战术配合", CORNER_OTHER: "其他", CORNER_DIRECT_SHOT: "直接射门"},
} : {
  club: "Club", P: "P", W: "W", D: "D", L: "L", GF: "GF", GA: "GA", GD: "GD", raw: "Pts on pitch", ded: "Deduction", pts: "Pts", xg: "xG / match", xga: "xGA / match", xpts: "xPts",
  home: "Home", away: "Away", h1: "Matchdays 1–15", h2: "Matchdays 16–30", player: "Player", pos: "Positions", fm: "Full matches", score: "IMPECT", off: "Off.", def: "Def.", goals: "Goals", ast: "Assists",
  styles: ["Possession and control", "Heavy metal", "Underdog pressing", "Direct and aerial", "Safety first", "Counter-attacking"], avg: "League average",
  pos_: {GK: "GK", CB: "CB", RB: "RB", LB: "LB", DM: "DM", CM: "CM", AM: "AM", RW: "RW", LW: "LW", ST: "ST"},
  ph6: ["Own settled possession", "Own transition", "Opp. settled possession", "Opp. transition", "Second balls (both)", "Set pieces (both)"],
  ph4: {IN_POSSESSION: "Settled possession", ATTACKING_TRANSITION: "Transition", SECOND_BALL: "Second balls", SET_PIECE: "Set pieces"},
  act: {LOW_PASS: "Low pass", CHIPPED_PASS: "Chipped pass", DIAGONAL_PASS: "Diagonal pass", DRIBBLE: "Dribble", HIGH_CROSS: "High cross", LOW_CROSS: "Low cross", SHORT_AERIAL_PASS: "Short aerial pass", HEADER: "Header"},
  thirds: ["First third", "Middle third", "Final third", "Opponent box", "Remainder"],
  bins: ["1–15", "16–30", "31–45+", "46–60", "61–75", "76–90+"],
  ctype: {CORNER_NEAR_POST: "Near post", CORNER_CENTRAL: "Central", CORNER_FAR_POST: "Far post", CORNER_OPEN_PLAY: "Short / played out", CORNER_VARIANT: "Routine", CORNER_OTHER: "Other", CORNER_DIRECT_SHOT: "Direct shot"},
};
const IDS = LD.ids, TM = LD.teams, LG = LD.league;
const JD = 17818;   // Shanghai Jiading Huilong: 8 sample matches, marked * (footnoted in the page footer)
const tn = id => (ZHL ? LD.zh[id] : LD.name[id]) + (id == JD ? "*" : "");
const ts = id => (ZHL ? LD.zs[id] : LD.en_s[id]) + (id == JD ? "*" : "");
// half-up rounding on the decimal representation (matches build_text.py)
function rnd(x, d) { const s = x < 0 ? -1 : 1; const v = Math.round(Number(Math.abs(x) + "e" + d)); return (s * Number(v + "e-" + d)).toFixed(d); }
const f0 = v => rnd(v, 0), f1 = v => rnd(v, 1), f2 = v => rnd(v, 2), h100 = v => Number((v * 100).toPrecision(12)), pc = v => rnd(h100(v), 0) + "%", p1 = v => rnd(h100(v), 1) + "%";
const sgn = (v, d) => { const s = rnd(Math.abs(v), d), z = Number(s) === 0; return (z ? "" : v > 0 ? "+" : v < 0 ? "−" : "") + s; };   // no sign on a value that rounds to zero
const logo = w => LOGO.replace('width="W"', `width="${w}"`).replace('height="H"', `height="${Math.round(w * 30 / 176)}"`);
function crestUrl(id) { return LD.crest[id]; }
const crest = (id, s) => `<img class="crest" src="${crestUrl(id)}" width="${s}" height="${s}" alt="">`;
const crestSvg = (id, x, y, s) => `<image href="${crestUrl(id)}" x="${x - s / 2}" y="${y - s / 2}" width="${s}" height="${s}" preserveAspectRatio="xMidYMid meet"/>`;
function hex(h) { h = h.replace('#', ''); return [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16)); }
function mix(a, b, t) { const A = hex(a), B = hex(b); return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * t)).join(',')})`; }
function ramp(stops, t) { t = Math.max(0, Math.min(1, t)); const n = stops.length - 1; const i = Math.min(n - 1, Math.floor(t * n)); return mix(stops[i], stops[i + 1], t * n - i); }
const GREEN = ["#f0fdf4", "#bbf7d0", "#4ade80", "#16a34a", "#166534"];
const DIV = ["#b91c1c", "#f87171", "#f4f4f5", "#4ade80", "#15803d"];
const PHC = {IN_POSSESSION: "#dc348e", ATTACKING_TRANSITION: "#f77d28", SECOND_BALL: "#9089f7", SET_PIECE: "#00c0c7"};
document.head.insertAdjacentHTML('beforeend','<style>.pt td{padding:1px 10px!important;line-height:22px!important}.pt th{padding:3px 10px!important}.hm td{padding:1px 2px!important}</style>');
const pages = [];
const P = T.pages;
function page(key, body) { const p = P[key]; pages.push({key, crumb: p.crumb, title: p.title, sub: p.sub, body}); }
function card(x, y, w, h, inner, st = "") { return `<div class="card" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;${st}">${inner}</div>`; }
function insBox(x, y, w, h, it) { return `<div class="ins" style="left:${x}px;top:${y}px;bottom:auto;width:${w}px;height:${h}px"><div class="t">${it[1]}</div><p>${it[2]}</p></div>`; }
const insCol = (items, x = 1210, w = 590) => { const h = Math.floor((804 - 2 * 18) / 3); return items.map((it, i) => insBox(x, i * (h + 18), w, h, it)).join(""); };
const insRow = (items, y, h) => items.map((it, i) => insBox(i * 610, y, i == 2 ? 580 : 590, h, it)).join("");
const h3 = (t, extra = "") => `<div style="padding:22px 28px 0;display:flex;justify-content:space-between;align-items:baseline"><h3>${t}</h3><span class="cap" style="font-size:16px">${extra}</span></div>`;
const legend = arr => `<div style="display:flex;flex-wrap:wrap;gap:8px 22px;font-size:15px;color:#52525b">${arr.map(a => `<span><span style="display:inline-block;width:13px;height:13px;border-radius:3px;background:${a[1]};margin-right:7px;vertical-align:-1px"></span>${a[0]}</span>`).join("")}</div>`;
const sortBy = (fn, desc = true) => IDS.slice().sort((a, b) => desc ? fn(TM[b]) - fn(TM[a]) : fn(TM[a]) - fn(TM[b]));

// ---------- stacked horizontal bars (16 clubs) ----------
function stackBars(order, segs, W, opts = {}) {
  const rowH = opts.rowH || 41, labW = opts.labW || 190, valW = opts.valW || 70, top = opts.top || 6;
  const tot = opts.total ? (id => opts.total(TM[id])) : (id => segs.reduce((s, g) => s + g.f(TM[id]), 0));
  const mx = opts.max || Math.max(...order.map(tot));
  const bw = W - labW - valW - 10;
  let s = `<svg width="${W}" height="${top + order.length * rowH}">`;
  order.forEach((id, i) => {
    const y = top + i * rowH; let x = labW;
    s += crestSvg(id, 18, y + rowH / 2, 26) + `<text x="40" y="${y + rowH / 2 + 6}" font-size="17" fill="#27272a">${ts(id)}</text>`;
    segs.forEach(g => { const v = g.f(TM[id]), w = Math.max(0, v / mx * bw); s += `<rect x="${x}" y="${y + 7}" width="${w}" height="${rowH - 14}" fill="${g.c}"/>`; if (opts.inner && w > 46) s += `<text x="${x + w / 2}" y="${y + rowH / 2 + 5}" text-anchor="middle" font-size="13" fill="${g.tc || '#fff'}" font-weight="600">${opts.inner(v)}</text>`; x += w; });
    s += `<text x="${x + 8}" y="${y + rowH / 2 + 6}" font-size="16" font-weight="600" fill="#18181b">${(opts.fmt || f2)(tot(id))}</text>`;
  });
  return s + `</svg>`;
}
// ---------- ranking columns ----------
// top 3 / bottom 3 of each rank list: [row background, rank colour]
const HL = {top: ["#dcfce7", "#15803d"], bot: ["#fee2e2", "#b91c1c"]};
const rkLeg = () => `<div style="position:absolute;left:26px;bottom:18px;display:flex;gap:22px;font-size:15px;color:#52525b">${[[HL.top, KOL ? "상위 3" : ZHL ? "前 3 名" : "Top 3"], [HL.bot, KOL ? "하위 3" : ZHL ? "后 3 名" : "Bottom 3"]].map(([c, t]) => `<span><span style="display:inline-block;width:14px;height:14px;border-radius:3px;background:${c[0]};border:1px solid ${c[1]};margin-right:7px;vertical-align:-2px"></span>${t}</span>`).join("")}</div>`;
function rankCol(title, fn, desc, fmt, w = 380) {
  const o = sortBy(fn, desc); const vals = o.map(id => fn(TM[id]));
  return `<div style="width:${w}px"><div style="text-align:center;font-weight:600;font-size:17px;color:#18181b;height:46px;line-height:20px">${title}</div>` + o.map((id, i) => {
    const rk = 1 + o.findIndex((_, j) => fmt(vals[j]) === fmt(vals[i]));  // rank on the displayed value (list is sorted)
    const rr = o.length - o.map((_, j) => fmt(vals[j]) === fmt(vals[i])).lastIndexOf(true);  // same rank counted from the bottom
    const hl = rk <= 3 ? HL.top : rr <= 3 ? HL.bot : null;
    return `<div style="display:flex;align-items:center;height:42px;border-top:1px solid #f4f4f5;padding:0 14px${hl ? `;background:${hl[0]}` : ""}"><span style="width:34px;text-align:right;color:${hl ? hl[1] : "#a1a1aa"};font-size:14px${hl ? ";font-weight:700" : ""}">${rk}.</span><span style="width:40px;text-align:center">${crest(id, 24)}</span><span style="flex:1;font-size:17px">${ts(id)}</span><span style="font-size:18px;font-weight:600">${fmt(vals[i])}</span></div>`;
  }).join("") + `</div>`;
}

// ===== cover
// Official China League One logo: none is available from Impect; set CSL_LOGO to the path/URL of a file supplied by the user.
const CSL_LOGO = "";
const C = T.cover;
pages.push({cover: true, html: (n, total) => `<section class="page dark">
<div style="position:absolute;left:80px;top:68px">${logo(258)}</div>
<div style="position:absolute;left:80px;top:180px;font-size:31px;color:#a1a1aa">${C.kicker}</div>
<div style="position:absolute;left:80px;top:250px;width:200px;height:200px;background:#fff;border-radius:6px;display:flex;align-items:center;justify-content:center">${CSL_LOGO ? `<img src="${CSL_LOGO}" style="max-width:176px;max-height:176px" alt="">` : `<div style="text-align:center;color:#065f46;font-weight:700;font-size:${ZHL ? 40 : 30}px;line-height:${ZHL ? 52 : 38}px">${ZHL ? "2026<br>中甲联赛" : "CL1<br>2026"}</div>`}</div>
<div style="position:absolute;left:322px;top:258px;font-size:${ZHL ? 100 : 92}px;font-weight:700;line-height:118px">${C.name}</div>
<div style="position:absolute;left:322px;top:378px;font-size:27px;color:#e4e4e7">${C.sub}</div>
<div style="position:absolute;left:322px;top:432px;display:flex;gap:14px;font-size:21px;font-weight:500">${C.pills.map((p, i) => `<span style="background:${i ? '#3f3f46' : '#065f46'};color:#fff;border-radius:999px;padding:6px 16px">${p}</span>`).join("")}</div>
${C.tiles.map((c, i) => `<div style="position:absolute;left:${80 + i * 430}px;top:560px;width:410px;height:180px;background:#3f3f46;border-radius:10px;padding:30px 26px"><div style="font-size:21px;color:#d4d4d8">${c[0]}</div><div style="font-size:${c[1].length > 9 ? 46 : 54}px;font-weight:700;margin-top:12px;line-height:64px;height:64px;white-space:nowrap">${c[1]}</div><div style="font-size:20px;color:#6ee7b7;margin-top:10px">${c[2]}</div></div>`).join("")}
<div style="position:absolute;left:80px;top:800px;width:1760px;font-size:25px;line-height:48px;color:#e4e4e7">${C.body}</div>
<div style="position:absolute;left:80px;bottom:40px;font-size:17px;color:#a1a1aa">${C.foot}</div></section>`});

// ===== contents
pages.push({crumb: T.contents, title: T.contents, sub: T.contentsSub, body: T.sections.map((s, i) => { const x = (i % 4) * 455, y = Math.floor(i / 4) * 410; return card(x, y, 435, 390, `<div class="colbar" style="background:#10b981"></div><div style="padding:26px 26px 0 30px"><div style="display:flex;align-items:baseline;gap:16px"><span style="color:#047857;font-weight:600;font-size:21px">${s[0]}</span><span style="font-size:${ZHL ? 27 : 25}px;font-weight:600;color:#18181b;line-height:30px">${s[1]}</span></div><div style="margin-top:22px;margin-left:36px">${s[2].map(it => `<div style="display:flex;justify-content:space-between;gap:12px;font-size:${s[2].length > 5 ? 17 : 19}px;border-bottom:1px solid #e4e4e7;padding:${s[2].length > 5 ? 5 : 8}px 0;line-height:24px"><span>${it[0]}</span><span style="color:#52525b">${it[1]}</span></div>`).join("")}</div></div>`); }).join("")});

// ===== sample coverage
(function () {
  const d3 = v => Number(rnd(v, 3));
  const hd = `<tr><th></th><th>${U.club}</th><th style="width:290px">${ZHL ? "样本场次（满额 30）" : "Sample matches (of 30)"}</th><th class="n">${ZHL ? "主场" : "Home"}</th><th class="n">${ZHL ? "客场" : "Away"}</th><th class="n">${ZHL ? "缺失" : "Missing"}</th><th class="n" style="line-height:17px;font-size:14px">${ZHL ? "样本内对手<br>平均 ISR" : "Opp. ISR<br>(sample)"}</th><th class="n" style="line-height:17px;font-size:14px">${ZHL ? "全部赛程对手<br>平均 ISR" : "Opp. ISR<br>(all fixtures)"}</th><th class="n">${ZHL ? "差值" : "Diff."}</th></tr>`;
  const rows = IDS.map(id => { const s = TM[id].sample, dd = Number((d3(s.opp_isr_s) - d3(s.opp_isr_all)).toFixed(3));
    return `<tr style="height:34px"><td style="width:34px;padding:0 6px!important">${crest(id, 22)}</td><td style="white-space:nowrap">${tn(id)}</td><td style="white-space:nowrap"><span style="display:inline-block;width:240px;height:16px;background:#f4f4f5;border-radius:2px;vertical-align:-2px;position:relative"><span style="position:absolute;left:0;top:0;height:16px;width:${s.n / 30 * 240}px;background:${id == JD ? '#f59e0b' : '#10b981'};border-radius:2px"></span></span> <b>${s.n}</b></td><td class="n">${s.nh}</td><td class="n">${s.na}</td><td class="n" style="color:#b91c1c">${s.miss}</td><td class="n">${rnd(s.opp_isr_s, 3)}</td><td class="n" style="color:#52525b">${rnd(s.opp_isr_all, 3)}</td><td class="n" style="font-weight:700;color:${dd > 0 ? '#15803d' : dd < 0 ? '#b91c1c' : '#52525b'}">${sgn(dd, 3)}</td></tr>`; }).join("");
  const mx = Math.max(...LD.md_n);
  const md = `<div style="display:flex;align-items:flex-end;gap:5px;height:92px;margin-top:4px">${LD.md_n.map((v, k) => `<div style="flex:1;text-align:center"><div style="font-size:12px;color:#3f3f46">${v}</div><div style="height:${v / 8 * 56}px;background:#10b981;border-radius:2px 2px 0 0"></div><div style="font-size:11px;color:#71717a">${k + 1}</div></div>`).join("")}</div>`;
  page("sample", card(0, 0, 1190, 804, `<div style="padding:6px 20px 0"><table class="tbl c pt" style="font-size:16.5px">${hd}${rows}</table><div style="margin-top:10px;font-size:16px;font-weight:600">${ZHL ? "每轮样本场次（每轮 8 场，横轴 = 轮次）" : "Sample matches per matchday (8 per matchday; x-axis = matchday)"}</div>${md}<div class="cap" style="margin-top:2px">${ZHL ? "ISR 显示三位小数；差值按显示值计算；正值 = 样本内对手平均较强。广西第 1 轮时尚无 ISR，定南的赛程平均按 29 场计算。" : "ISR to three decimals; differences use the displayed values; positive = sample opponents stronger on average. Guangxi had no ISR on matchday 1, so Dingnan's all-fixture average uses 29 matches."}</div></div>`) + insCol(P.sample.ins));
})();

// ===== xG + xPts
(function () {
  const W = 590, H = 700, pl = 60, pr = 20, pt = 20, pb = 56;
  const xs = IDS.map(id => TM[id].xg / TM[id].P), ys = IDS.map(id => TM[id].xga / TM[id].P);
  const x0 = Math.floor(Math.min(...xs) * 10) / 10 - 0.05, x1 = Math.ceil(Math.max(...xs) * 10) / 10 + 0.05, y0 = Math.floor(Math.min(...ys) * 10) / 10 - 0.05, y1 = Math.ceil(Math.max(...ys) * 10) / 10 + 0.05;
  const sx = v => pl + (v - x0) / (x1 - x0) * (W - pl - pr), sy = v => pt + (v - y0) / (y1 - y0) * (H - pt - pb);
  const mxg = LG.xg / (2 * LD.nm);   // league mean per team-match
  let s = `<svg width="${W}" height="${H}">`;
  for (let v = Math.ceil(x0 * 5) / 5; v <= x1; v += 0.2) s += `<line x1="${sx(v)}" x2="${sx(v)}" y1="${pt}" y2="${H - pb}" stroke="#f4f4f5"/><text x="${sx(v)}" y="${H - pb + 22}" text-anchor="middle" font-size="14" fill="#71717a">${f1(v)}</text>`;
  for (let v = Math.ceil(y0 * 5) / 5; v <= y1; v += 0.2) s += `<line x1="${pl}" x2="${W - pr}" y1="${sy(v)}" y2="${sy(v)}" stroke="#f4f4f5"/><text x="${pl - 10}" y="${sy(v) + 5}" text-anchor="end" font-size="14" fill="#71717a">${f1(v)}</text>`;
  s += `<line x1="${sx(mxg)}" x2="${sx(mxg)}" y1="${pt}" y2="${H - pb}" stroke="#a1a1aa" stroke-dasharray="5 5"/><line x1="${pl}" x2="${W - pr}" y1="${sy(mxg)}" y2="${sy(mxg)}" stroke="#a1a1aa" stroke-dasharray="5 5"/>`;
  IDS.forEach((id, i) => s += crestSvg(id, sx(xs[i]), sy(ys[i]), 34));
  s += `<text x="${(W + pl) / 2}" y="${H - 8}" text-anchor="middle" font-size="15" fill="#52525b">${U.xg} →</text><text transform="translate(16 ${(H - pb) / 2}) rotate(-90)" text-anchor="middle" font-size="15" fill="#52525b">← ${U.xga} (${ZHL ? "越上越少" : "fewer at top"})</text></svg>`;
  const left = card(0, 0, 595, 804, h3(ZHL ? "场均 xG 与被 xG" : "xG for and against per match", ZHL ? "虚线 = 联赛平均" : "dashed = league average") + `<div style="margin:8px 0 0 4px">${s}</div>`);
  const dpm = t => Number(f2(t.raw / t.P)) - Number(f2(t.xpts / t.P));   // difference of the displayed per-match values
  const o = sortBy(dpm); const mx = Math.max(...o.map(id => Math.abs(dpm(TM[id]))));
  const NW = ZHL ? 84 : 110, PW = ZHL ? 56 : 45, XW = ZHL ? 70 : 57;
  const rows = o.map(id => { const t = TM[id], d = dpm(t), w = Math.abs(d) / mx * 80; return `<div style="display:flex;align-items:center;height:41px;border-top:1px solid #f4f4f5;font-size:16.5px"><span style="width:34px;flex:none">${crest(id, 24)}</span><span style="width:${NW}px;flex:none">${ts(id)}</span><span style="width:26px;flex:none;text-align:right;color:#71717a;font-size:14px">${t.P}</span><span style="width:${PW}px;flex:none;text-align:right">${f2(t.raw / t.P)}</span><span style="width:${XW}px;flex:none;text-align:right;color:#52525b">${f2(t.xpts / t.P)}</span><span style="width:255px;flex:none;position:relative;height:24px;margin-left:16px"><span style="position:absolute;left:127px;top:0;bottom:0;border-left:1px solid #d4d4d8"></span><span style="position:absolute;top:3px;height:18px;${d >= 0 ? `left:127px;width:${w}px;background:#22c55e` : `left:${127 - w}px;width:${w}px;background:#ef4444`};border-radius:2px"></span><span style="position:absolute;top:1px;font-size:14px;font-weight:600;width:48px;${d >= 0 ? `left:${131 + w}px` : `left:${123 - w - 48}px;text-align:right`}">${sgn(d, 2)}</span></span></div>`; }).join("");
  const right = card(610, 0, 585, 804, h3(ZHL ? "场均积分与场均 xPts" : "Points and xPts per match") + `<div style="padding:8px 22px 0"><div style="display:flex;font-size:14px;color:#71717a;height:24px"><span style="width:${34 + NW}px"></span><span style="width:26px;text-align:right">n</span><span style="width:${PW}px;text-align:right">${ZHL ? "积分" : "Pts"}</span><span style="width:${XW}px;text-align:right">xPts</span><span style="margin-left:16px;width:255px;text-align:center">${ZHL ? "差值" : "Difference"}</span></div>${rows}</div>`);
  page("xpts", left + right + insCol(P.xpts.ins));
})();

// ===== league in numbers
(function () {
  const n = LG.n, res = [[ZHL ? "主胜" : "Home wins", LG.hw, "#16a34a"], [ZHL ? "平局" : "Draws", LG.dr, "#a1a1aa"], [ZHL ? "客胜" : "Away wins", LG.aw, "#3b82f6"]];
  const bar = `<div style="display:flex;height:64px;border-radius:8px;overflow:hidden;margin:18px 28px 0">${res.map(r => `<div style="width:${r[1] / n * 100}%;background:${r[2]};color:#fff;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:600">${r[0]} ${r[1]} • ${pc(r[1] / n)}</div>`).join("")}</div>`;
  const tiles = [[ZHL ? "进球" : "Goals", LG.goals, `${ZHL ? "场均" : "per match"} ${f2(LG.goals / n)}`], [ZHL ? "主队 / 客队进球" : "Home / away goals", `${LG.hgoals} / ${LG.agoals}`, ZHL ? "主队 / 客队" : "home / away"], [ZHL ? "射门 xG" : "Shot xG", f1(LG.xg), `${ZHL ? "场均" : "per match"} ${f2(LG.xg / n)}`], [ZHL ? "双方均进球" : "Both teams scored", LG.btts, pc(LG.btts / n)], [ZHL ? "3 球及以上" : "3+ goals", LG.o25, pc(LG.o25 / n)], [ZHL ? "点球进球" : "Penalty goals", f0(LG.pens[0]), `${f1(LG.pens[1])} xG`]];
  const tl = tiles.map((t, i) => `<div style="position:absolute;left:${28 + (i % 3) * 380}px;top:${166 + Math.floor(i / 3) * 134}px;width:360px;height:120px;background:#f4f4f5;border-radius:10px;padding:18px 22px"><div style="font-size:17px;color:#52525b">${t[0]}</div><div style="font-size:40px;font-weight:700;margin-top:0;line-height:50px">${t[1]}</div><div style="font-size:16px;color:#047857">${t[2]}</div></div>`).join("");
  const sc = LG.sc, mx = sc[0][1];
  const scb = `<div style="position:absolute;left:28px;top:476px;width:1130px">${sc.map(r => `<div style="display:flex;align-items:center;height:30px;font-size:17px"><span style="width:70px;font-weight:600">${r[0].replace("-", "–")}</span><span style="height:20px;width:${r[1] / mx * 900}px;background:#10b981;border-radius:2px"></span><span style="margin-left:10px">${r[1]}</span></div>`).join("")}</div>`;
  page("numbers", card(0, 0, 1190, 804, h3(ZHL ? "赛果分布" : "Results", `${n} ${ZHL ? "场" : "matches"}`) + bar + tl + `<div style="position:absolute;left:28px;top:440px;font-size:20px;font-weight:600">${ZHL ? "最常见比分（前 10）" : "Most common scorelines (top 10)"}</div>` + scb) + insCol(P.numbers.ins));
})();

// ===== Impect squad rating (ISR): before v after the season
(function () {
  const d2 = v => Number(f2(v));
  const has0 = id => TM[id].isr0 !== null;   // Guangxi had no Impect rating before the season
  const rk = (id, k) => 1 + IDS.filter(j => TM[j][k] !== null && d2(TM[j][k]) > d2(TM[id][k]) + 1e-9).length;
  const o = IDS.slice().sort((a, b) => d2(TM[b].isr1) - d2(TM[a].isr1) || (has0(b) ? d2(TM[b].isr0) : -1) - (has0(a) ? d2(TM[a].isr0) : -1) || TM[b].isr1 - TM[a].isr1);
  const all = IDS.flatMap(id => has0(id) ? [TM[id].isr0, TM[id].isr1] : [TM[id].isr1]);
  const lo = Math.floor(Math.min(...all) * 20) / 20, hi = Math.ceil(Math.max(...all) * 20) / 20;
  const CW = 560, sx = v => (v - lo) / (hi - lo) * CW;
  const C0 = "#a1a1aa", C1 = "#16a34a";
  let ax = "", axl = "";
  for (let i = 0; lo + i * 0.05 <= hi + 1e-9; i++) { const v = lo + i * 0.05; ax += `<span style="position:absolute;left:${sx(v)}px;top:0;bottom:0;border-left:1px solid #f4f4f5"></span>`; axl += `<span style="position:absolute;left:${sx(v) - 20}px;top:0;width:40px;text-align:center">${f2(v)}</span>`; }
  const rows = o.map(id => { const t = TM[id], z = has0(id), a = z ? sx(t.isr0) : sx(t.isr1), b = sx(t.isr1), dd = z ? d2(t.isr1) - d2(t.isr0) : 0;
    return `<div style="display:flex;align-items:center;height:39px;border-top:1px solid #f4f4f5;font-size:16.5px"><span style="width:34px;flex:none">${crest(id, 24)}</span><span style="width:104px;flex:none">${ts(id)}</span><span style="width:92px;flex:none;text-align:right;color:#52525b">${z ? `${f2(t.isr0)} <span style="font-size:13.5px">(${rk(id, 'isr0')})</span>` : "–"}</span><span style="width:${CW}px;flex:none;position:relative;height:39px;margin:0 22px">${ax}<span style="position:absolute;left:${Math.min(a, b)}px;width:${Math.abs(b - a)}px;top:18px;height:3px;background:${dd >= 0 ? '#bbf7d0' : '#fecaca'}"></span>${z ? `<span style="position:absolute;left:${a - 7}px;top:12px;width:14px;height:14px;border-radius:7px;background:${C0}"></span>` : ""}<span style="position:absolute;left:${b - 8}px;top:11px;width:16px;height:16px;border-radius:8px;background:${C1}"></span></span><span style="width:92px;flex:none;font-weight:700">${f2(t.isr1)} <span style="font-size:13.5px;font-weight:400;color:#52525b">(${rk(id, 'isr1')})</span></span><span style="width:70px;flex:none;text-align:right;color:${dd > 0 ? '#15803d' : dd < 0 ? '#b91c1c' : '#52525b'}">${z ? sgn(dd, 2) : "–"}</span></div>`; }).join("");
  const hd = `<div style="display:flex;font-size:14px;color:#71717a;height:22px;margin-top:4px"><span style="width:138px"></span><span style="width:92px;text-align:right">${ZHL ? "赛季前" : "Before"}</span><span style="width:${CW}px;margin:0 22px;position:relative;font-size:13.5px">${axl}</span><span style="width:92px">${ZHL ? "末轮后" : "After"}</span><span style="width:70px;text-align:right">${ZHL ? "变化" : "Change"}</span></div>`;
  const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const dz = s => { const [y, m, d] = s.split("-").map(Number); return ZHL ? `${y}年${m}月${d}日` : `${d} ${MON[m - 1]} ${y}`; };
  const lg = legend([[`${dz(LD.isr_dates[0])}${ZHL ? "（赛季前）" : " (pre-season)"}`, C0], [`${dz(LD.isr_dates[1])}${ZHL ? "（末轮后）" : " (after the final round)"}`, C1]]);
  page("isr", card(0, 0, 1190, 804, h3(ZHL ? "ISR：赛季前与末轮后" : "ISR: pre-season and after the final round", ZHL ? "按末轮后 ISR 排序" : "sorted by ISR after the final round") + `<div style="padding:8px 28px 0">${lg}${hd}${rows}</div>`) + insCol(P.isr.ins));
})();

// ===== results by Impect opponent level
(function () {
  const L = P.opplev.lev;
  const th1 = `<tr><th></th><th></th>${L.map(l => `<th colspan="3" style="text-align:center;font-size:17px;border-bottom:2px solid #d4d4d8">${l[1]}</th>`).join("")}</tr>`;
  const sub = ["n", ZHL ? "场均积分" : "Pts/m", ZHL ? "场均 xG 差" : "xG diff/m"];
  const th2 = `<tr><th></th><th>${U.club}</th>${L.map(() => sub.map((h, k) => `<th class="n" style="font-size:14.5px;${k == 0 ? 'padding-left:26px!important' : ''}">${h}</th>`).join("")).join("")}</tr>`;
  const ppm = L.map(l => IDS.filter(id => TM[id].lev[l[0]].n).map(id => TM[id].lev[l[0]].pts / TM[id].lev[l[0]].n));
  const rows = IDS.map(id => `<tr style="height:30px"><td style="width:34px;padding:0 6px!important">${crest(id, 22)}</td><td style="font-size:16.5px;white-space:nowrap">${tn(id)}</td>${L.map((l, li) => { const v = TM[id].lev[l[0]]; if (!v.n) return `<td class="n" style="padding-left:26px!important">0</td><td class="n">–</td><td class="n">–</td>`; const p = v.pts / v.n, x = (v.xg - v.xga) / v.n, t = (p) / 3; return `<td class="n" style="padding-left:26px!important;color:#71717a">${v.n}</td><td class="n" style="font-weight:700;background:${ramp(GREEN, t)};color:${t > 0.6 ? '#fff' : '#18181b'}">${f2(p)}</td><td class="n" style="color:${x > 0 ? '#15803d' : x < 0 ? '#b91c1c' : '#52525b'}">${sgn(x, 2)}</td>`; }).join("")}</tr>`).join("");
  const cap = ZHL ? "表格按球队拼音排序。n = 样本中对阵该档对手的场次。场均积分 0–3，颜色越深越高；xG 差 = 射门 xG − 被射门 xG。" : "Clubs in alphabetical order. n = sample matches against opponents in that band. Points per match 0–3, darker = more; xG diff = shot xG for − shot xG against.";
  page("opplev", card(0, 0, 1800, 576, `<div style="padding:6px 22px 0"><table class="tbl c pt" style="font-size:16.5px">${th1}${th2}${rows}</table><div class="cap" style="margin-top:4px">${cap}</div></div>`) + insRow(P.opplev.ins, 594, 210));
})();

// ===== style heat table
(function () {
  const rows = IDS.map(id => `<tr><td style="width:36px;padding:3px 6px">${crest(id, 26)}</td><td style="font-size:18px">${tn(id)}</td>${TM[id].style.map(v => { const x = rnd(h100(v), 0); return `<td style="text-align:center;font-weight:600;font-size:18px;background:${ramp(DIV, v)};color:${v > 0.82 || v < 0.18 ? '#fff' : '#18181b'}">${x}</td>`; }).join("")}</tr>`).join("");
  page("style", card(0, 0, 1190, 804, `<div style="padding:14px 22px 0"><table class="tbl c" style="font-size:17px;border-collapse:separate;border-spacing:3px"><tr><th></th><th>${U.club}</th>${U.styles.map(s => `<th style="text-align:center;width:128px;line-height:20px;font-size:15.5px">${s}</th>`).join("")}</tr>${rows}</table><div class="cap" style="margin-top:6px">${ZHL ? "表格按球队拼音排序。颜色：红 = 低于联赛平均，绿 = 高于联赛平均（50）。基于各队样本场次。" : "Clubs in alphabetical order. Colour: red = below the league average, green = above (50). Based on each club's sample matches."}</div></div>`) + insCol(P.style.ins));
})();

// ===== formations
(function () {
  const fz = f => ZHL ? f.replace(" (flat)", "（平行）").replace(" (diamond)", "（菱形）") : f;
  const fm = Object.entries(LG.forms), mx = fm[0][1];
  const lb = fm.map(([k, v]) => `<div style="display:flex;align-items:center;height:44px;font-size:17px;border-top:1px solid #f4f4f5"><span style="width:150px;flex:none;font-weight:600">${fz(k)}</span><span style="height:22px;width:${v / mx * 200}px;background:${k.startsWith("5") ? "#3b82f6" : "#10b981"};border-radius:2px"></span><span style="margin-left:8px">${v} <span style="color:#71717a;font-size:14px">(${pc(v / LG.n_start)})</span></span></div>`).join("");
  const left = card(0, 0, 490, 804, h3(ZHL ? "联赛首发阵型" : "League starting formations", `${LG.n_start}`) + `<div style="padding:8px 24px 0">${legend([[ZHL ? "四后卫" : "Back four", "#10b981"], [ZHL ? "五后卫" : "Back five", "#3b82f6"]])}${lb}</div>`);
  const tr = IDS.map(id => `<div style="display:flex;align-items:center;height:43.5px;border-top:1px solid #f4f4f5;font-size:16px"><span style="width:32px;flex:none">${crest(id, 24)}</span><span style="width:${ZHL ? 100 : 120}px;flex:none">${ts(id)}</span>${Object.entries(TM[id].form).map(([k, v]) => `<span style="width:172px;flex:none;white-space:nowrap"><span style="display:inline-block;width:9px;height:9px;border-radius:50%;background:${k.startsWith("5") ? "#3b82f6" : "#10b981"};margin-right:6px"></span>${fz(k)} <b>${v}</b></span>`).join("")}${TM[id].form_tie ? `<span style="flex:none;white-space:nowrap;color:#71717a">${ZHL ? `另 ${TM[id].form_tie[0]} 种各 <b>${TM[id].form_tie[1]}</b> 场` : `${TM[id].form_tie[0]} others, <b>${TM[id].form_tie[1]}</b> each`}</span>` : ""}</div>`).join("");
  page("forms", left + card(505, 0, 690, 804, h3(ZHL ? "各队最常用的三种首发阵型（场次）" : "Three most-used starting formations by club (starts)") + `<div style="padding:6px 20px 0">${tr}</div>`) + insCol(P.forms.ins));
})();

// ===== possession & territory
page("poss", card(0, 0, 1190, 804, `<div style="position:absolute;left:12px;top:14px;display:flex;gap:6px">${rankCol(ZHL ? "控球率" : "Possession", t => t.sc.RATIO_BALL_POSSESSION, true, pc, 384)}${rankCol(ZHL ? "进攻三区传球占比" : "Final-third pass share", t => t.sc.FIELD_TILT, true, pc, 384)}${rankCol(ZHL ? "传球成功率" : "Passing accuracy", t => t.sc.RATIO_PASSING_ACCURACY, true, p1, 384)}</div>${rkLeg()}`) + insCol(P.poss.ins));

// ===== phase shares
(function () {
  const K = ["touchesAtPhaseInPossessionShare", "touchesAtPhaseAttackingTransitionShare", "opponentTouchesAtPhaseInPossessionShare", "opponentTouchesAtPhaseAttackingTransitionShare", "touchesAtPhaseSecondBallShare", "touchesAtPhaseSetPieceShare"];
  const cols = ["#dc348e", "#f77d28", "#a1a1aa", "#d4d4d8", "#9089f7", "#00c0c7"];
  const segs = K.map((k, i) => ({f: t => t.phase[k], c: cols[i], tc: i == 2 || i == 3 ? '#27272a' : '#fff'}));
  const o = sortBy(t => t.phase[K[0]]);
  page("phase", card(0, 0, 1190, 804, `<div style="padding:18px 24px 4px">${legend(U.ph6.map((l, i) => [l, cols[i]]))}</div><div style="padding:0 14px">${stackBars(o, segs, 1160, {fmt: v => "", max: 1, valW: 10, rowH: 43, inner: v => p1(v)})}</div><div class="cap" style="padding:0 24px">${ZHL ? "按本队阵地进攻占比排序。各段合计 = 100%。" : "Sorted by own settled-possession share. Segments sum to 100%."}</div>`) + insCol(P.phase.ins));
})();

// ===== progression by action
(function () {
  const A = ["LOW_PASS", "CHIPPED_PASS", "DIAGONAL_PASS", "DRIBBLE", "HIGH_CROSS", "LOW_CROSS", "SHORT_AERIAL_PASS", "HEADER"];
  const cols = ["#10b981", "#0ea5e9", "#6366f1", "#f59e0b", "#ec4899", "#f43f5e", "#a1a1aa", "#52525b"];
  const segs = A.map((a, i) => ({f: t => t.su["BYPASSED_OPPONENTS_BY_ACTION_" + a], c: cols[i]})).concat([{f: t => t.su.BYPASSED_OPPONENTS - A.reduce((s, a) => s + t.su["BYPASSED_OPPONENTS_BY_ACTION_" + a], 0), c: "#e4e4e7"}]);
  const o = sortBy(t => t.su.BYPASSED_OPPONENTS);
  const bd = sortBy(t => t.su.BYPASSED_DEFENDERS);
  page("prog", card(0, 0, 790, 804, h3(ZHL ? "场均越过对手人数（按动作）" : "Opponents bypassed per match, by action", ZHL ? "柱末数值 = 越过对手总数" : "value = total bypassed") + `<div style="padding:8px 22px 0">${legend(A.map((a, i) => [U.act[a], cols[i]]).concat([[ZHL ? "其他动作" : "Other actions", "#e4e4e7"]]))}</div><div style="padding:0 10px">${stackBars(o, segs, 770, {fmt: f1, rowH: 40, labW: 150, total: t => t.su.BYPASSED_OPPONENTS})}</div>`) + card(805, 0, 390, 804, `<div style="padding:16px 4px 0">${rankCol(ZHL ? "场均越过后卫人数" : "Defenders bypassed per match", t => t.su.BYPASSED_DEFENDERS, true, f1, 380)}</div>${rkLeg()}`) + insCol(P.prog.ins));
})();

// ===== xG by phase for / against
function phaseStack(key, fld, desc, totK) {
  const K = ["IN_POSSESSION", "ATTACKING_TRANSITION", "SET_PIECE", "SECOND_BALL"];
  const segs = K.map(k => ({f: t => t[fld][k] / t.P, c: PHC[k]}));
  const o = sortBy(t => t[totK] / t.P, desc);
  page(key, card(0, 0, 1190, 804, `<div style="padding:18px 24px 4px">${legend(K.map(k => [U.ph4[k], PHC[k]]))}</div><div style="padding:0 14px">${stackBars(o, segs, 1160, {fmt: f2, rowH: 44, inner: f2})}</div><div class="cap" style="padding:0 24px">${ZHL ? "各阶段之和 = 场均射门 xG（含点球）。" : "Phases sum to shot-based xG per match (penalties included)."}</div>`) + insCol(P[key].ins));
}
phaseStack("xgfor", "xg_ph", true, "xg");

// ===== non-penalty shot xG, post-shot xG and goals (per match over the sample, for and against)
(function () {
  const dd = (a, b) => Number(f2(a)) - Number(f2(b));            // difference of the displayed two-decimal per-match values
  const col = v => v > 0.004 ? "#15803d" : v < -0.004 ? "#b91c1c" : "#52525b";
  const dc = v => `<td class="n" style="font-weight:700;color:${col(v)}">${sgn(v, 2)}</td>`;
  const H = ZHL ? ["进球", "射门 xG", "射正后 xG", "射正后 xG − 射门 xG", "进球 − 射正后 xG", "失球", "被射门 xG", "被射正后 xG", "扑救贡献"]
                : ["Goals", "Shot xG", "Post-shot xG", "Post-shot xG − shot xG", "Goals − post-shot xG", "Conceded", "Shot xG against", "Post-shot xG against", "Goals prevented"];
  const th1 = `<tr><th></th><th></th><th></th><th colspan="5" style="text-align:center;font-size:17px;border-bottom:2px solid #16a34a;color:#047857">${ZHL ? "进攻" : "Attacking"}</th><th style="width:18px"></th><th colspan="4" style="text-align:center;font-size:17px;border-bottom:2px solid #1d4ed8;color:#1d4ed8">${ZHL ? "防守" : "Defending"}</th></tr>`;
  const th2 = `<tr><th></th><th>${U.club}</th><th class="n" style="font-size:14px">n</th>${H.slice(0, 5).map(h => `<th class="n" style="font-size:14px;line-height:17px;width:104px">${h}</th>`).join("")}<th></th>${H.slice(5).map(h => `<th class="n" style="font-size:14px;line-height:17px;width:104px">${h}</th>`).join("")}</tr>`;
  const rows = IDS.map(id => { const P_ = TM[id].P, q = Object.fromEntries(Object.entries(TM[id].finnp).map(([k, v]) => [k, v / P_]));
    return `<tr style="height:38px"><td style="width:34px;padding:0 6px!important">${crest(id, 24)}</td><td style="font-size:17px;white-space:nowrap">${ts(id)}</td><td class="n" style="color:#71717a;font-size:15px">${P_}</td><td class="n">${f2(q.g)}</td><td class="n">${f2(q.xg)}</td><td class="n">${f2(q.ps)}</td>${dc(dd(q.ps, q.xg))}${dc(dd(q.g, q.ps))}<td></td><td class="n">${f2(q.ga)}</td><td class="n">${f2(q.xga)}</td><td class="n">${f2(q.psa)}</td>${dc(dd(q.psa, q.ga))}</tr>`; }).join("");
  const cap = ZHL ? "表格按球队拼音排序，所有数值为样本场均（n = 样本场次），不含点球。差值按显示的两位小数计算。射正后 xG − 射门 xG 为正：射门落点带来增益；进球 − 射正后 xG 为正：进球多于射正质量对应的预期；扑救贡献 = 对手射正后 xG − 失球，为正表示少丢球。"
                  : "Clubs in alphabetical order; all values are per match over the sample (n = sample matches) and exclude penalties. Differences use the displayed two-decimal values. Post-shot xG − shot xG above 0: added value from shot placement; goals − post-shot xG above 0: more goals than the quality of the shots on target implies; goals prevented = opponents' post-shot xG − goals conceded, above 0 = fewer goals conceded.";
  page("finish", card(0, 0, 1190, 804, `<div style="padding:8px 18px 0"><table class="tbl c pt" style="font-size:16.5px">${th1}${th2}${rows}</table><div class="cap" style="margin-top:6px;line-height:20px">${cap}</div></div>`) + insCol(P.finish.ins));
})();

// ===== suffered progression
page("suffer", card(0, 0, 1190, 804, `<div style="position:absolute;left:12px;top:14px;display:flex;gap:6px">${rankCol(ZHL ? "对手场均越过人数" : "Opponents bypassed by the opposition", t => t.su.SUFFERED_BYPASSED_OPPONENTS, false, f1, 384)}${rankCol(ZHL ? "对手场均越过后卫人数" : "Defenders bypassed by the opposition", t => t.su.SUFFERED_BYPASSED_DEFENDERS, false, f1, 384)}${rankCol(ZHL ? "越过人数差（本队 − 对手）" : "Net bypassed (own − opposition)", t => t.su.BYPASSED_OPPONENTS - t.su.SUFFERED_BYPASSED_OPPONENTS, true, v => sgn(v, 1), 384)}</div>${rkLeg()}`) + insCol(P.suffer.ins));
phaseStack("xgag", "xga_ph", false, "xga");

// ===== pressing scatter
(function () {
  const W = 760, H = 730, pl = 64, pr = 24, pt = 24, pb = 60;
  const xs = IDS.map(id => TM[id].sc.PPDA), ys = IDS.map(id => TM[id].sc.MEAN_PRESSURE_HEIGHT);
  const x0 = Math.floor(Math.min(...xs)) - 0.5, x1 = Math.ceil(Math.max(...xs)) + 0.5, y0 = Math.floor(Math.min(...ys)) - 1, y1 = Math.ceil(Math.max(...ys)) + 1;
  const sx = v => pl + (x1 - v) / (x1 - x0) * (W - pl - pr), sy = v => pt + (y1 - v) / (y1 - y0) * (H - pt - pb);
  let s = `<svg width="${W}" height="${H}">`;
  for (let v = Math.ceil(x0); v <= x1; v++) s += `<line x1="${sx(v)}" x2="${sx(v)}" y1="${pt}" y2="${H - pb}" stroke="#f4f4f5"/><text x="${sx(v)}" y="${H - pb + 22}" text-anchor="middle" font-size="14" fill="#71717a">${v}</text>`;
  for (let v = Math.ceil(y0); v <= y1; v += 2) s += `<line x1="${pl}" x2="${W - pr}" y1="${sy(v)}" y2="${sy(v)}" stroke="#f4f4f5"/><text x="${pl - 10}" y="${sy(v) + 5}" text-anchor="end" font-size="14" fill="#71717a">${v}</text>`;
  IDS.forEach((id, i) => s += crestSvg(id, sx(xs[i]), sy(ys[i]), 34));
  s += `<text x="${(W + pl) / 2}" y="${H - 10}" text-anchor="middle" font-size="15" fill="#52525b">${ZHL ? "PPDA（向右越低 = 压迫越强）→" : "PPDA (lower to the right = more intense) →"}</text><text transform="translate(18 ${(H - pb) / 2}) rotate(-90)" text-anchor="middle" font-size="15" fill="#52525b">${ZHL ? "平均压迫高度（米）→" : "Mean pressing height (m) →"}</text></svg>`;
  page("press", card(0, 0, 790, 804, h3(ZHL ? "PPDA 与压迫高度" : "PPDA and pressing height") + `<div style="margin:6px 0 0 8px">${s}</div>`) + card(805, 0, 390, 804, `<div style="padding:16px 4px 0">${rankCol(ZHL ? "场均压迫次数" : "Presses per match", t => t.su.NUMBER_OF_PRESSES, true, f1, 380)}</div>${rkLeg()}`) + insCol(P.press.ins));
})();

// ===== ball wins
(function () {
  const Z = ["FIRST_THIRD", "MIDDLE_THIRD", "FINAL_THIRD", "OPPONENT_BOX"]; const cols = ["#a7f3d0", "#34d399", "#059669", "#065f46", "#d4d4d8"];
  const segs = Z.map((z, i) => ({f: t => t.su["BALL_WIN_REMOVED_OPPONENTS_IN_PITCH_POSITION_" + z], c: cols[i]})).concat([{f: t => t.su.BALL_WIN_REMOVED_OPPONENTS - Z.reduce((s, z) => s + t.su["BALL_WIN_REMOVED_OPPONENTS_IN_PITCH_POSITION_" + z], 0), c: cols[4]}]);
  const o = sortBy(t => t.su.BALL_WIN_REMOVED_OPPONENTS);
  page("wins", card(0, 0, 790, 804, h3(ZHL ? "场均抢断越过对手人数（按区域）" : "Opponents removed by ball wins per match, by zone") + `<div style="padding:8px 22px 0">${legend(U.thirds.map((l, i) => [l, cols[i]]))}</div><div style="padding:0 10px">${stackBars(o, segs, 770, {fmt: f1, rowH: 42, labW: 150, total: t => t.su.BALL_WIN_REMOVED_OPPONENTS})}</div>`) + card(805, 0, 390, 804, `<div style="padding:16px 4px 0">${rankCol(ZHL ? "场均关键失误（越少越好）" : "Critical ball losses per match (fewest first)", t => t.su.CRITICAL_BALL_LOSS_NUMBER, false, f1, 380)}</div>${rkLeg()}`) + insCol(P.wins.ins));
})();

// ===== set pieces table
(function () {
  const o = sortBy(t => t.xg_ph.SET_PIECE / t.P);
  const th = ZHL ? ["", "球队", "n", "进球", "xG", "失球", "被 xG", "角球", "角球进球", "任意球进球", "界外球进球"] : ["", "Club", "n", "Goals", "xG", "Conc.", "xGA", "Corners", "Corner goals", "Free-kick goals", "Throw-in goals"];
  const rows = o.map(id => { const t = TM[id]; return `<tr><td style="width:36px;padding:3px 6px">${crest(id, 24)}</td><td>${tn(id)}</td><td class="n" style="color:#71717a;font-size:15px">${t.P}</td><td class="n" style="font-weight:700">${f2(t.g_ph.SET_PIECE / t.P)}</td><td class="n">${f2(t.xg_ph.SET_PIECE / t.P)}</td><td class="n" style="font-weight:700">${f2(t.ga_ph.SET_PIECE / t.P)}</td><td class="n">${f2(t.xga_ph.SET_PIECE / t.P)}</td><td class="n" style="color:#52525b">${t.sp.att_CORNER_n}</td><td class="n">${t.sp.att_CORNER_g}</td><td class="n">${t.sp.att_FREE_KICK_g}</td><td class="n">${t.sp.att_THROW_IN_g}</td></tr>`; }).join("");
  page("sp", card(0, 0, 1190, 804, `<div style="padding:12px 22px 0"><table class="tbl c" style="font-size:18px"><tr>${th.map((h, i) => `<th class="${i > 1 ? 'n' : ''}" style="line-height:20px">${h}</th>`).join("")}</tr><tr><th></th><th></th><th></th><th colspan="4" style="text-align:center;color:#047857">${ZHL ? "定位球阶段（场均）" : "Set-piece phase (per match)"}</th><th colspan="4" style="text-align:center;color:#047857">${ZHL ? "按定位球类型，本队主罚（样本合计）" : "By set-piece type, own deliveries (sample totals)"}</th></tr>${rows}</table><div class="cap" style="margin-top:8px;line-height:20px">${KOL ? `세트피스 xG 순. 왼쪽은 Impect 세트피스 국면 합계(리그 ${f0(IDS.reduce((s, id) => s + TM[id].g_ph.SET_PIECE, 0))}골), 오른쪽은 코너킥·프리킥·스로인 시퀀스 기준(리그 ${LG.lg_sp.CORNER[1]} + ${LG.lg_sp.FREE_KICK[1]} + ${LG.lg_sp.THROW_IN[1]}골). 두 수치는 Impect의 서로 다른 집계 기준이며 상호 환산하지 않음.` : ZHL ? `按场均定位球 xG 排序；n = 样本场次。左侧为 Impect 定位球阶段场均值（样本联赛合计 ${f0(IDS.reduce((s, id) => s + TM[id].g_ph.SET_PIECE, 0))} 球）；右侧为按角球、任意球、界外球序列统计的样本合计（联赛 ${LG.lg_sp.CORNER[1]} + ${LG.lg_sp.FREE_KICK[1]} + ${LG.lg_sp.THROW_IN[1]} 球）。两者为 Impect 的不同统计口径，未做相互换算。` : `Sorted by set-piece xG. Left: Impect set-piece phase totals (league: ${f0(IDS.reduce((s, id) => s + TM[id].g_ph.SET_PIECE, 0))} goals). Right: corner, free-kick and throw-in sequences (league: ${LG.lg_sp.CORNER[1]} + ${LG.lg_sp.FREE_KICK[1]} + ${LG.lg_sp.THROW_IN[1]} goals). These are separate Impect aggregations and are not reconciled.`}</div></div>`) + insCol(P.sp.ins));
})();

// ===== corners, pens, headers
(function () {
  const ct = LG.corner_types.slice().sort((a, b) => b[1] - a[1]); const mx = ct[0][1];
  const ch = ZHL ? ["类型", "次数", "进球", "xG", "每 100 次 xG"] : ["Type", "Corners", "Goals", "xG", "xG per 100"];
  const crow = ct.map(r => `<tr><td>${U.ctype[r[0]]}</td><td class="n" style="white-space:nowrap"><span style="display:inline-block;height:14px;width:${r[1] / mx * 110}px;background:#10b981;border-radius:2px;margin-right:8px;vertical-align:-1px"></span>${r[1]}</td><td class="n">${f0(r[3])}</td><td class="n">${f1(r[2])}</td><td class="n">${f1(r[2] / r[1] * 100)}</td></tr>`).join("");
  const left = card(0, 0, 560, 804, h3(ZHL ? "角球落点类型（联赛）" : "Corner deliveries by type (league)") + `<div style="padding:8px 22px 0"><table class="tbl c" style="font-size:17px"><tr>${ch.map((h, i) => `<th class="${i ? 'n' : ''}">${h}</th>`).join("")}</tr>${crow}</table><div class="cap" style="margin-top:12px;line-height:20px">${KOL ? `코너킥 유형별 합계 ${f0(LG.corner_types.reduce((s, r) => s + r[3], 0))}골, ${f1(LG.corner_types.reduce((s, r) => s + r[2], 0))} xG. 코너킥 시퀀스 합계는 ${LG.lg_sp.CORNER[1]}골, ${f1(LG.lg_sp.CORNER[2])} xG. 두 수치는 Impect의 서로 다른 집계 기준임.` : ZHL ? `角球类型细分合计 ${f0(LG.corner_types.reduce((s, r) => s + r[3], 0))} 球、${f1(LG.corner_types.reduce((s, r) => s + r[2], 0))} xG；角球序列合计为 ${LG.lg_sp.CORNER[1]} 球、${f1(LG.lg_sp.CORNER[2])} xG。两者为 Impect 的不同统计口径。` : `The corner-type breakdown totals ${f0(LG.corner_types.reduce((s, r) => s + r[3], 0))} goals and ${f1(LG.corner_types.reduce((s, r) => s + r[2], 0))} xG; corner sequences total ${LG.lg_sp.CORNER[1]} goals and ${f1(LG.lg_sp.CORNER[2])} xG. These are separate Impect aggregations.`}</div></div>`);
  const o = sortBy(t => t.GF / t.P);
  const th = ZHL ? ["", "球队", "n", "点球进球", "点球 xG", "头球进球", "头球 xG", "远射进球", "远射 xG"] : ["", "Club", "n", "Pen. goals", "Pen. xG", "Header goals", "Header xG", "Long-range goals", "Long-range xG"];
  const rows = o.map(id => { const t = TM[id]; return `<tr><td style="width:34px;padding:3px 6px">${crest(id, 22)}</td><td style="white-space:nowrap">${ts(id)}</td><td class="n" style="color:#71717a;font-size:15px">${t.P}</td><td class="n" style="font-weight:700">${f0(t.pen[0])}</td><td class="n" style="color:#52525b">${f1(t.pen[1])}</td><td class="n" style="font-weight:700">${f0(t.hdr[0])}</td><td class="n" style="color:#52525b">${f1(t.hdr[1])}</td><td class="n" style="font-weight:700">${f0(t.lrs[0])}</td><td class="n" style="color:#52525b">${f1(t.lrs[1])}</td></tr>`; }).join("");
  page("corners", left + card(575, 0, 620, 804, `<div style="padding:12px 16px 0"><table class="tbl c" style="font-size:16.5px"><tr>${th.map((h, i) => `<th class="${i > 1 ? 'n' : ''}" style="line-height:18px;font-size:14px">${h}</th>`).join("")}</tr>${rows}</table><div class="cap" style="margin-top:6px">${ZHL ? "按场均进球排序；数值为样本合计，n = 样本场次；不含乌龙球。" : "Sorted by goals per match; values are sample totals, n = sample matches; own goals excluded."}</div></div>`) + insCol(P.corners.ins));
})();

// ===== goal timing
(function () {
  const b = LG.bins, mx = Math.max(...b);
  const lb = `<div style="display:flex;align-items:flex-end;gap:14px;height:230px;padding:0 30px">${b.map((v, i) => `<div style="flex:1;text-align:center"><div style="font-size:18px;font-weight:700">${v}</div><div style="height:${v / mx * 170}px;background:${i == 5 ? '#047857' : '#10b981'};border-radius:3px 3px 0 0"></div><div style="font-size:15px;color:#52525b;margin-top:6px">${U.bins[i]}'</div></div>`).join("")}</div>`;
  const all = IDS.flatMap(id => TM[id].flow.for.concat(TM[id].flow.against)); const hm = Math.max(...all);
  const cell = (v, c) => `<td style="text-align:center;padding:2px 0;font-size:15px;font-weight:600;background:${ramp(c, v / hm)};color:${v / hm > 0.6 ? '#fff' : '#18181b'}">${v}</td>`;
  const REDS = ["#fef2f2", "#fecaca", "#f87171", "#dc2626", "#991b1b"];
  const rows = IDS.map(id => `<tr><td style="padding:1px 6px">${crest(id, 20)}</td><td style="font-size:15px;padding:1px 6px;white-space:nowrap">${ts(id)}</td><td style="font-size:13.5px;color:#71717a;text-align:right;padding:1px 4px">${TM[id].P}</td>${TM[id].flow.for.map(v => cell(v, GREEN)).join("")}<td style="width:14px"></td>${TM[id].flow.against.map(v => cell(v, REDS)).join("")}</tr>`).join("");
  const hdr = `<tr><th></th><th></th><th style="font-size:12.5px;padding:2px">n</th>${U.bins.map(x => `<th style="text-align:center;font-size:12.5px;padding:2px">${x}</th>`).join("")}<th></th>${U.bins.map(x => `<th style="text-align:center;font-size:12.5px;padding:2px">${x}</th>`).join("")}</tr>`;
  page("timing", card(0, 0, 470, 804, h3(ZHL ? "联赛进球按时段" : "League goals by period", `${LG.goals}`) + `<div style="margin-top:60px">${lb}</div><div class="cap" style="padding:24px 30px;line-height:22px">${KOL ? `추가시간 득점 ${LG.stop}골, 31–45+ 및 76–90+ 구간에 포함.` : ZHL ? `补时进球 ${LG.stop} 个，计入 31–45+ 与 76–90+ 时段。` : `${LG.stop} stoppage-time goals, counted in the 31–45+ and 76–90+ periods.`}</div>`) + card(485, 0, 710, 804, `<div style="padding:14px 12px 0"><div style="display:flex;font-size:16px;font-weight:600;margin-left:178px"><span style="width:270px;text-align:center;color:#047857">${ZHL ? "进球" : "Scored"}</span><span style="width:270px;text-align:center;color:#b91c1c;margin-left:14px">${ZHL ? "失球" : "Conceded"}</span></div><table style="border-collapse:separate;border-spacing:2px;margin-top:4px">${hdr}${rows}</table><div class="cap" style="margin-top:6px">${ZHL ? "各队样本合计（n = 样本场次）。" : "Sample totals per club (n = sample matches)."}</div></div>`) + insCol(P.timing.ins));
})();

// ===== game state
(function () {
  const th = ZHL ? ["", "球队", "n", "领先 / 平局 / 落后（时间占比）", "首开纪录（场）", "其中积分", "曾落后（场）", "其中积分", "红牌"] : ["", "Club", "n", "Leading / level / trailing (share of time)", "Scored first", "Pts", "Trailed", "Pts", "Reds"];
  const rows = IDS.map(id => { const t = TM[id], st = t.flow.state, tot = st.Leading[0] + st.Level[0] + st.Trailing[0]; const seg = [["Leading", "#16a34a"], ["Level", "#a1a1aa"], ["Trailing", "#dc2626"]].map(([k, c]) => `<span style="display:inline-block;height:20px;width:${st[k][0] / tot * 330}px;background:${c};color:#fff;font-size:12.5px;text-align:center;line-height:20px">${pc(st[k][0] / tot)}</span>`).join(""); return `<tr><td style="width:34px;padding:3px 6px">${crest(id, 22)}</td><td style="white-space:nowrap">${ts(id)}</td><td class="n" style="color:#71717a;font-size:15px">${t.P}</td><td style="white-space:nowrap">${seg}</td><td class="n">${t.flow.first[0]}</td><td class="n" style="color:#52525b">${t.flow.first[1]}</td><td class="n">${t.flow.cb[0]}</td><td class="n" style="color:#52525b">${t.flow.cb[1]}</td><td class="n" style="font-weight:700">${t.reds}</td></tr>`; }).join("");
  page("state", card(0, 0, 1190, 804, `<div style="padding:12px 20px 0"><table class="tbl c" style="font-size:17px"><tr>${th.map((h, i) => `<th class="${i > 3 || i == 2 ? 'n' : ''}" style="font-size:14.5px;line-height:18px">${h}</th>`).join("")}</tr>${rows}</table><div class="cap" style="margin-top:6px;line-height:20px">${ZHL ? "各队样本合计，n = 样本场次。时间按事件时钟计算。“曾落后”= 比赛中曾处于落后的场次；其中积分 = 这些比赛最终获得的积分。红牌含两黄变一红。" : "Sample totals per club, n = sample matches. Time from the event clock. Trailed = matches in which the club was behind at some point; Pts = points finally taken from those matches. Reds include second yellows."}</div></div>`) + insCol(P.state.ins));
})();

// ===== ranking heat tables
function heat(key) {
  const cols = RK[key];
  const fmt = (c, v) => c.fmt === 'p' ? pc(v) : c.fmt === 'p1' ? p1(v) : c.fmt === 0 ? f0(v) : c.fmt === 1 ? f1(v) : f2(v).replace(/^-/, "−");
  const rows = IDS.map(id => `<tr style="height:37px"><td style="width:34px;padding:0 6px">${crest(id, 24)}</td><td style="font-size:17px;white-space:nowrap">${ts(id)}</td>${cols.map(c => { const r = c.r[id], t = 1 - (r - 1) / 15; return `<td style="text-align:center;background:${ramp(GREEN, t)};color:${t > 0.6 ? '#fff' : '#18181b'};padding:1px 2px"><div style="font-size:16px;font-weight:700;line-height:18px">${r}</div><div style="font-size:12px;line-height:14px;opacity:.85">${fmt(c, c.v[id])}</div></td>`; }).join("")}</tr>`).join("");
  page(key, card(0, 0, 1800, 704, `<div style="padding:10px 18px 0"><table style="border-collapse:separate;border-spacing:2px;width:100%"><tr><th></th><th></th>${cols.map(c => `<th style="font-size:15px;font-weight:600;color:#3f3f46;line-height:18px;padding:4px 2px;text-align:center">${ZHL ? c.zh : c.en}</th>`).join("")}</tr>${rows}</table></div>`) + `<div class="ins" style="left:0;top:722px;bottom:auto;width:1800px;height:82px;padding-top:16px"><div class="t" style="font-size:21px">${P[key].ins[0][1]}<span style="font-weight:400;font-size:19.5px;margin-left:24px;color:#27272a">${P[key].ins[0][2]}</span></div></div>`);
}
["rk_att", "rk_eff", "rk_def", "rk_press", "rk_duel", "rk_recv"].forEach(heat);

// ===== player tables
const posTxt = r => r.pos.map(p => `${U.pos_[p[0]]} ${f1(p[1])}`).join(" · ");
function ptable(key, cols, rows, rowH = 33, fs = 16.5) {
  const head = `<tr><th style="width:40px">#</th><th>${U.player}</th><th>${U.club}</th>${cols.map(c => `<th class="${c[0] === U.pos || (c[2] || "").includes("text-align:left") ? "" : "n"}" style="line-height:17px;font-size:14px">${c[0]}</th>`).join("")}</tr>`;
  const body = rows.map((r, i) => `<tr style="height:${rowH}px"><td style="color:#71717a">${r.rk}.</td><td style="font-weight:600;white-space:nowrap">${r.name}</td><td style="white-space:nowrap">${crest(r.sq, 20)} <span style="vertical-align:4px">${ts(r.sq)}</span></td>${cols.map(c => `<td class="n" style="${c[2] || ''}">${c[1](r)}</td>`).join("")}</tr>`).join("");
  return `<table class="tbl c pt" style="font-size:${fs}px">${head}${body}</table>`;
}
const m2 = v => f2(v).replace(/^-/, "−");   // display minus for values that can be negative
const sc = r => m2(r.IMPECT_SCORE_PACKING), so = r => m2(r.OFFENSIVE_IMPECT_SCORE_PACKING), sd = r => m2(r.DEFENSIVE_IMPECT_SCORE_PACKING);
const bold = "font-weight:700;color:#065f46";
const per = ZHL ? "/90" : "/90";
function plPage(k, cols, extraNote) {
  const key = "pl_" + k, L_ = LD.lists[k];
  const sv = k == "GK" ? r => f2(r.GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG) : r => f2(r.IMPECT_SCORE_PACKING);  // rank on the displayed value; rows are sorted
  const rows = L_.rows.map(r => Object.assign({}, r, { rk: 1 + L_.rows.findIndex(o => sv(o) === sv(r)) }));
  const rh = k == "ST" ? 56 : Math.min(34, Math.floor(700 / rows.length));
  page(key, card(0, 0, 1800, 752, `<div style="padding:6px 20px 0">${ptable(key, cols, rows, rh, k == "ST" ? 18 : rh < 32 ? 15.5 : 16.5)}</div>`) + `<div style="position:absolute;left:0;top:760px;width:1800px;font-size:16.5px;color:#27272a;line-height:22px"><b>${P[key].note}</b> ${extraNote || ""}</div>`);
}
const posC = [U.pos, posTxt, "text-align:left;color:#52525b;font-size:14px;white-space:nowrap"];
const fmC = [U.fm, r => f1(r.share)];
plPage("overall", [posC, fmC, [U.score, sc, bold], [U.off, so], [U.def, sd], [U.goals, r => r.goals], [U.ast, r => r.fp], ["xG", r => f1(r.xg)], ["xA", r => f1(r.xa)]], ZHL ? "位置为该球员在该队样本比赛中的出场分布（折合场次）。进球、助攻、xG、xA 为该队样本场次内合计。" : "Positions show the player's minutes at that club in its sample matches (full-match equivalents). Goals, assists, xG and xA are totals over that club's sample matches.");
(function () {
  // per-90 goals / final-pass assists: players with at least LD.floor full matches for one club; rank on the displayed value
  const tb = (rows, k, cnt, lab) => `<table class="tbl c pt" style="font-size:16px"><tr><th style="width:36px">#</th><th>${U.player}</th><th>${U.club}</th><th class="n" style="font-size:14px">${lab}/90</th><th class="n" style="font-size:14px">${lab}</th>${k == "g90" ? `<th class="n" style="font-size:14px">${ZHL ? "点球" : "Pens"}</th>` : ""}<th class="n" style="font-size:14px">${ZHL ? "折合场次" : "Full matches"}</th><th class="n" style="font-size:14px">${k == "g90" ? "xG" : "xA"}</th></tr>${rows.map(r => { const rk = 1 + rows.findIndex(o => f2(o[k]) === f2(r[k])); return `<tr style="height:${Math.min(31, Math.floor(690 / rows.length))}px"><td style="color:#71717a">${rk}.</td><td style="font-weight:600;white-space:nowrap">${r.name}</td><td style="white-space:nowrap">${crest(r.sq, 20)} <span style="vertical-align:4px">${ts(r.sq)}</span></td><td class="n" style="${bold}">${f2(r[k])}</td><td class="n">${r[cnt]}</td>${k == "g90" ? `<td class="n" style="color:#52525b">${r.pens ? "(" + r.pens + ")" : ""}</td>` : ""}<td class="n" style="color:#52525b">${f1(r.share)}</td><td class="n" style="color:#52525b">${f1(k == "g90" ? r.xg : r.xa)}</td></tr>`; }).join("")}</table>`;
  page("pl_ga", card(0, 0, 892, 772, h3(ZHL ? "每 90 分钟进球" : "Goals per 90") + `<div style="padding:4px 18px 0">${tb(LD.scorers, "g90", "goals", U.goals)}</div>`) + card(908, 0, 892, 772, h3(ZHL ? "每 90 分钟助攻（最后一传）" : "Assists per 90 (final pass)") + `<div style="padding:4px 18px 0">${tb(LD.assisters, "a90", "fp", U.ast)}</div>`) + `<div style="position:absolute;left:0;top:780px;width:1800px;font-size:16.5px;color:#27272a;line-height:22px"><b>${P.pl_ga.note}</b></div>`);
})();
const pacc = [ZHL ? "传球成功率" : "Pass acc.", r => pc(r.RATIO_PASSING_ACCURACY)], aer = [ZHL ? "空中对抗成功率" : "Aerial won", r => pc(r.RATIO_AERIAL_DUELS)];
const byp = [ZHL ? "越过对手" + per : "Opp. bypassed" + per, r => f1(r.BYPASSED_OPPONENTS)], bwin = [ZHL ? "抢断越过对手" + per : "Ball-win removed" + per, r => f1(r.BALL_WIN_REMOVED_OPPONENTS)];
const press = [ZHL ? "压迫" + per : "Presses" + per, r => f1(r.NUMBER_OF_PRESSES)], xa90 = ["xA" + per, r => f2(r.EXPECTED_GOAL_ASSISTS)], xg90 = ["xG" + per, r => f2(r.SHOT_XG)], recv = [ZHL ? "接球越过后卫" + per : "Def. bypassed receiving" + per, r => f1(r.BYPASSED_DEFENDERS_RECEIVING)];
const shots = [ZHL ? "射门" + per : "Shots" + per, r => f2(r.SHOT_AT_GOAL_NUMBER)], gt = [U.goals, r => r.goals], at = [U.ast, r => r.fp];
// Impect player-profile names (EN from Impect's profile codes; ZH = this report's translation)
const PROF = {
  AERIALLY_DOMINANT_CB: ["Aerially dominant CB", "制空型中卫"], AGGRESSIVE_CB: ["Aggressive CB", "侵略型中卫"], BALL_PLAYING_CB: ["Ball-playing CB", "出球型中卫"], STRATEGIC_CB: ["Strategic CB", "策略型中卫"],
  CLASSIC_BACK_4_RB: ["Classic back-four RB", "传统型右后卫"], CLASSIC_BACK_4_LB: ["Classic back-four LB", "传统型左后卫"], CREATIVE_RB: ["Creative RB", "创造型右后卫"], CREATIVE_LB: ["Creative LB", "创造型左后卫"],
  RIGHT_WINGBACK: ["Right wing-back", "右翼卫"], LEFT_WINGBACK: ["Left wing-back", "左翼卫"],
  ANCHORMAN: ["Anchorman", "拖后型后腰"], BALL_WINNING_MIDFIELDER: ["Ball-winning midfielder", "抢球型中场"], BOX_TO_BOX_MIDFIELDER: ["Box-to-box midfielder", "全能型中场"], DEEP_LYING_PLAYMAKER: ["Deep-lying playmaker", "拖后组织者"], CENTRAL_CREATOR: ["Central creator", "中路创造者"],
  CLASSIC_RIGHT_WINGER: ["Classic right winger", "传统型右边锋"], CLASSIC_LEFT_WINGER: ["Classic left winger", "传统型左边锋"], DEEP_RUNNING_RIGHT_WINGER: ["Deep-running right winger", "前插型右边锋"], DEEP_RUNNING_LEFT_WINGER: ["Deep-running left winger", "前插型左边锋"],
  DEFENSIVE_RIGHT_WINGER: ["Defensive right winger", "防守型右边锋"], DEFENSIVE_LEFT_WINGER: ["Defensive left winger", "防守型左边锋"], DEEP_LYING_STRIKER: ["Deep-lying striker", "回撤型前锋"],
  COMPLETE_FORWARD: ["Complete forward", "全能型前锋"], DEEP_RUNNING_STRIKER: ["Deep-running striker", "前插型前锋"], POACHER: ["Poacher", "抢点型前锋"], PRESSING_STRIKER: ["Pressing striker", "压迫型前锋"], SECOND_STRIKER: ["Second striker", "影锋"], TARGET_MAN: ["Target man", "支点型前锋"],
  BALL_PLAYING_GK: ["Ball-playing GK", "出球型门将"], BOX_DEFENDER_GK: ["Box-defender GK", "禁区控制型门将"], SHOT_STOPPER_GK: ["Shot-stopper GK", "扑救型门将"], SWEEPER_GK: ["Sweeper GK", "清道夫型门将"],
};
const PROF_KO = {
  AERIALLY_DOMINANT_CB: "공중전형 센터백", AGGRESSIVE_CB: "공격적 센터백", BALL_PLAYING_CB: "빌드업형 센터백", STRATEGIC_CB: "전략형 센터백",
  CLASSIC_BACK_4_RB: "전통형 라이트백", CLASSIC_BACK_4_LB: "전통형 레프트백", CREATIVE_RB: "창조형 라이트백", CREATIVE_LB: "창조형 레프트백",
  RIGHT_WINGBACK: "라이트 윙백", LEFT_WINGBACK: "레프트 윙백",
  ANCHORMAN: "앵커", BALL_WINNING_MIDFIELDER: "볼 위닝 미드필더", BOX_TO_BOX_MIDFIELDER: "박스 투 박스 미드필더", DEEP_LYING_PLAYMAKER: "딥라잉 플레이메이커", CENTRAL_CREATOR: "중앙 창조형 미드필더",
  CLASSIC_RIGHT_WINGER: "전통형 라이트 윙어", CLASSIC_LEFT_WINGER: "전통형 레프트 윙어", DEEP_RUNNING_RIGHT_WINGER: "침투형 라이트 윙어", DEEP_RUNNING_LEFT_WINGER: "침투형 레프트 윙어",
  DEFENSIVE_RIGHT_WINGER: "수비형 라이트 윙어", DEFENSIVE_LEFT_WINGER: "수비형 레프트 윙어", DEEP_LYING_STRIKER: "처진 스트라이커",
  COMPLETE_FORWARD: "컴플리트 포워드", DEEP_RUNNING_STRIKER: "침투형 스트라이커", POACHER: "포처", PRESSING_STRIKER: "압박형 스트라이커", SECOND_STRIKER: "세컨드 스트라이커", TARGET_MAN: "타깃맨",
  BALL_PLAYING_GK: "빌드업형 GK", BOX_DEFENDER_GK: "박스 장악형 GK", SHOT_STOPPER_GK: "선방형 GK", SWEEPER_GK: "스위퍼형 GK",
};
const profC = [ZHL ? "最吻合的 Impect 角色画像" : "Best-fit Impect profile", r => r.prof ? r.prof.map(p => (KOL ? PROF_KO[p[0]] : PROF[p[0]][ZHL ? 1 : 0])).join(" / ") + ` <b>${r.prof[0][1]}%</b>` : "–", "text-align:left;font-size:14px;white-space:nowrap;color:#3f3f46"];
const fmPos = [ZHL ? "该位置折合场次" : "Full matches in role", r => f1(r.share)];
const posNote = ZHL ? "位置列为该球员在该队样本比赛中全部位置的出场分布；折合场次为该位置（组）的出场。评分及每 90 分钟数据为该位置（组）数据；进球与助攻为该队样本场次内合计。" : "Positions list all of the player's minutes at that club in its sample matches; full matches count the role (group) only. Scores and per-90 values are for the role (group); goals and assists are totals over that club's sample matches.";
plPage("CB", [posC, fmPos, [U.score, sc, bold], [U.off, so], [U.def, sd], pacc, aer, byp, bwin, profC], posNote);
plPage("FB", [posC, fmPos, [U.score, sc, bold], [U.off, so], [U.def, sd], byp, xa90, bwin, press, profC], posNote);
plPage("CM", [posC, fmPos, [U.score, sc, bold], [U.off, so], [U.def, sd], pacc, byp, bwin, press, profC], posNote);
plPage("OM", [posC, fmPos, [U.score, sc, bold], [U.off, so], [U.def, sd], xg90, xa90, recv, gt, at, profC], posNote);
plPage("ST", [posC, fmPos, [U.score, sc, bold], [U.off, so], [U.def, sd], xg90, shots, recv, aer, gt, at, profC], posNote);
plPage("GK", [fmC, [ZHL ? "扑救贡献" + per : "Goals prevented" + per, r => m2(r.GK_PREVENTED_GOALS_TOTAL_POSTSHOT_XG), bold], [ZHL ? "失球" + per : "Conceded" + per, r => f2(r.CONCEDED_GOALS)], [ZHL ? "射正后 xG" + per : "Post-shot xG faced" + per, r => f2(r.CONCEDED_POSTSHOT_XG)], [ZHL ? "高空球接/击出率" : "High balls caught/punched", r => pc(r.GK_CAUGHT_AND_PUNCHED_HIGH_BALLS_PERCENT)], [ZHL ? "长传成功率" : "Successful launches", r => pc(r.GK_SUCCESSFUL_LAUNCHES_PERCENT)], [ZHL ? "传球成功率" : "Pass acc.", r => pc(r.RATIO_PASSING_ACCURACY)], [U.score, sc], profC], ZHL ? "长传指 35 米以上的运动战传球（不含球门球）。" : "Launches are open-play passes over 35 m (goal kicks excluded).");

// ===== appendix
function listPage(key, extra, split, tight, small) {
  const it = P[key].items; const half = split || Math.ceil(it.length / 2);
  const hs = small ? 20 : 22, bs = small ? (ZHL ? 18 : 17.5) : 19.5, lh = small ? 27 : tight ? 30 : 31, mb = small ? 14 : tight ? 18 : 26;
  const col = (arr, x) => card(x, 0, 890, 804, `<div style="padding:${tight ? 22 : 26}px 34px">${arr.map(r => `<div style="margin-bottom:${mb}px"><div style="font-size:${hs}px;font-weight:600;color:#065f46">${r[0]}</div><div style="font-size:${bs}px;line-height:${lh}px;margin-top:${small ? 4 : 6}px">${r[1]}</div></div>`).join("")}${x && extra ? extra : ""}</div>`);
  page(key, col(it.slice(0, half), 0) + col(it.slice(half), 910));
}
listPage("method", "", 0, true, !ZHL);
listPage("notes", `<div style="margin-top:4px;padding:14px 20px;background:#ecfdf5;border-radius:10px;font-size:17.5px;line-height:27px">${ZHL ? `数据核对：报告生成时自动执行 ${LD.n_checks} 项一致性检查（赛程 ${LD.nsched} 场与样本 ${LD.nm} 场的对应、由样本赛果重算各队胜平负与进失球、进球时段合计、红牌与事件列表、球员进球与球队合计、出场门槛、对手档位下的积分/进球/xG 合计、接球区域逐场合计等），全部通过。` : `Data checks: ${LD.n_checks} consistency checks run when the report is built (the ${LD.nsched} fixtures against the ${LD.nm} sample matches, each club's results and goals recomputed from the sample, goal-timing totals, red cards against the event list, player goals against club totals, the minutes floor, points/goals/xG by opponent band, receiving zones match by match, and more); all passed.`}</div>`, 5, true);

// style-of-play definitions (appendix)
(function () {
  const sd = P.styledef, mk = { i: "▼", o: "◆", "": "" };
  const gap = 14, top = 112, h = Math.floor((804 - top - 2 * gap) / 3);
  let b = card(0, 0, 1800, 96, `<div style="padding:12px 22px;font-size:16px;line-height:24px">${sd.method}</div>`, "background:#ecfdf5");
  sd.styles.forEach((st, i) => {
    const x = (i % 2) * 910, y = top + Math.floor(i / 2) * (h + gap);
    b += card(x, y, 890, h, `<div class="colbar" style="background:#10b981"></div><div style="display:flex;height:100%">
      <div style="width:330px;padding:12px 16px 0 26px"><div style="font-size:21px;font-weight:600;color:#065f46">${st[0]}</div><div style="font-size:15.5px;line-height:22px;margin-top:6px">${st[1]}</div></div>
      <div style="flex:1;padding:10px 18px 0 0"><div style="font-size:13px;color:#6b7280;margin-bottom:2px">${KOL ? `지표 ${st[2].length}개` : ZHL ? `${st[2].length} 项指标` : `${st[2].length} factors`}</div>${st[2].map(f => `<div style="font-size:15px;line-height:20px;white-space:nowrap">• ${f[0]}${f[1] ? ` <b style="color:#b45309">${mk[f[1]]}</b>` : ""}</div>`).join("")}</div></div>`);
  });
  page("styledef", b);
  listPage("metricdef", "", 0, true, !ZHL);
})();

// ===== render
(function () {
  const total = pages.length; let html = "";
  const got = pages.filter(p => p.key).map(p => p.key);
  if (got.join() !== T.order.join()) throw new Error("page order differs from T.order: " + got.join());
  pages.forEach((p, i) => { const n = i + 1;
    if (p.cover) html += p.html(n, total);
    else html += `<section class="page"><div class="hdr"><div class="logo">${logo(187)}</div><div class="crumb">${T.rep} &nbsp;•&nbsp; ${p.crumb}</div></div><h1 class="ptitle">${p.title}</h1><p class="psub">${p.sub}</p><div class="body">${p.body}</div><div class="ftr"><span>${T.foot}</span><span>${n} / ${total}</span></div></section>`;
  });
  document.getElementById("root").innerHTML = html;
  if (LD.checks_failed.length) document.body.insertAdjacentHTML("afterbegin", `<div style="background:red;color:#fff;font-size:40px">DATA CHECKS FAILED</div>`);
})();
