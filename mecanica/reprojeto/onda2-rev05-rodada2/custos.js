function checkCost(){
 const cents={EST:61977,RES:13848,SEG:114941,ELE:86583,FAB:28000,LOG:20000,RSV:20000};
 const sum=(o)=>Object.values(o).reduce((a,b)=>a+b,0);
 const seg={lock:73150,relay:46871,contactors:34446,disconnect:11488,estop:6765,protection:18000,panel:10000,wiring:5000};
 const belt=[48000,10246,5136,26600,12000,10000,14000,15000,20000,5150,22000,15000,10000,8000,10000];
 const floor=[14000,15000,40372,8160,10000,20000,15000,5150,22000,15000,5150,21560,8160,10000,12000,40372,8160,10000,15000,15000,10000,8000];
 const a=sum(cents),s=sum(seg),b=a-cents.SEG+s,cb=sum(belt),cf=sum(floor);
 const press={c:25.4,t:3.18,E:2e5}; // section L from two rectangles minus intersection; mm, N
 const A1=press.c*press.t,A2=A1,A3=press.t**2,A=A1+A2-A3;
 const x=(A1*press.c/2+A2*press.t/2-A3*press.t/2)/A,y=x;
 const Ixx=press.c*press.t**3/12+A1*(press.t/2-y)**2+press.t*press.c**3/12+A2*(press.c/2-y)**2-(press.t**4/12+A3*(press.t/2-y)**2);
 const Ixy=A1*(press.c/2-x)*(press.t/2-y)+A2*(press.t/2-x)*(press.c/2-y)-A3*(press.t/2-x)*(press.t/2-y);
 const Imin=Ixx-Math.abs(Ixy),euler=Math.PI**2*press.E*Imin/1400**2;
 const results={cents,seg,a,s,b,cb,cf,deltaTetoB:b-350000,marginA:350000-a,totalBeltA:a+cb,totalFloorA:a+cf,totalBeltB:b+cb,totalFloorB:b+cf,section:{A,x,Imin,euler,deflection500N:500*600**3/(48*press.E*Imin)},caution:"Somar cenários incompatíveis é sensibilidade, não orçamento integrado nem mínimo universal; duas caixas 56 L e guardas não qualificadas."};
 if(a!==345349||s!==205720||b!==436128||cb!==231132||cf!==328084)throw Error(JSON.stringify(results));
 return results;
}
console.log(JSON.stringify(checkCost(),null,2));
