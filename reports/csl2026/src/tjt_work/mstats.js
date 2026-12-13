global.window={};const vm=require('vm');vm.runInThisContext(require('fs').readFileSync('data_team.js','utf8'));global.TD=window.TD;vm.runInThisContext(require('fs').readFileSync(process.argv[2],'utf8'));
const M=TD.matches, nm=Object.fromEntries(TD.table.map(r=>[r[0],r[1]]));
const pts=m=>m[5]>m[6]?3:m[5]==m[6]?1:0;
M.forEach((m,i)=>console.log(i+1,m[1],'md'+(m[2]+1),m[3]?'H':'A',nm[m[4]],m[5]+'-'+m[6],m[7],m[8],pts(m)));
const sum=(a,f)=>a.reduce((s,x)=>s+f(x),0);
const part=(a,l)=>console.log(l,'pts',sum(a,pts),'W/D/L',a.filter(m=>pts(m)==3).length,a.filter(m=>pts(m)==1).length,a.filter(m=>pts(m)==0).length,'GF',sum(a,m=>m[5]),'GA',sum(a,m=>m[6]),'xG/m',(sum(a,m=>m[7])/a.length).toFixed(2),'xGA/m',(sum(a,m=>m[8])/a.length).toFixed(2),'CS',a.filter(m=>m[6]==0).length,'xGhigher',a.filter(m=>m[7]>m[8]).length);
part(M,'all');part(M.slice(0,15),'1-15');part(M.slice(15),'16-30');part(M.filter(m=>m[3]),'home');part(M.filter(m=>!m[3]),'away');part(M.slice(-5),'last5');
for(let i=0;i<30;i+=5) part(M.slice(i,i+5),'blk'+(i+1));
