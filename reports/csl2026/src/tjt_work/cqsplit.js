global.window=global;global.TD={};
for (const f of process.argv.slice(2)){
 eval(require("fs").readFileSync(f,"utf8"));
 const m=TD.matches;const a=m.slice(0,15),b=m.slice(15);
 const av=(x,i)=>(x.reduce((s,r)=>s+r[i],0)/x.length).toFixed(3);
 console.log(f,m.length,"xG",av(a,7),av(b,7),"xGA",av(a,8),av(b,8),
  "b gf",b.reduce((s,r)=>s+r[5],0),"ga",b.reduce((s,r)=>s+r[6],0),"xg>opp",b.filter(r=>r[7]>r[8]).length,
  "tot xG",m.reduce((s,r)=>s+r[7],0).toFixed(2));
}
