function seedHash(str){let h=2166136261;for(let i=0;i<str.length;i++){h=Math.imul(h^str.charCodeAt(i),16777619)}return h>>>0}
const state={rng:seedHash('itmo-lr34/fbit/15')};
function random(){let x=state.rng=(state.rng+0x6D2B79F5)>>>0; x=Math.imul(x^(x>>>15),x|1);x^=x+Math.imul(x^(x>>>7),x|61);return ((x^(x>>>14))>>>0)/4294967296}
const m=1.02,r=1.68,scale=220,variant=15;
const m1=(variant%2?m*r:m)*scale,m2=(variant%2?m:m*r)*scale;
function nextSample(){const a=random(),b=random();return {x:2*m1*a,y:2*m2*b}}
const out={m1,m2,pre:[],post:[],control:null,batches:{}};
for(let i=0;i<13;i++){const o=nextSample();out.pre.push(o.x+o.y)}
for(let i=0;i<12;i++){const o=nextSample();out.post.push({x:o.x,y:o.y,t:o.x+o.y})}
const mu=m1+m2, deadline=1.55*mu; const counts=[0,0,0]; const pairs=[];
for(let i=0;i<120;i++){const {x,y}=nextSample();pairs.push([x,y]);[x+y,.75*x+y,x+.75*y].forEach((t,j)=>{if(t>deadline)counts[j]++})}
out.control={counts,deadline,pairs};
for(const n of [100,20,5]){const means=[];for(let j=0;j<300;j++){let s=0;for(let k=0;k<n;k++){const o=nextSample();s+=o.x+o.y}means.push(s/n)}out.batches[n]=means}
require('fs').writeFileSync('sim.json',JSON.stringify(out));
console.log(m1,m2,mu,deadline,counts);
