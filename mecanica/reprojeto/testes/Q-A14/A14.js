const g={
  A:[1,42,4,400,8,24,200],
  B:[3,45,6,220,7,22,260],
  C:[6,50,8,160,8,24,350]
};
// Atuador, kg aço, mancais, ligação,
// horas externas, horas doadas, frete.
const prices={
  low:[570,9.5,82.08,6.2,115.92,80,176,600,440,60,.10,.8],
  mid:[625,12,102.6,8.05,144.9,100,220,750,550,75,.15,1],
  high:[680,16,123.12,9.9,173.88,120,264,900,660,90,.25,1.2]
};
// Atuador, aço/kg, mancal, HX, célula,
// driver/eixo, fonte, guardas/elétrica,
// fixadores/acabamento, R$/h externa,
// reserva, multiplicador ligação/frete.
function bench(q,p,reuse=0,unpaid=true){
  const[n,kg,m,link,h,s,f]=q;
  const[act,steel,manc,hx,cell,driver,supply,
        guard,fix,lab,r,k]=p;
  const items=[
    n*act,(kg-reuse)*steel,m*manc,
    4*hx,4*cell,n*driver,supply,guard,fix,
    link*k,h*lab,s*(unpaid?0:25),f*k
  ];
  const cash=items.reduce((a,b)=>a+b,0);
  const reserve=cash*r;
  const inKind=reuse*steel+(unpaid?s*25:0);
  return {cash,reserve,cashReserved:cash+reserve,
          inKind,value:cash+reserve+inKind,items};
}
const fmt=x=>Math.round(x*100)/100;
for(const[id,q]of Object.entries(g)){
  const mid=bench(q,prices.mid);
  const reuse=bench(q,prices.mid,12);
  const low=bench(q,prices.low);
  const high=bench(q,prices.high);
  console.log(JSON.stringify({
    id,low:fmt(low.cashReserved),
    mid:fmt(mid.cashReserved),
    high:fmt(high.cashReserved),
    noReserve:fmt(mid.cash),
    reserve:fmt(mid.reserve),
    inKindStudent:mid.inKind,
    materialReuseCash:fmt(reuse.cashReserved),
    materialReuseInKind:reuse.inKind,
    materialReuseEcon:fmt(reuse.value),
    economic:fmt(mid.value),
    items:mid.items.map(fmt)
  }));
}
