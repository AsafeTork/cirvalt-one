function triagem(){
 const rpm=107,T=5.4,eff=.7, stroke=.46; 
 const w=2*Math.PI*rpm/60, P=T*w*eff;
 const rows=[79.05,192.625,356.2].map(F=>{const r=T*eff/F,v=w*r;return {F,Nm:T,outputW:+P.toFixed(3),maxRadiusCm:+(r*100).toFixed(4),maxV:+v.toFixed(4),oneWayMinS:+(stroke/v).toFixed(3),roundTripMinS:+(stroke*2/v).toFixed(3),forceAtRadius1_6cm:+(T*eff/.016).toFixed(3)}})
 if(!(rows[1].F<rows[1].forceAtRadius1_6cm&&rows[2].F>rows[2].forceAtRadius1_6cm))throw Error("proxy check");
 const free={structure:886.61,relay:305.59,interlock:319.30,otherSecurity:520,reserve:200};
 const subtotal=Object.values(free).reduce((a,b)=>a+b,0);
 return {rows,scenario:{...free,subtotal:+subtotal.toFixed(2),remaining:+(3500-subtotal).toFixed(2)},limits:"Proxy motor nominal, eficiência hipotética, sem aceleração, perdas adicionais, duty, pressão residual, espaço, paradas, tolerâncias. Não comprova descarga nem proteção. Segurança uma trava é sensibilidade, não seleção."};
}
console.log(JSON.stringify(triagem(),null,2));
