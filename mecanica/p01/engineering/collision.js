/* Swept collision check of the actual box/cylinder envelopes in the 3D viewer.
 * Cylinders use circumscribed OBBs: conservative potential contact, not proof of interference.
 * Static/static fastening and intended mating pairs are reviewed separately.
 */
const fs=require('fs'),vm=require('vm'),path=require('path');
const src=fs.readFileSync(path.join(__dirname,'../dist/index.html'),'utf8');
const start=src.indexOf("const add="),end=src.indexOf("function render(");
let geom=src.slice(start,end);
const parts=[];let tick=0;
const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,n)=>a.map(x=>x*n),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],norm=a=>mul(a,1/(Math.hypot(...a)||1));
// Identificadores estáveis: relativos ao bloco geométrico, não ao HTML empacotado.
// A revisão histórica tinha 8 linhas antes do bloco; preserve os IDs daquele relatório.
const revisionPrefixLines=8;
let lines=[...Array(revisionPrefixLines).fill(''),...geom.split('\n')];
function loc(){let stack=new Error().stack.split('\n');let found=stack.find(x=>x.includes('at model (model.js:'));let m=found?.match(/model\.js:(\d+):(\d+)/);return m?[+m[1]+revisionPrefixLines,+m[2]]:[0,0]}
function put(c,u,h,type){let [l,col]=loc();parts.push({c,u,h,type,l,col,id:l+':'+col})}
const sandbox={put,console};
vm.createContext(sandbox);
geom += `
const originalBox=box,originalCyl=cyl,originalBar=bar;
poly=()=>{};
box=function(x,y,z,w,h,d,c,tr=v=>v){let p=tr([x,y,z]);put(add(p,groupOffset),[[1,0,0],[0,1,0],[0,0,1]].map(v=>norm(sub(tr(add([x,y,z],v)),p))),[w/2,h/2,d/2],'box')};
cyl=function(a,b,r,c,n=24){let e=norm(sub(b,a)),u=norm(cross(e,Math.abs(e[1])>.9?[1,0,0]:[0,1,0])),v=cross(e,u);put(add(mul(add(a,b),.5),groupOffset),[e,u,v],[Math.hypot(...sub(a,b))/2,r,r],'cyl')};
tubeX=function(x1,x2,y,z,ro,ri,c,n){put(add([(x1+x2)/2,y,z],groupOffset),[[1,0,0],[0,1,0],[0,0,1]],[Math.abs(x2-x1)/2,ro,ro],'tube')};
bar=function(a,b,w,c){let e=norm(sub(b,a)),u=norm(cross(e,Math.abs(e[1])>.9?[1,0,0]:[0,1,0])),v=cross(e,u);put(add(mul(add(a,b),.5),groupOffset),[e,u,v],[Math.hypot(...sub(a,b))/2,w/2,w/2],'bar')};
function sample(x){progress=x;walls=true;assembly=0;model()}
`;
vm.runInContext(geom,sandbox,{filename:'model.js'});
function sat(a,b){let best=-Infinity;const delta=sub(b.c,a.c),axes=[...a.u,...b.u];for(let u of a.u)for(let v of b.u){let w=cross(u,v);if(Math.hypot(...w)>1e-8)axes.push(norm(w))}for(let v of axes){let r=x=>x.u.reduce((s,u,i)=>s+x.h[i]*Math.abs(dot(u,v)),0);let gap=Math.abs(dot(delta,v))-r(a)-r(b);if(gap>best)best=gap;if(best>2)return best}return best}
let frames=[];for(let i=0;i<=312;i++){parts.length=0;sandbox.sample(.08+.84*i/312);frames.push(parts.map(p=>({...p})))}
for(let p of [0,.01,.02,.03,.04,.05,.06,.07,.079,.921,1]){parts.length=0;sandbox.sample(p);frames.push(parts.map(p=>({...p})))}
let moving=new Set();for(let i=0;i<frames[0].length;i++)if(frames.some(f=>f[i]&&Math.max(...sub(f[i].c,frames[0][i].c).map(Math.abs),...sub(f[i].u.flat(),frames[0][i].u.flat()).map(Math.abs),...sub(f[i].h,frames[0][i].h).map(Math.abs))>1e-6))moving.add(i)
const fixed=p=>[29,32,33,34,36,43].includes(p.l); // base, spacer, stop, crossrail lines in checked viewer revision
const loadCell=p=>p.l===35;
let out=new Map();let pairs=0;for(let [t,f] of frames.entries())for(let i=0;i<f.length;i++)for(let j=i+1;j<f.length;j++){if(!moving.has(i)&&!moving.has(j)&&!(t===0&&fixed(f[i])!==fixed(f[j])&&!loadCell(f[i])&&!loadCell(f[j])))continue;pairs++;const a=f[i],b=f[j],gap=sat(a,b);if(gap>2)continue;let key=[a.id,b.id].sort().join('/');let item=out.get(key);if(!item||gap<item.gap)out.set(key,{a:a.id,b:b.id,at:t<=312?t*78/312:'transição',gap:Math.round(gap*100)/100,example:[a.c.map(Math.round),b.c.map(Math.round)]})}
const hits=[...out.values()].sort((a,b)=>a.gap-b.gap);
if(process.argv.includes('--raw')){console.log('parts',frames[0].length,'moving',moving.size,'frames',frames.length,'pairs',pairs,'hits',hits.length);for(let h of hits)console.log(h.a,h.b,h.gap,h.at,JSON.stringify(h.example),lines[+h.a.split(':')[0]-1]?.trim().slice(0,85),'|',lines[+h.b.split(':')[0]-1]?.trim().slice(0,85))}
module.exports={hits,frames:frames.length,pairs};

