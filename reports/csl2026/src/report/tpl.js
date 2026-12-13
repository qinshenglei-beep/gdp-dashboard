// Season-report page template. Needs: LOGO (logo.js), TD (league data + team override), EV, PD, CFG, LABELS, LANG, T (texts).
(function(){
const L = LABELS[LANG], SQ = CFG.SQ;
if(window.T && T.labels) Object.assign(L, T.labels);
const fnameZ = f => true ? f.replace(" (diamond)","（菱形）").replace(" diamond"," 菱形").replace(" (flat)","（平行）").replace(" flat"," 平行").replace("Other","其他") : f;
const fname = f => LANG==="zh" ? fnameZ(f) : LANG==="ko" ? f.replace(" (diamond)"," (다이아몬드)").replace(" diamond"," 다이아몬드").replace(" (flat)"," (플랫)").replace(" flat"," 플랫").replace("Other","기타") : f;
const logo=(w)=>LOGO.replace('width="W"',`width="${w}"`).replace('height="H"',`height="${Math.round(w*30/176)}"`);
const ZH={1881:"上海海港",1882:"北京国安",1884:"山东泰山",1885:"河南队",1889:"天津津门虎",1890:"上海申花",2938:"浙江队",3513:"成都蓉城",3514:"武汉三镇",5056:"青岛海牛",6278:"青岛西海岸",6279:"深圳新鹏城",10046:"云南玉昆",10047:"大连英博",15234:"辽宁铁人",15235:"重庆铜梁龙"};
const ZS={1881:"海港",1882:"国安",1884:"泰山",1885:"河南",1889:"天津",1890:"申花",2938:"浙江",3513:"成都",3514:"武汉",5056:"海牛",6278:"西海岸",6279:"深圳",10046:"云南",10047:"大连",15234:"辽宁",15235:"重庆"};
const KO={1881:"상하이 하이강",1882:"베이징 궈안",1884:"산둥 타이산",1885:"허난",1889:"톈진 진먼후",1890:"상하이 선화",2938:"저장",3513:"청두 룽청",3514:"우한 싼전",5056:"칭다오 하이뉴",6278:"칭다오 시하이안",6279:"선전 신펑청",10046:"윈난 위쿤",10047:"다롄 잉보",15234:"랴오닝 톄런",15235:"충칭 퉁량룽"};
const KS={1881:"하이강",1882:"궈안",1884:"타이산",1885:"허난",1889:"톈진",1890:"선화",2938:"저장",3513:"청두",3514:"우한",5056:"하이뉴",6278:"시하이안",6279:"선전",10046:"윈난",10047:"다롄",15234:"랴오닝",15235:"충칭"};
const teamName=id=> LANG==="zh"? ZH[id] : LANG==="ko"? KO[id] : TD.table.find(r=>r[0]==id)[1];
const teamShort=id=> LANG==="zh"? ZS[id] : LANG==="ko"? KS[id] : TD.short[id];
function crestUrl(id){ if(id==2938) return "https://s3.eu-central-1.amazonaws.com/impect-images/custom/squad/m/2938_m_1760431216.png"; return `https://s3.eu-central-1.amazonaws.com/impect-images/v3/squad/m/${TD.crest[id]}.png`; }
function crest(id,s){ return `<img class="crest" src="${crestUrl(id)}" width="${s}" height="${s}" alt="">`; }
function crestSvg(id,x,y,s){ return `<image href="${crestUrl(id)}" x="${x-s/2}" y="${y-s/2}" width="${s}" height="${s}" preserveAspectRatio="xMidYMid meet"/>`; }
const f1=v=>v.toFixed(1), f2=v=>v.toFixed(2), f0=v=>Math.round(v).toString(), pc=v=>Math.round(v*100)+"%";
const MI={}; TD.mcols.forEach((c,i)=>MI[c]=i);
function ranking(c){ const inv=TD.inverted.includes(c); return TD.m.map(r=>[r[0],r[MI[c]]]).sort((a,b)=>inv? a[1]-b[1] : b[1]-a[1]).map((r,i,arr)=>{ let rk=1; arr.forEach(o=>{ if(inv? o[1]<r[1]-1e-9 : o[1]>r[1]+1e-9) rk++; }); return [rk,r[0],r[1]]; }); }
function hex(h){h=h.replace('#','');return [parseInt(h.substr(0,2),16),parseInt(h.substr(2,2),16),parseInt(h.substr(4,2),16)];}
function mix(a,b,t){const A=hex(a),B=hex(b);return `rgb(${A.map((v,i)=>Math.round(v+(B[i]-v)*t)).join(',')})`;}
function ramp(stops,t){t=Math.max(0,Math.min(1,t));const n=stops.length-1;const i=Math.min(n-1,Math.floor(t*n));return mix(stops[i],stops[i+1],t*n-i);}
const GREEN=["#ecfdf5","#a7f3d0","#34d399","#059669","#047857"], RED=["#fef2f2","#fecaca","#f87171","#dc2626","#b91c1c"];
const PHC={P:"#dc348e",T:"#f77d28",B:"#9089f7",S:"#00c0c7"}, PHN=L.phases;

let pages=[];
const P=T.pages;
T.sections[5][2].push([L.appendix.title,26]);
function page(p,body){ pages.push({type:"content",crumb:p.crumb,title:p.title,sub:p.sub,body}); }
function divider(i){ const s=T.sections[i]; pages.push({type:"div",num:s[0],title:s[1],items:s[2]}); }
function render(){
  const total=pages.length; let html="";
  pages.forEach((p,i)=>{ const n=i+1;
    if(p.type==="cover") html+=p.html(n,total);
    else if(p.type==="div") html+=`<section class="page dark"><div class="dlogo">${logo(234)}</div><div class="dcrumb">${T.rep}</div><div class="divnum">${p.num}</div><h1 class="divtitle">${p.title}</h1><div class="divsec">${L.secOf(parseInt(p.num))}</div><div class="divrule"></div><div class="divlist">${p.items.map(it=>`<div><span>${it[0]}</span><span>${it[1]}</span></div>`).join("")}</div><div class="dpage">${n} / ${total}</div></section>`;
    else html+=`<section class="page"><div class="hdr"><div class="logo">${logo(187)}</div><div class="crumb">${T.rep} &nbsp;•&nbsp; ${p.crumb}</div></div><h1 class="ptitle">${p.title}</h1><p class="psub">${p.sub}</p><div class="body">${p.body}</div><div class="ftr"><span>${T.foot}</span><span>${n} / ${total}</span></div></section>`;
  });
  document.getElementById("root").innerHTML=html;
}
function card(x,y,w,h,inner,cls=""){ return `<div class="card ${cls}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px">${inner}</div>`; }
function ins(x,w,it,h=166){ return `<div class="ins" style="left:${x}px;width:${w}px;height:${h}px"><div class="t">${it[1]}</div><p>${it[2]}</p></div>`; }
const ins3=(arr,h)=>ins(0,580,arr[0],h)+ins(600,580,arr[1],h)+ins(1200,600,arr[2],h);

const res=TD.matches.map(r=>({id:r[0],date:r[1],home:r[3],opp:r[4],gf:r[5],ga:r[6],xg:r[7],xga:r[8]}));
res.forEach(r=>r.R=r.gf>r.ga?"W":r.gf==r.ga?"D":"L");
function agg(a){const W=a.filter(r=>r.R=="W").length,D=a.filter(r=>r.R=="D").length,L2=a.length-W-D;return {n:a.length,W,D,L:L2,pts:3*W+D,gf:a.reduce((s,r)=>s+r.gf,0),ga:a.reduce((s,r)=>s+r.ga,0),xg:a.reduce((s,r)=>s+r.xg,0)/a.length,xga:a.reduce((s,r)=>s+r.xga,0)/a.length};}
const SPLIT=CFG.splitAt, A1=agg(res.slice(...CFG.boxes[0])), A2=agg(res.slice(...CFG.boxes[1]));

// ===== cover
pages.push({type:"cover",html:()=>`<section class="page dark">
<div style="position:absolute;left:80px;top:68px">${logo(258)}</div>
<div style="position:absolute;right:70px;top:60px;width:130px;height:130px;background:#fff;border-radius:6px;display:flex;align-items:center;justify-content:center;font-weight:700;color:#27272a;font-size:${LANG==="zh"?30:LANG==="ko"?24:22}px;text-align:center;line-height:${LANG==="zh"?38:LANG==="ko"?30:26}px">${T.badge}</div>
<div style="position:absolute;left:80px;top:180px;font-size:31px;color:#a1a1aa">${T.coverKicker}</div>
<div style="position:absolute;left:80px;top:250px;width:200px;height:200px;background:#fff;border-radius:6px;display:flex;align-items:center;justify-content:center">${crest(SQ,176)}</div>
<div style="position:absolute;left:322px;top:258px;font-size:${LANG==="zh"?100:96}px;font-weight:700;line-height:118px">${T.name}</div>
<div style="position:absolute;left:322px;top:378px;font-size:27px;color:#e4e4e7">${T.coverSub}</div>
<div style="position:absolute;left:322px;top:432px;display:flex;gap:14px;font-size:21px;font-weight:500">${T.coverPills.map((p,i)=>`<span style="background:${i?'#3f3f46':'#065f46'};color:#fff;border-radius:999px;padding:6px 16px">${p}</span>`).join("")}</div>
${T.tiles.map((c,i)=>`<div style="position:absolute;left:${80+i*430}px;top:560px;width:410px;height:180px;background:#3f3f46;border-radius:10px;padding:30px 26px"><div style="font-size:21px;color:#d4d4d8">${c[0]}</div><div style="font-size:54px;font-weight:700;margin-top:12px;line-height:64px;height:64px;font-family:'Bai Jamjuree','Noto Sans SC',sans-serif">${c[1]}</div><div style="font-size:20px;color:#6ee7b7;margin-top:10px">${c[2]}</div></div>`).join("")}
<div style="position:absolute;left:80px;top:800px;width:1760px;font-size:25px;line-height:48px;color:#e4e4e7">${T.coverBody}</div>
<div style="position:absolute;left:80px;bottom:40px;font-size:17px;color:#a1a1aa">${T.coverFoot}</div></section>`});

// ===== contents
page({crumb:L.contents,title:L.contents,sub:L.contentsSub}, T.sections.map((s,i)=>{const x=(i%3)*610,y=Math.floor(i/3)*410;return card(x,y,590,390,`<div class="colbar" style="background:#10b981"></div><div style="padding:30px 34px 0 32px"><div style="display:flex;align-items:baseline;gap:22px"><span style="color:#047857;font-weight:600;font-size:22px">${s[0]}</span><span style="font-size:31px;font-weight:600;color:#18181b">${s[1]}</span></div><div style="margin-top:30px;margin-left:48px">${s[2].map(it=>`<div style="display:flex;justify-content:space-between;font-size:22px;border-bottom:1px solid #e4e4e7;padding:9px 0">${it[0]}<span style="color:#52525b">${it[1]}</span></div>`).join("")}</div></div>`);}).join(""));

// ===== 01
divider(0);
const sumCol=(x,c)=>card(x,0,590,800,`<div class="colbar" style="background:#10b981"></div><div style="padding:30px 36px 0 32px"><h3 style="font-size:27px;margin-bottom:34px">${c[0]}</h3><ul class="bul">${c[2].map(t=>`<li>${t}</li>`).join("")}</ul></div>`);
page(P.summary, sumCol(0,P.summary.cols[0])+sumCol(610,P.summary.cols[1])+sumCol(1220,P.summary.cols[2]));

(function(){
  const W=1300,H=470,padL=50,padR=20,top=40,bot=40,n=res.length,bw=(W-padL-padR)/n,y0=top+(H-top-bot)/2,sc=(H-top-bot)/2/2.5;
  const mx=Math.max(...res.map(r=>Math.abs(r.xg-r.xga))); const CAP=mx>2.6?3:2.5; const scl=(H-top-bot)/2/CAP;
  let s=`<svg width="${W}" height="${H}">`;
  for(let v=-Math.floor(CAP);v<=Math.floor(CAP);v++){const y=y0-v*scl; s+=`<line x1="${padL}" x2="${W-padR}" y1="${y}" y2="${y}" stroke="#f4f4f5"/><text x="${padL-12}" y="${y+5}" text-anchor="end" font-size="14" fill="#71717a">${v}</text>`;}
  s+=`<line x1="${padL}" x2="${W-padR}" y1="${y0}" y2="${y0}" stroke="#d4d4d8"/>`;
  s+=`<line x1="${padL+bw*SPLIT}" x2="${padL+bw*SPLIT}" y1="${top-10}" y2="${H-bot+10}" stroke="#a1a1aa" stroke-dasharray="5 5"/>`;
  let labs=''; res.forEach((r,i)=>{const d=r.xg-r.xga,x=padL+i*bw+bw*0.18,w=bw*0.64,cut=Math.abs(d)>CAP-0.15,h=Math.min(Math.abs(d),CAP-0.15)*scl,y=d>=0?y0-h:y0; s+=`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${d>=0?'#22c55e':'#ef4444'}" rx="2"/>`+crestSvg(r.opp,x+w/2,d>=0?y-18:y+h+18,26); if(cut) labs+=`<text x="${x+w+3}" y="${d>=0?y+14:y+h-4}" font-size="14" font-weight="700" fill="#065f46" paint-order="stroke" stroke="#fff" stroke-width="4">${d>0?'+':''}${d.toFixed(1)}</text>`;}); s+=labs;
  s+=`</svg>`;
  const cells=`<div style="display:flex;gap:4px;margin-left:${padL}px;width:${W-padL-padR}px">`+res.map(r=>{const bg=r.R=="W"?"#f7fee7":r.R=="D"?"#f4f4f5":"#fef2f2",fg=r.R=="W"?"#4d7c0f":r.R=="D"?"#3f3f46":"#b91c1c";return `<div style="flex:1;background:${bg};border-radius:5px;text-align:center;padding:6px 0"><div style="font-weight:700;color:${fg};font-size:17px">${L.R[r.R]}</div><div style="font-weight:600;font-size:14.5px">${r.gf}–${r.ga}</div><div style="font-size:11.5px;color:#71717a;white-space:nowrap">${teamShort(r.opp)}</div><div style="font-size:11px;color:#a1a1aa">${r.home?L.home:L.away}</div></div>`;}).join("")+`</div>`;
  const left=card(0,0,1340,800,`<div class="pad" style="padding-bottom:0;display:flex;justify-content:space-between;align-items:baseline"><h3>${L.xgDiffTitle}</h3><span style="font-size:16px;color:#52525b">${P.results.splitL} &nbsp;┆&nbsp; ${P.results.splitR}</span></div><div style="margin-left:10px">${s}</div>${cells}<div class="note" style="padding:20px 32px 0;font-size:19px;line-height:32px">${P.results.note}</div>`);
  const rows=TD.table.map((r,i)=>`<tr class="${r[0]==SQ?'hl':''}" style="${r[0]==SQ?'outline:2px solid #10b981':''}"><td style="color:#71717a;width:34px;padding:5px 6px">${i+1}.</td><td style="padding:5px 6px">${crest(r[0],24)}</td><td style="padding:5px 6px;font-size:${LANG==="zh"?18:17}px;font-weight:${r[0]==SQ?600:400}">${teamName(r[0])}</td><td class="n" style="padding:5px 6px;font-size:16px;color:#71717a">${r[4]-r[5]>0?"+":""}${r[4]-r[5]}</td><td class="n" style="padding:5px 10px;font-weight:600;font-size:18px">${r[3]}</td></tr>`).join("");
  const right=card(1360,0,440,800,`<div style="padding:24px 22px 0"><h3>${L.finalTable}</h3><table class="tbl" style="margin-top:12px"><tr><th></th><th></th><th style="font-size:14px">${L.club}</th><th class="n" style="font-size:14px">${L.gd}</th><th class="n" style="font-size:14px">${L.ptsH}</th></tr>${rows}</table><div class="cap" style="margin-top:10px;line-height:20px">${P.results.tableNote}</div></div>`);
  page(P.results,left+right);
})();

(function(){
  const W=1100,H=430,pl=56,pr=20,pt=30,pb=50,n=res.length;
  const roll=k=>res.map((r,i)=>{const a=res.slice(Math.max(0,i-4),i+1);return a.reduce((s,x)=>s+x[k],0)/a.length;});
  const RF=roll("xg"),RA=roll("xga"),top=Math.max(2.6,Math.ceil(Math.max(...RF,...RA)*2)/2); const sx=i=>pl+i*(W-pl-pr)/(n-1), sy=v=>pt+(H-pt-pb)*(1-v/top);
  let s=`<svg width="${W}" height="${H}">`;
  for(let v=0;v<=top+1e-9;v+=0.5) s+=`<line x1="${pl}" x2="${W-pr}" y1="${sy(v)}" y2="${sy(v)}" stroke="#f4f4f5"/><text x="${pl-10}" y="${sy(v)+5}" text-anchor="end" font-size="14" fill="#71717a">${v.toFixed(1)}</text>`;
  s+=`<rect x="${sx(SPLIT-0.5)}" y="${pt}" width="${sx(n-1)-sx(SPLIT-0.5)}" height="${H-pt-pb}" fill="#ecfdf5"/>`;
  const path=a=>a.map((v,i)=>`${i?"L":"M"}${sx(i)},${sy(v)}`).join("");
  s+=`<path d="${path(RA)}" fill="none" stroke="#3b82f6" stroke-width="3.5"/><path d="${path(RF)}" fill="none" stroke="#10b981" stroke-width="4"/>`;
  res.forEach((r,i)=>{ if(i%3==0||i==n-1) s+=`<text x="${sx(i)}" y="${H-pb+24}" text-anchor="middle" font-size="13" fill="#71717a">${parseInt(r.date.slice(5,7))}/${parseInt(r.date.slice(8))}</text>`;});
  s+=`<text x="${sx(1)}" y="${sy(Math.max(RF[1],RA[1]))-14}" text-anchor="middle" font-size="16" font-weight="600" fill="#047857">${L.xgFor}</text><text x="${sx(1)+14}" y="${sy(Math.min(RF[1],RA[1]))+42}" text-anchor="middle" font-size="16" font-weight="600" fill="#1d4ed8">${L.xgAgainst}</text><text x="${sx(SPLIT)+8}" y="${pt+20}" font-size="15" fill="#047857">${P.periods.shade}</text></svg>`;
  const chart=card(0,0,1160,500,`<div class="pad" style="padding-bottom:6px"><h3>${L.rollTitle}</h3></div><div style="margin-left:20px">${s}</div>`);
  const fm=(a,b)=>`<div style="display:flex;justify-content:space-between;font-size:20px;padding:8px 0;border-bottom:1px solid #f4f4f5"><span style="color:#52525b">${a}</span><b style="white-space:nowrap">${b}</b></div>`;
  const box=(x,t,A,extra,hl)=>card(x,0,300,500,`<div style="padding:24px 26px;${hl?'background:#ecfdf5;height:100%':''}"><h3>${t}</h3><div style="font-size:60px;font-weight:700;margin:14px 0 2px;color:${hl?'#065f46':'#18181b'}">${A.pts} ${L.pts}</div><div class="cap" style="font-size:17px;margin-bottom:12px">${L.rec(A)} &nbsp;•&nbsp; ${L.perMatch(f2(A.pts/A.n))}</div>${fm(L.goalsGA,`${A.gf} – ${A.ga}`)}${fm(L.xgPM,f2(A.xg))}${fm(L.xgaPM,f2(A.xga))}${fm(L.xgDiff,(A.xg-A.xga>=0?"+":"")+f2(A.xg-A.xga))}${fm(extra[0],extra[1])}</div>`);
  const topRow=chart+box(1180,P.periods.boxTitles[0],A1,P.periods.extra[0],false)+box(1500,P.periods.boxTitles[1],A2,P.periods.extra[1],true);
  page(P.periods, topRow+`<div style="position:absolute;left:0;right:0;top:524px;height:256px">${ins3(P.periods.ins,256)}</div>`);
})();

// ===== 02
divider(1);
function rankCols(cols){
  const cw=270; let h=`<div style="position:absolute;left:${(1800-cols.length*cw-(cols.length-1)*14)/2}px;top:24px;display:flex;gap:14px">`;
  cols.forEach(c=>{ const R=ranking(c[0]); const fmt=c[2]=="pct"?(v=>Math.round(v*100)):c[2]==1?f1:f2;
    h+=`<div style="width:${cw}px"><div style="text-align:center;font-weight:600;font-size:17px;color:#18181b;height:28px">${c[1]}</div>`+R.map(r=>`<div style="display:flex;align-items:center;height:33px;border-top:1px solid #f4f4f5;padding:0 18px;${r[1]==SQ?'background:#ecfdf5;outline:2px solid #10b981;border-radius:4px;':''}"><span style="width:38px;text-align:right;color:#a1a1aa;font-size:14px">${r[0]}.</span><span style="width:40px;text-align:center">${crest(r[1],22)}</span><span style="font-size:18px;font-weight:${r[1]==SQ?700:500};color:${r[1]==SQ?'#065f46':'#27272a'}">${fmt(r[2])}</span></div>`).join("")+`</div>`; });
  return h+`</div>`;
}
page(P.inpos, card(0,0,1800,600,rankCols(P.inpos.cols))+`<div style="position:absolute;left:0;right:0;top:620px;height:180px">${ins3(P.inpos.ins,180)}</div>`);
page(P.outpos, card(0,0,1800,600,rankCols(P.outpos.cols))+`<div style="position:absolute;left:0;right:0;top:620px;height:180px">${ins3(P.outpos.ins,180)}</div>`);

(function(){
  const S=TD.style.find(r=>r[0]==SQ).slice(1); const names=L.styles;
  const ranks=S.map((v,i)=>1+TD.style.filter(r=>r[i+1]>v+1e-9).length);
  const best=S.indexOf(Math.max(...S));
  const cx=380,cy=360,R=230; let s=`<svg width="760" height="700">`;
  [20,40,60,80,100].forEach(v=>s+=`<circle cx="${cx}" cy="${cy}" r="${R*v/100}" fill="none" stroke="${v==100?'#e4e4e7':'#f4f4f5'}" stroke-width="2"/>`);
  const order=[0,1,2,5,4,3];
  S.forEach((v,i)=>{const k=order.indexOf(i), r=R*v, p=(a,rr)=>[cx+rr*Math.sin(a),cy-rr*Math.cos(a)];
   const b0=k*Math.PI/3,b1=b0+Math.PI/3,P0=p(b0,r),P1=p(b1,r);
   const col=["#10b981","#34d399","#6ee7b7","#a7f3d0","#d1fae5","#ecfdf5"][Math.min(5,Math.floor((ranks[i]-1)/2.7))];
   s+=`<path d="M${cx},${cy} L${P0[0]},${P0[1]} A${r},${r} 0 0 1 ${P1[0]},${P1[1]} Z" fill="${col}" stroke="#fff" stroke-width="2"/>`;
   const m=(b0+b1)/2, Lp=p(m,r+34), Tp=p(m,R+66);
   s+=`<rect x="${Lp[0]-28}" y="${Lp[1]-18}" width="56" height="36" rx="18" fill="#059669"/><text x="${Lp[0]}" y="${Lp[1]+7}" text-anchor="middle" font-size="20" font-weight="700" fill="#fff">${Math.round(v*100)}</text>`;
   const parts=(LANG==="zh"||LANG==="ko")?[names[i]]:(names[i].split(" ").length>2?[names[i].split(" ").slice(0,2).join(" "),names[i].split(" ").slice(2).join(" ")]:names[i].split(" ").length==2?names[i].split(" "):[names[i]]);
   parts.forEach((ln,j)=>s+=`<text x="${Tp[0]}" y="${Tp[1]+j*24-((parts.length-1)*12)+6}" text-anchor="middle" font-size="21" fill="${i==best?'#047857':'#27272a'}" font-weight="${i==best?600:400}">${ln}</text>`);
   s+=`<text x="${Tp[0]}" y="${Tp[1]+parts.length*24-((parts.length-1)*12)+4}" text-anchor="middle" font-size="15" fill="#71717a">${L.rankOf(ranks[i])}</text>`;
  });
  s+=`</svg>`;
  const left=card(0,0,800,800,`<div class="pad" style="padding-bottom:0"><h3>${L.styleTitle}</h3></div><div style="margin-top:-6px;margin-left:14px">${s}</div>`);
  const F=CFG.formations, mxF=Math.max(...F.map(f=>f[1]));
  const bars=F.map(f=>`<div style="display:flex;align-items:center;height:${F.length>4?46:56}px"><span style="width:200px;font-size:22px;font-weight:600">${fname(f[0])}</span><div style="flex:1;height:30px;background:#f4f4f5;border-radius:3px"><div style="width:${f[1]/mxF*100}%;height:100%;background:${f[2]?'#6ee7b7':'#10b981'};border-radius:3px"></div></div><span style="width:50px;text-align:right;font-size:22px;font-weight:600">${f[1]}</span></div>`).join("");
  const r1=card(820,0,980,390,`<div class="pad"><h3>${L.formTitle}</h3><div style="margin-top:18px">${bars}</div><div class="cap" style="margin-top:8px;font-size:16px">${P.style.formNote}</div></div>`);
  const r2=card(820,410,980,390,`<div class="pad"><h3>${L.whatMeans}</h3><div class="note" style="margin-top:14px;font-size:20px;line-height:36px">${P.style.meaning}</div></div>`);
  page(P.style,left+r1+r2);
})();

// ===== 03
divider(2);
function zoneDiagram(v,stops,mx,sc=1,W=440,H=540){
  const c=k=>ramp(stops,(v[k]||0)/mx), tc=k=>(v[k]||0)/mx>0.62?'#ffffff':'#18181b', tc2=k=>(v[k]||0)/mx>0.62?'#f4f4f5':'#27272a';
  const st=`stroke="#52525b" stroke-width="1.3"`;
  const lab=(x,y,k)=>`<text x="${x}" y="${y}" text-anchor="middle" font-size="17" font-weight="700" fill="${tc(k)}">${f1(v[k])}</text>`+L.zones[k].split("|").map((t,i)=>`<text x="${x}" y="${y+19+i*16}" text-anchor="middle" font-size="13.5" fill="${tc2(k)}">${t}</text>`).join("");
  const wL=90,wR=W-90,yT=170,yB=400;
  let s=`<svg width="${W*sc}" height="${H*sc}" viewBox="0 0 ${W} ${H}">`;
  s+=`<rect x="0" y="0" width="${W/2}" height="${yT+20}" fill="${c('IBWL')}" ${st}/><rect x="${W/2}" y="0" width="${W/2}" height="${yT+20}" fill="${c('IBWR')}" ${st}/><path d="M${W/2-150},0 A150,150 0 0 0 ${W/2+150},0 Z" fill="${c('IB')}" ${st}/>`;
  s+=`<rect x="0" y="${yT}" width="${wL}" height="${yB-yT}" fill="${c('WL')}" ${st}/><rect x="${wR}" y="${yT}" width="${W-wR}" height="${yB-yT}" fill="${c('WR')}" ${st}/>`;
  s+=`<rect x="0" y="${yB}" width="${wL}" height="${H-yB}" fill="${c('FBL')}" ${st}/><rect x="${wL}" y="${yB}" width="${wR-wL}" height="${H-yB}" fill="${c('CB')}" ${st}/><rect x="${wR}" y="${yB}" width="${W-wR}" height="${H-yB}" fill="${c('FBR')}" ${st}/>`;
  const band=(y0,y1,k,arch)=>`<path d="M${wL},${y0} ${arch?`L${W/2},${y0-44} L${wR},${y0}`:`Q${W/2},${y0+38} ${wR},${y0}`} L${wR},${y1} Q${W/2},${y1+38} ${wL},${y1} Z" fill="${c(k)}" ${st}/>`;
  s+=band(326,yB-20,"DM")+band(248,326,"CM")+band(yT+6,248,"AM",true);
  s+=lab(W/2,42,"IB")+lab(46,88,"IBWL")+lab(W-46,88,"IBWR")+lab(46,270,"WL")+lab(W-46,270,"WR")+lab(W/2,205,"AM")+lab(W/2,286,"CM")+lab(W/2,366,"DM")+lab(46,460,"FBL")+lab(W/2,470,"CB")+lab(W-46,460,"FBR");
  return s+`</svg>`;
}
function pitchH(W,H,arrows,col){
  const sx=W/105, sy=H/68, X=x=>(x+52.5)*sx, Y=y=>(34-y)*sy, ln=`stroke="#d4d4d8" stroke-width="1.5" fill="none"`;
  let s=`<svg width="${W}" height="${H+40}"><defs>${Object.entries(PHC).map(([k,c])=>`<marker id="ar${k}${col}" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="${c}"/></marker>`).join("")}</defs>`;
  s+=`<rect x="0" y="0" width="${W}" height="${H}" ${ln}/><line x1="${W/2}" y1="0" x2="${W/2}" y2="${H}" stroke="#d4d4d8" stroke-width="1.5"/><circle cx="${W/2}" cy="${H/2}" r="${9.15*sx}" ${ln}/>`;
  [[0,1],[W,-1]].forEach(([x0,d])=>{s+=`<rect x="${d>0?x0:x0-16.5*sx}" y="${Y(20.16)}" width="${16.5*sx}" height="${40.32*sy}" ${ln}/><rect x="${d>0?x0:x0-5.5*sx}" y="${Y(9.16)}" width="${5.5*sx}" height="${18.32*sy}" ${ln}/>`;});
  arrows.forEach(a=>{const c=PHC[a[4]]||"#999";s+=`<line x1="${X(a[0])}" y1="${Y(a[1])}" x2="${X(a[2])}" y2="${Y(a[3])}" stroke="${c}" stroke-width="2.4" stroke-opacity=".8" ${a[5]?'stroke-dasharray="6 4"':''} marker-end="url(#ar${a[4]}${col})"/>`;});
  return s+`<text x="${W/2}" y="${H+28}" text-anchor="middle" font-size="15" fill="#71717a">${L.attackDir}</text></svg>`;
}
const legendPh=`<div style="display:flex;gap:26px;font-size:16px;color:#52525b;margin-left:40px">${Object.keys(PHC).map(k=>`<span><span style="display:inline-block;width:14px;height:14px;border-radius:50%;background:${PHC[k]};margin-right:8px;vertical-align:-1px"></span>${PHN[k]}</span>`).join("")}<span>${L.dribble}</span></div>`;
const Z=EV.zones;
page(P.prog, card(0,0,560,600,`<div class="pad" style="padding-bottom:14px"><h3>${L.bypTitle}</h3></div><div style="margin-left:90px">${zoneDiagram(Z.byp_own,GREEN,72,0.86)}</div>`)+card(580,0,1220,600,`<div class="pad" style="padding-bottom:16px"><h3>${L.lbTitle}</h3></div><div style="margin-left:130px">${pitchH(940,430,EV.lb_own,"o")}</div>${legendPh}`)+`<div style="position:absolute;left:0;right:0;top:620px;height:180px">${ins3(P.prog.ins,180)}</div>`);
page(P.through, card(0,0,560,600,`<div class="pad" style="padding-bottom:14px"><h3>${L.bypOppTitle}</h3></div><div style="margin-left:90px">${zoneDiagram(Z.byp_opp,RED,72,0.86)}</div>`)+card(580,0,1220,600,`<div class="pad" style="padding-bottom:16px"><h3>${L.lbOppTitle}</h3></div><div style="margin-left:130px">${pitchH(940,430,EV.lb_opp,"x")}</div>${legendPh}`)+`<div style="position:absolute;left:0;right:0;top:620px;height:180px">${ins3(P.through.ins,180)}</div>`);
page(P.trans, card(0,0,580,800,`<div class="pad" style="padding-bottom:10px"><h3>${L.winTitle}</h3></div><div style="margin-left:70px">${zoneDiagram(Z.win_own,GREEN,45)}</div><div class="note" style="padding:14px 30px;font-size:19px;line-height:32px">${P.trans.winNote}</div>`)+card(600,0,580,800,`<div class="pad" style="padding-bottom:10px"><h3>${L.lossTitle}</h3></div><div style="margin-left:70px">${zoneDiagram(Z.loss_own,RED,45)}</div><div class="note" style="padding:14px 30px;font-size:19px;line-height:32px">${P.trans.lossNote}</div>`)+card(1200,0,600,800,`<div class="pad"><h3 style="margin-bottom:22px">${L.implications}</h3>${P.trans.impl.map(t=>`<div style="font-size:23px;font-weight:600;color:#047857;margin-top:20px">${t[0]}</div><div class="note" style="font-size:19.5px;line-height:33px;margin-top:6px">${t[1]}</div>`).join("")}</div>`));

(function(){
  function halfV(shots,W,H){
    const s=W/68, X=y=>(34-y)*s, Y=x=>(52.5-x)*s, ln=`stroke="#d4d4d8" stroke-width="1.5" fill="none"`;
    let o=`<svg width="${W}" height="${H}" style="overflow:hidden"><rect x="0" y="0" width="${W}" height="${H+20}" ${ln}/><rect x="${X(20.16)}" y="0" width="${40.32*s}" height="${16.5*s}" ${ln}/><rect x="${X(9.16)}" y="0" width="${18.32*s}" height="${5.5*s}" ${ln}/><rect x="${X(3.66)}" y="-6" width="${7.32*s}" height="6" fill="#a1a1aa"/><path d="M${X(7.3)},${16.5*s} A${9.15*s},${9.15*s} 0 0 0 ${X(-7.3)},${16.5*s}" ${ln}/><circle cx="${W/2}" cy="${52.5*s}" r="${9.15*s}" ${ln}/>`;
    shots.slice().sort((a,b)=>a[2]-b[2]).forEach(p=>{ if(p[0]<52.5-H/s) return; const r=2.5+Math.sqrt(p[2]/100)*11, c=PHC[p[4]]; o+= p[3]? `<circle cx="${X(p[1])}" cy="${Y(p[0])}" r="${r}" fill="${c}" stroke="#18181b" stroke-width="1.6"/>` : `<circle cx="${X(p[1])}" cy="${Y(p[0])}" r="${r}" fill="${c}" fill-opacity=".35" stroke="${c}" stroke-width="1.2"/>`;});
    return o+`</svg>`;
  }
  const stat=(a,b,c)=>`<div style="margin-bottom:14px"><div style="font-size:30px;font-weight:700;color:${c};line-height:36px">${a}</div><div class="cap" style="font-size:15px">${b}</div></div>`;
  const side=(S,c)=>stat(S.goals,L.stGoals,c)+stat(f2(S.xg),L.stXG,c)+stat(f2(S.psxg),L.stPS,c)+stat(S.shots,L.stShots,c)+stat(f2(S.xg/S.shots),L.stXGS,c);
  const leg=`<div style="font-size:15.5px;color:#52525b;display:flex;gap:22px">${Object.keys(PHC).map(k=>`<span><span style="display:inline-block;width:13px;height:13px;border-radius:50%;background:${PHC[k]};margin-right:7px;vertical-align:-1px"></span>${PHN[k]}</span>`).join("")}<span>${L.goalLeg}</span><span>${L.sizeLeg}</span></div>`;
  const c1=card(0,0,890,610,`<div class="pad" style="padding-bottom:8px"><h3>${L.shotsTitle(T.short,EV.sh_own_sum.shots)}</h3></div><div style="display:flex;padding:4px 26px;gap:30px"><div>${halfV(EV.sh_own,600,440)}</div><div style="width:170px">${side(EV.sh_own_sum,"#047857")}</div></div><div style="padding:12px 26px">${leg}</div>`);
  const c2=card(910,0,890,610,`<div class="pad" style="padding-bottom:8px"><h3>${L.shotsAgainst(EV.sh_opp_sum.shots)}</h3></div><div style="display:flex;padding:4px 26px;gap:30px"><div>${halfV(EV.sh_opp,600,440)}</div><div style="width:170px">${side(EV.sh_opp_sum,"#1d4ed8")}</div></div><div style="padding:12px 26px">${leg}</div>`);
  const hlKey=null;
  const boxes=["T","P","S","B"].map((k,i)=>{const a=EV.sh_own_byphase[k],b=EV.sh_opp_byphase[k],hl=k==hlKey;return `<div style="position:absolute;left:${i*455}px;top:630px;width:435px;height:170px;border:1px solid ${hl?'#fca5a5':'#e4e4e7'};background:${hl?'#fef2f2':'#fff'};border-radius:12px;padding:22px 24px"><div style="font-size:23px;font-weight:600;color:${hl?'#b91c1c':'#18181b'}">${PHN[k]}</div><div style="display:flex;margin-top:16px;font-size:19px"><span style="width:92px;color:#71717a">${L.forL}</span><span>${L.phaseLine(a)}</span></div><div style="display:flex;margin-top:16px;font-size:19px;font-weight:600"><span style="width:92px;color:#71717a;font-weight:400">${L.againstL}</span><span>${L.phaseLine(b)}</span></div></div>`;}).join("");
  page(P.shots,c1+c2+boxes);
})();

// ===== 04
divider(3);
(function(){
  const mx=PD.losses[0][1];
  const rows=PD.losses.map(l=>`<div style="display:flex;align-items:center;height:47px"><span style="width:220px;font-size:19px">${l[0]}</span><div style="position:relative;width:500px;height:30px"><div style="position:absolute;left:0;top:0;height:30px;width:${l[1]/mx*100}%;background:#d4d4d8"></div><div style="position:absolute;left:0;top:0;height:30px;width:${l[2]/mx*100}%;background:#60a5fa"></div><div style="position:absolute;left:0;top:0;height:30px;width:${Math.max(0.8,l[3]/mx*100)}%;background:#b91c1c"></div></div><span style="margin-left:14px;font-size:17px;color:#52525b">${l[1]} • ${l[2]} • ${l[3]}</span></div>`).join("");
  const sq=c=>`<span style="display:inline-block;width:16px;height:16px;background:${c};margin-right:8px;vertical-align:-2px"></span>`;
  const left=card(0,0,1000,600,`<div class="pad" style="padding-bottom:10px"><h3>${L.lossesTitle}</h3></div><div style="padding:0 30px">${rows}</div><div style="padding:6px 30px;display:flex;gap:40px;font-size:16px;color:#52525b"><span>${sq("#d4d4d8")}${L.total}</span><span>${sq("#60a5fa")}${L.underP}</span><span>${sq("#b91c1c")}${L.critL}</span></div>`);
  const tr=PD.pressers.map((p,i)=>`<tr style="${i%2==0?'background:#fafafa':''}"><td style="font-size:19.5px;padding:10px 14px">${p[0]}</td><td class="n" style="font-size:19.5px">${f0(p[1])}</td><td class="n" style="font-size:19.5px">${f1(p[2])}</td><td class="n" style="font-size:19.5px;font-weight:700">${f0(p[3])}</td></tr>`).join("");
  const right=card(1020,0,780,600,`<div class="pad" style="padding-bottom:6px"><h3>${L.pressTitle}</h3></div><div style="padding:0 20px"><table class="tbl"><tr><th>${L.player}</th><th class="n">${L.presses}</th><th class="n">${L.per90}</th><th class="n">${L.forced}</th></tr>${tr}</table><div class="cap" style="margin-top:14px;font-size:15px;line-height:21px">${L.pressCap(PD.loss_tot[0],PD.loss_tot[1],PD.loss_tot[2],PD.press_tot[0],PD.press_tot[1],pc(PD.loss_tot[1]/PD.loss_tot[0]))}</div></div>`);
  page(P.losses,left+right+`<div class="pattern" style="top:620px;height:180px"><div class="k">${L.pattern}</div><p>${P.losses.pattern}</p></div>`);
})();

(function(){
  const mx=12;
  const cards=PD.crit.map((c,i)=>{
    let best=[0,0,-1]; c.g.forEach((row,t)=>row.forEach((v,l)=>{ if(v>best[2]) best=[t,l,v]; }));
    const grid=c.g.slice().reverse().map(row=>`<div style="display:flex">${row.map(v=>`<div style="width:92px;height:70px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:19px;background:${v?ramp(RED,v/mx):'#fef2f2'};color:${v/mx>0.55?'#fff':'#18181b'};border:2px solid #fff">${v}</div>`).join("")}</div>`).join("");
    const pcw=Math.round(c.pc*100);
    return `<div style="position:absolute;left:${i*364}px;top:0;width:344px;height:610px;background:#fff;border:1px solid #e4e4e7;border-radius:12px;border-top:8px solid #10b981;text-align:center;padding:24px 22px"><div style="font-size:23px;font-weight:600;white-space:nowrap">${c.name}</div><div class="cap" style="font-size:17px;margin-top:4px">#${i+1} &nbsp;•&nbsp; ${L.posShort[c.pos]}</div><div style="font-size:84px;font-weight:700;color:#047857;line-height:100px;transform:skewX(-8deg);font-family:'Bai Jamjuree',sans-serif">${c.n}</div><div style="font-size:18px;color:#3f3f46">${L.critN}</div><div style="display:flex;justify-content:space-between;font-size:17px;margin-top:16px"><span>${L.passComp}</span><b>${pcw}%</b></div><div style="height:7px;background:#e4e4e7;margin-top:4px"><div style="height:7px;width:${pcw}%;background:#10b981"></div></div><div style="margin:22px auto 0;width:276px">${grid}</div><div class="cap" style="font-size:13px;margin-top:6px">${L.gridCap}</div><div style="margin-top:14px;font-size:18px;font-weight:600;color:#047857">${L.mainZone(L.zoneJoin(L.thirds[best[0]],L.lanes[best[1]]),best[2])}</div></div>`;}).join("");
  page(P.crit,cards+`<div class="pattern" style="top:630px;height:170px"><div class="k">${L.clusters}</div><p>${P.crit.pattern}</p></div>`);
})();

(function(){
  const st=PD.state.map(s=>`<tr><td style="font-size:20px;padding:13px 12px">${L.states[s[0]]}</td><td style="font-size:20px">${pc(s[1])}</td><td style="font-size:20px">${f2(s[2])}</td><td style="font-size:20px">${f2(s[3])}</td><td style="font-size:20px">${pc(s[4])}</td></tr>`).join("");
  const left=card(0,170,1000,630,`<div class="pad"><h3>${L.byState}</h3><table class="tbl" style="margin-top:12px"><tr>${L.stateH.map(h=>`<th>${h}</th>`).join("")}</tr>${st}</table><h3 style="margin-top:34px">${L.subsTitle}</h3><div class="note" style="font-size:19px;line-height:34px;margin-top:10px">${P.game.subs}</div></div>`);
  const lbl=["0–15","15–30","30–45+","45–60","60–75","75–90+"], mx=Math.max(16,...PD.goals_bins_for,...PD.goals_bins_against);
  const rows=lbl.map((l,i)=>`<div style="display:flex;align-items:center;height:46px"><span style="width:100px;font-size:19px">${l}</span><div style="width:250px;display:flex;justify-content:flex-end;align-items:center"><span style="margin-right:8px;font-weight:700;font-size:18px">${PD.goals_bins_for[i]}</span><div style="height:30px;width:${PD.goals_bins_for[i]/mx*200}px;background:#4d7c0f"></div></div><div style="width:6px"></div><div style="display:flex;align-items:center"><div style="height:30px;width:${PD.goals_bins_against[i]/mx*200}px;background:#b91c1c"></div><span style="margin-left:8px;font-weight:700;font-size:18px">${PD.goals_bins_against[i]}</span></div></div>`).join("");
  const h1=PD.half1,h2=PD.half2, dot=c=>`<span style="display:inline-block;width:14px;height:14px;border-radius:50%;background:${c};margin-right:8px"></span>`;
  const right=card(1020,170,780,630,`<div class="pad"><h3>${L.binsTitle}</h3><div style="margin-top:14px">${rows}</div><div style="display:flex;gap:30px;font-size:16px;margin-top:8px;color:#52525b"><span>${dot("#4d7c0f")}${L.scored}</span><span>${dot("#b91c1c")}${L.conceded}</span></div><h3 style="margin-top:26px">${L.byHalf}</h3><table class="tbl" style="margin-top:6px"><tr><th></th>${L.halfH.map(h=>`<th class="n">${h}</th>`).join("")}</tr>${[h1,h2].map((h,i)=>`<tr><td style="font-size:19px">${L.halves[i]}</td><td class="n" style="font-size:19px">${f2(h[0]*2)}</td><td class="n" style="font-size:19px">${f2(h[1]*2)}</td><td class="n" style="font-size:19px">${h[2]}–${h[3]}</td></tr>`).join("")}</table></div>`);
  const top=card(0,0,1800,150,`<div style="padding:20px 30px"><ul class="bul" style="margin:0">${P.game.bullets.map(t=>`<li style="margin-bottom:4px;font-size:19.5px;line-height:30px">${t}</li>`).join("")}</ul></div>`);
  page(P.game,top+left+right+`<div class="cap" style="position:absolute;left:30px;top:770px;font-size:14px">${L.stateCap}</div>`);
})();

// ===== 05
divider(4);
(function(){
  const kc=(x,t,v,s)=>`<div style="position:absolute;left:${x}px;top:0;width:435px;height:120px;background:#fff;border:1px solid #e4e4e7;border-radius:12px;padding:16px 24px"><div style="font-size:19px;color:#3f3f46">${t}</div><div style="font-size:46px;font-weight:700;line-height:54px">${v}</div><div class="cap" style="font-size:15.5px">${s}</div></div>`;
  const R=PD.sp_rank;
  const k=kc(0,L.spGoals,R[4],L.spRankA(f2(R[2]),R[0]))+kc(455,L.spConc,R[5],L.spRankD(f2(R[3]),R[1]))+kc(910,L.fcAtt,pc(PD.fc_att),L.cornersFK)+kc(1365,L.fcDef,pc(PD.fc_def),L.cornersFK);
  const tbl=D=>`<table class="tbl c" style="margin-top:4px"><tr>${L.spH.map((h,i)=>`<th${i?' class="n"':''}>${h}</th>`).join("")}</tr>${["CORNER","FREE_KICK","THROW_IN"].map((t,i)=>{const a=D[t];return `<tr><td>${L.spTypes[i]}</td><td class="n">${f1(a[0]/30)}</td><td class="n">${a[1]}</td><td class="n">${a[2]}</td><td class="n">${f2(a[3])}</td><td class="n">${f1(a[3]/a[0]*100)}</td></tr>`;}).join("")}</table>`;
  const t1=card(0,140,890,220,`<div style="padding:18px 26px"><h3>${L.attacking}</h3>${tbl(PD.sp_att)}</div>`), t2=card(910,140,890,220,`<div style="padding:18px 26px"><h3>${L.defending}</h3>${tbl(PD.sp_def)}</div>`);
  const bars=(D,col)=>{const mx=Math.max(...D.map(d=>d[1]));return D.map(d=>`<div style="display:flex;align-items:center;height:46px"><span style="width:230px;text-align:right;font-size:18px;padding-right:14px">${L.ctype[d[0]]}</span><div style="width:170px;height:24px;background:#f4f4f5"><div style="height:24px;width:${d[1]/mx*100}%;background:${col}"></div></div><span style="margin-left:12px;font-size:17px;white-space:nowrap">${d[1]} • ${f2(d[2])} xG</span></div>`).join("");};
  const b1=card(0,380,600,420,`<div style="padding:22px 26px"><h3>${L.cornersTaken}</h3><div style="margin-top:16px">${bars(PD.ctype_att,"#10b981")}</div></div>`);
  const b2=card(620,380,600,420,`<div style="padding:22px 26px"><h3>${L.cornersFaced}</h3><div style="margin-top:16px">${bars(PD.ctype_def,"#a1a1aa")}</div></div>`);
  const rc=PD.receivers.map(r=>`<div style="display:flex;justify-content:space-between;font-size:18px;margin-top:12px"><b>${r[0]}</b><span style="color:#52525b">${L.recLine(r)}</span></div>`).join("");
  const b3=card(1240,380,560,420,`<div style="padding:22px 26px"><h3>${L.takersTitle}</h3>${PD.takers.map(t=>`<div style="display:flex;justify-content:space-between;font-size:19px;margin-top:14px"><b>${t[0]}</b><span style="color:#52525b">${L.deliveries(t[1],f2(t[2]))}</span></div>`).join("")}<div class="cap" style="font-size:14px;margin-top:6px">${P.sp.takerNote}</div><h3 style="margin-top:22px;font-size:22px">${L.fcWon(PD.corner_fc_won)}</h3>${rc}</div>`);
  page(P.sp,k+t1+t2+b1+b2+b3);
})();

// ===== 06
divider(5);
(function(){
  const W=600,H=690; let p=`<div style="position:relative;width:${W}px;height:${H}px;background:#f4f4f5;border:1px solid #e4e4e7;border-radius:10px"><div style="position:absolute;left:0;right:0;top:50%;border-top:2px solid #e4e4e7"></div><div style="position:absolute;left:50%;top:50%;width:150px;height:150px;margin:-75px 0 0 -75px;border:2px solid #e4e4e7;border-radius:50%"></div>`;
  PD.xi.forEach(x=>{p+=`<div style="position:absolute;left:${x.x/100*W-80}px;top:${x.y/100*H-30}px;width:160px;text-align:center"><div style="width:52px;height:52px;border-radius:50%;background:#10b981;color:#fff;font-weight:700;font-size:16px;display:flex;align-items:center;justify-content:center;margin:0 auto">${x.pos}</div><div style="font-weight:600;font-size:16.5px;margin-top:4px">${x.name}</div><div class="cap" style="font-size:14px">${L.starts(x.starts)}</div></div>`;});
  p+=`</div>`;
  const left=card(0,0,660,800,`<div style="padding:18px 30px 0"><h3 style="margin-bottom:12px">${L.xiTitle(fname(CFG.xiShape))}</h3>${p}</div>`);
  const rows=PD.players.slice(0,20).map((r,i)=>`<tr style="line-height:20px;${i%2?'':'background:#fafafa'}"><td style="padding:6px 12px;font-size:17.5px">${r[1]}</td><td style="padding:6px 8px;font-size:16px;color:#52525b">${L.posShort[r[2]]}</td><td style="padding:6px 8px"><div style="display:flex;align-items:center;gap:10px"><div style="width:200px;height:14px;background:#e4e4e7;border-radius:2px"><div style="width:${r[3]/2700*100}%;height:14px;background:#10b981;border-radius:2px"></div></div><span style="font-size:16px;width:50px;text-align:right">${r[3]}</span></div></td><td class="n" style="padding:6px 8px;font-size:16.5px">${r[4]}</td><td class="n" style="padding:6px 8px;font-size:16.5px">${r[5]}</td><td class="n" style="padding:6px 8px;font-size:16.5px;font-weight:700">${r[6]}</td><td class="n" style="padding:6px 8px;font-size:16.5px;font-weight:700">${r[7]}</td><td class="n" style="padding:6px 8px;font-size:16.5px;color:#52525b">${f1(r[8])}</td><td class="n" style="padding:6px 12px;font-size:16.5px;color:#52525b">${f1(r[9])}</td></tr>`).join("");
  const right=card(680,0,1120,800,`<div style="padding:18px 20px 0"><h3 style="margin-bottom:6px;padding-left:10px">${L.minsTitle}</h3><table class="tbl"><tr>${L.minsH.map((h,i)=>`<th${i>2?' class="n"':''}>${h}</th>`).join("")}</tr>${rows}</table><div class="cap" style="font-size:14px;margin-top:6px;padding-left:10px">${L.minsCap}</div></div>`);
  page(P.squad,left+right);
})();
(function(){
  const pill=v=>{ if(v==null) return `<span>–</span>`; const col=v>=80?["#ecfccb","#3f6212"]:v>=55?["#d1fae5","#065f46"]:v>=30?["#ffedd5","#c2410c"]:["#fee2e2","#b91c1c"]; return `<div style="position:relative;width:120px;height:40px;background:${col[0]}55;border-radius:8px"><div style="position:absolute;left:0;top:0;bottom:0;width:${Math.max(6,v)}%;background:${col[0]};border-radius:8px"></div><span style="position:absolute;left:0;right:0;top:6px;text-align:center;font-weight:700;font-size:20px;color:${col[1]}">${v}</span></div>`; };
  const rows=PD.key.map((k,i)=>`<tr style="${i%2?'':'background:#fafafa'}"><td style="padding:7px 14px"><div style="font-size:20px;font-weight:600">${k[0]}</div><div class="cap" style="font-size:14.5px">${L.grp[k[1]]}${k[11]?` &nbsp;•&nbsp; <span style="color:#b45309">${L.belowFloor}</span>`:''}</div></td><td style="padding:7px 10px"><div style="width:150px;height:9px;background:#e4e4e7"><div style="width:${k[2]/30*100}%;height:9px;background:#10b981"></div></div><div class="cap" style="font-size:14px;margin-top:2px">${L.ofN(f1(k[2]))}</div></td>${[4,5,6,7,8].map(j=>`<td style="padding:7px 10px">${pill(k[j])}</td>`).join("")}<td style="font-size:21px;font-weight:700;padding:7px 14px">${k[9]} / ${k[10]}</td></tr>`).join("");
  page(P.key, card(0,0,1800,800,`<div style="padding:16px 20px"><table class="tbl"><tr>${L.keyH.map((h,i)=>`<th style="${i==0?'padding-left:14px;':''}${i==2?'color:#047857':''}">${h}</th>`).join("")}</tr>${rows}</table></div>`));
})();
page(P.prio, P.prio.items.map((p,i)=>card((i%3)*610,Math.floor(i/3)*410,590,390,`<div class="colbar" style="background:#10b981"></div><div style="padding:34px 36px 0 32px"><h3 style="font-size:28px">${p[0]}</h3><div class="note" style="margin-top:24px;font-size:20.5px;line-height:${LANG!=="en"?37:36}px">${p[1]}</div></div>`)).join(""));

page({crumb:L.appendix.crumb,title:L.appendix.title,sub:L.appendix.sub}, card(0,0,1800,800,`<div style="padding:18px 30px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px">${L.appendix.items.map(it=>`<div style="padding:7px 0 8px;border-bottom:1px solid #f4f4f5"><div class="apx-n" style="font-size:16.5px;font-weight:600;color:#065f46;line-height:22px">${it[0]}</div><div class="apx-d" style="font-size:14px;line-height:19px;color:#27272a;margin-top:2px">${it[1]}</div></div>`).join("")}</div>`));
render();
})();
