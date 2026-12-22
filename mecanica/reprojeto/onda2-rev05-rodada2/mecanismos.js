function mecanismos(){
 const g=9.81, mass=76,accel=.2, eta=.7,r=.016,torque=3,rpm=65,W=2*Math.PI*rpm/60;
 const f=[.02,.08].map(mu=>mu*mass*g+mass*accel),v= W*r,t=.575/v+v/accel;
 const r2=.00635/(2*Math.sin(Math.PI/15)), v2=82*2*Math.PI/60*r2, floor2=2*(.47/v2+v2/.4),press=4.923;
 const belt={length:1.83,diameter:.10,centres:(1.83-Math.PI*.10)/2};
 belt.speed=107*2*Math.PI/60*.05/3; belt.force=5.4*3*.7/.05; belt.time=.729/belt.speed+belt.speed/.4; belt.critical=269.72;
 const ratio=Math.exp(.1*Math.PI),delta=200,T2=delta/(ratio-1),T1=T2+delta;
 const results={index:{mass,accel,f,v,t,availableF:torque*eta/r},floor:{v:v2,roundtrip:floor2,withIndexAndPress:floor2+t+press,withParallelIndexPress:floor2+Math.max(t,press)},belt:{...belt,tractionRatio:ratio,T1,T2,radial:T1+T2},massLimit:"25kg/bin assumed for index; no validation of floor adhesion, guias, loaded bin impact, motor duty or simultaneous safe movements."};
 if(belt.force>=belt.critical)throw Error("expected failure");
 return results;
}
console.log(JSON.stringify(mecanismos(),null,2));
