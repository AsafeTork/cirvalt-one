function integracao(){
 const sum=o=>Object.values(o).reduce((a,b)=>a+b,0);
 const nonMec={EST:88661,SEG:126489,RES:19348,ELE:133773,FAB:44000,LOG:35000,RSV:20000};
 const mech={motor:40372,prensaMotor:5150,corrente:8160,came:22000,faces:15000,portaEjetor:19000,desgaste:8000,cassete:20000};
 const s=sum(nonMec),m=sum(mech),saving=21009,ceiling=350000;
 if(s!==467271||m!==137682)throw Error("soma");
 const r=.00635/(2*Math.sin(Math.PI/15)),omega=82*2*Math.PI/60,eta=.7,torque=10,v=r*omega,F=torque*eta/r,a=.4,stroke=.48;
 if(stroke<=v*v/a)throw Error("trapezoid");
 const duration=2*(stroke/v+v/a),press=4.923;
 const geom={coverage:39.6*29/(40*30),boxDepthCm:24,rigidHeightCm:30,nominalVolumeL:56,minVolumeL:48};
 if(geom.coverage>=1||geom.boxDepthCm>=geom.rigidHeightCm)throw Error("contraexemplo geometrico");
 return {moneyCents:{nonMec,mech,s,m,saving,total:s+m,withVGA:s+m-saving,nonMecVGA:s-saving,deficitNonMecVGA:s-saving-ceiling,gapAtTargetMec1000:s-saving-(ceiling-100000),gapIntegratedVGA:s+m-saving-ceiling},motion:{r,v,F,P:F*v,duration,press,partial:duration+press,margin:20-duration-press,etaForCritical:356.2*r/torque},geom,scope:"triagem, não equivalência, sem CAD nem validação física; fontes e provisões no relatório"}
}
console.log(JSON.stringify(integracao(),null,2));