// Explicit per-call-site classification, not a generic "ignore all adjacent parts" rule.
// If source changes or a new collision appears it is reported as unresolved.
const reviewed={};
function review(reason,pairs){for(let p of pairs.split(';'))reviewed[p.split(' ').sort().join('/')]=reason}
review('União rígida prevista: cubo, braço, chapa, nervura, fixador ou parte da travessa', '66:29 66:72;64:2 70:2;64:2 66:72;68:2 70:2;62:2 66:29;70:2 71:27;95:2 96:2;95:2 97:2;91:58 91:96;91:23 91:58;62:2 66:72;88:2 91:23;89:26 91:23;90:50 91:23;90:50 115:25;90:106 115:25;62:2 63:43;88:2 90:50;88:2 90:106;89:26 90:50;90:50 90:106;90:50 101:2;90:50 121:2;101:2 102:2;102:2 104:2;102:2 105:2;103:2 104:2;103:2 105:2;66:29 66:156;62:2 63:130;62:2 66:156;66:72 66:156;114:2 115:63')
review('Pino Ø12 em olhal Ø13, furo ou articulação: contato funcional ou envelope conservador; folga radial nominal 0,5 mm', '71:27 72:2;91:96 99:2;119:2 122:2;115:63 116:2;121:2 122:2;72:2 96:2;97:2 99:2;115:25 116:2;72:2 95:2;95:2 99:2;90:50 116:2;90:106 116:2;70:2 72:2')
review('Falso positivo da caixa circunscrita ao eixo: distância radial mínima chapa 20 mm, nervura 22 mm; raio real 17,5 mm', '62:2 64:2;63:43 64:2')
review('Encaixe telescópico da haste no corpo do atuador', '111:2 114:2')
review('Guias deslizantes: folga nominal de 1,5 mm entre faces', '77:2 102:2;77:2 103:2;77:2 104:2;77:2 105:2')
review('Folga nominal de 2 mm na extremidade da haste da trava', '120:2 122:2')
review('Arruela de retenção no mesmo pino móvel; envelope anular e pino coaxiais', '116:2 116:71')
review('Retentor do pino superior: 1 mm de folga axial até a parede da travessa', '90:50 116:71;90:106 116:71')
review('Batente de sobrecarga regulável: 1,5 mm de folga nominal ilustrativa até a aba do quadro flutuante', '34:43 37:180')
const classified=hits.map(h=>({...h,reason:reviewed[[h.a,h.b].sort().join('/') ]||null}));
const unresolved=classified.filter(h=>!h.reason);
const report={frames:frames.length,samplesMotion:313,stepDeg:.25,pairs,parts:frames[0].length,thresholdMm:2,reviewed:classified.length-unresolved.length,unresolved,items:classified,model:'OBB com SAT de 15 eixos; cilindros envelopes conservadores; análise nominal em amostras, não simulação de deformação',clearances:[['Chapas entre si (fechadas)',4],['Chapa e eixo (radial, fora dos cubos)',2.5],['Chapa e suporte lateral da célula',4],['Guias de deslizamento, por face',1.5],['Pino Ø12 em olhal Ø13 (radial)',.5],['Haste da trava retraída e olhal móvel (axial)',25],['Batente de sobrecarga à aba flutuante (nominal ilustrativo)',1.5],['Retentor do pino superior à travessa',1],['Orelha inferior ao corpo da caixa de engrenagens',2.5]]};
fs.writeFileSync(path.join(__dirname,'../dist/colisoes.json'),JSON.stringify(report,null,2));
console.log(JSON.stringify({frames:report.frames,pairs:report.pairs,reviewed:report.reviewed,unresolved:unresolved.map(h=>[h.a,h.b,h.gap])}));
if(unresolved.length) process.exitCode=1;
