const x={A:[0,3,0,1],B:[1,4,0,0],C:[0,2,1,1]};
const scale=[2,4,1,1];
const w={equilibrio:[.25,.25,.35,.15],docagem:[.10,.10,.20,.60],eixos:[.05,.80,.05,.10]};
function score(v,z){if(z.length!==scale.length||z.some(a=>!Number.isFinite(a)||a<0)||Math.abs(z.reduce((a,b)=>a+b,0)-1)>1e-12)throw Error("pesos");return v.reduce((a,b,i)=>a+b/scale[i]*z[i],0)}
const ref={equilibrio:[.3375,.375,.625],docagem:[.675,.15,.85],eixos:[.7,.825,.55]};
for(const [k,z] of Object.entries(w)){let p=Object.entries(x).map(([n,v],i)=>{const s=score(v,z);if(Math.abs(s-ref[k][i])>1e-12)throw Error("referencia "+k+n);return[n,s]});p.sort((a,b)=>a[1]-b[1]);console.log(k+" "+p.map(([n,s])=>n+"="+s.toFixed(4)).join(" "))}
function gate(g){return g.length===5&&g.every(a=>a==="PASS")?"APTO_PARA_COMPARAR":"BLOQUEADO"}
if(gate(["PASS","PASS","PASS","PASS","UNKNOWN"])!=="BLOQUEADO"||gate(["PASS","PASS","PASS","PASS","FAIL"])!=="BLOQUEADO"||gate(Array(5).fill("PASS"))!=="APTO_PARA_COMPARAR"||gate([])!=="BLOQUEADO"||gate(["PASS"])!=="BLOQUEADO")throw Error("gate");
for(const n of Object.keys(x))console.log(n+" "+gate(Array(5).fill("UNKNOWN")));
const g=9.81,m=25,h=.4; if(Math.abs(m*g-245.25)>1e-9||Math.abs(m*g*h-98.1)>1e-9)throw Error("energia");
console.log("F_carga="+(m*g).toFixed(2)+" N; E_carga="+(m*g*h).toFixed(2)+" J; 9 comparacoes, 5 gates e 2 referencias fisicas OK");
