// CIRVALT Onda 1R A14 — scenario model. BRL; quantities are not a machining or purchase list.
const scenarios=['low','mid','high'];
const layouts={fila:{W:.80,D:4.90,x:3.8,y:0,posts:16,section:8,axes:2,n:6},matriz:{W:1.40,D:3.10,x:2,y:.6,posts:10,section:5,axes:3,n:6},piloto:{W:1.40,D:2.50,x:1.4,y:.6,posts:8,section:4,axes:3,n:4}};
const prices={profile:[120,170,310],clad:[165,184,300],railBeam:[296,310,455],guide:[60,100,180],carriage:[260,450,750],drv:[80,110,180],motorX:[600,1100,1800],motorY:[450,800,1500],motorZ:[1000,1800,3000],driveM:[80,120,180],steel:[9.5,12,16],press:[570,800,1200],gate:[450,700,1000],eject:[650,1100,1600],guidePlate:[90,180,350],mechanicalPack:[350,650,1100],cell:[116,145,174],hx:[6.2,8.05,9.9],binSheet:[250,350,480],binHardware:[90,160,280],fixFinish:[500,900,1500],frontGate:[350,650,1100],internalGuard:[350,650,1000],safety:[1200,2200,3500],electronics:[800,1400,2400],hmi:[700,1200,2000],shop:[60,75,90],review:[1000,2200,4000],freight:[500,1200,2500]};
const fmt=v=>Math.round(v*100)/100;
function budget(l,expanded,i) {
 const H=2.45, hu=expanded?1.2:.8, w=[.05,.10,.15][i], br=[.15,.20,.25][i], res=[.10,.15,.25][i];
 const frameM=(4*(l.W+l.D)+l.posts*H+l.section*l.W*2)*(1+br);
 const sheetM2=2*H*(l.W+l.D)+2*l.W*l.D; // walls, roof, floor
 const binM2=l.n*(4*.5*hu+.25);
 const guideM=2*(l.x+.6)+ (l.y?2*(l.y+.6):0)+2*1.2; // Z reserved for full expansion; actual stroke unresolved
 const rows=[];
 const add=(cat,name,qty,unit,p)=>rows.push({cat,name,qty:fmt(qty),unit,unitPrice:p,cost:fmt(qty*p)});
 const p=k=>prices[k][i];
 const pack=(cat,name,k)=>add(cat,name,1,'conj.',p(k));
 add('structure','Chassis bars incl cut waste',Math.ceil(frameM*(1+w)/6),'barra 6m',p('profile'));
 add('structure','Closure panels roof/floor',Math.ceil(sheetM2*(1+w)/2.4),'chapa 2.4m²',p('clad'));
 add('mechanics','Dedicated guide support beams',Math.ceil(guideM*(1+w)/6),'barra 6m',p('railBeam'));
 add('mechanics','Guide physical tracks',guideM,'m',p('guide'));
 add('mechanics','Carriages incl bearings',l.axes,'kit/eixo',p('carriage'));
 pack('mechanics','X motor/transmission','motorX'); if(l.y)pack('mechanics','Y motor/transmission','motorY'); pack('mechanics','Z lift/brake','motorZ');
 add('mechanics','Travel drive length hardware',l.x+l.y+.6,'m',p('driveM'));
 add('mechanics','Press fixed reaction reinforcement, cassette and ejector plate steel', [55,75,105][i],'kg',p('steel'));
 add('mechanics','Stationary press actuators 4 sides',4,'un',p('press'));
 pack('mechanics','Bottom gate actuator','gate');pack('mechanics','Embarked ejector actuator','eject');
 add('mechanics','Plate guide and coupling kits',4,'un',p('guidePlate'));pack('mechanics','Doc coupling, locks, hinges and mechanical retention','mechanicalPack');
 add('weigh','Load cells illustrative',4,'un',p('cell')); add('weigh','ADC HX711 illustrative',4,'un',p('hx'));
 add('depot','Removable bin/trolley panels (not 60 cm round drums)',Math.ceil(binM2*(1+w)/2.4),'chapa 2.4m²',p('binSheet')); add('depot','Bag holders, supports, access/handling hardware',l.n,'kit/bin',p('binHardware'));
 pack('structure','Fixers, sealing, corrosion finish','fixFinish');pack('structure','Reception hatch, locks, door hardware','frontGate');pack('structure','Internal guards material (outer enclosure counted once)','internalGuard');
 add('electrics','Actuator drivers (4 press+gate+eject+transport)',6+l.axes,'un',p('drv'));pack('electrics','Controller, electrical power/protection, wires/chain, auxiliary indicator','electronics');pack('electrics','Display, physical keypad/reader, HMI front integration','hmi');pack('safety','Safety-rated hardware contingency, guards interlocks/emergency/limit sensing','safety');
 // Shop cost applies to integrated fabrication including bins/closures, not separate duplicates per module.
 const shopH=(l.axes===2?[35,44,60]:[34,43,58])[i]+(expanded?[6,10,15][i]:0);
 add('services','External fabrication and assembly',shopH,'h',p('shop'));pack('services','Competent safety/engineering review and test services allowance','review');pack('logistics','Freight total to Bragança assumption','freight');
 const groups={};for(const a of rows) groups[a.cat]=(groups[a.cat]||0)+a.cost;
 const subtotal=rows.reduce((s,a)=>s+a.cost,0),reserve=subtotal*res,cash=subtotal+reserve,studentHours=[70,95,130][i]+(expanded?20:0),studentValue=studentHours*25;
 const geometric=l.n*.5*.5*hu*1000, head=l.n*.5*.5*.03*1000, usable=(geometric-head)*.75;
 return {layout:l.n===4?'piloto':l.axes===2?'fila':'matriz',expanded,scenario:scenarios[i],frameM:fmt(frameM),sheetM2:fmt(sheetM2),binM2:fmt(binM2),guideM:fmt(guideM),footprint:fmt(l.W*l.D),geometricL:fmt(geometric),usableL:fmt(usable),usableLrange:[fmt((geometric-head)*.60),fmt((geometric-head)*.90)],floorLperM2:fmt(usable/(l.W*l.D)),subtotal:fmt(subtotal),reserve:fmt(reserve),cash:fmt(cash),studentHours,studentValue,economic:fmt(cash+studentValue),cashPerUsefulL:fmt(cash/usable),cashPerUsefulLrange:[fmt(cash/((geometric-head)*.90)),fmt(cash/((geometric-head)*.60))],groups:Object.fromEntries(Object.entries(groups).map(([k,v])=>[k,fmt(v)])),rows};
}
for(const [name,l]of Object.entries(layouts))for(const expanded of[false,true])for(let i=0;i<3;i++){
 const s=budget(l,expanded,i); if(!process.argv.includes('--detail'))delete s.rows; console.log(JSON.stringify(s)); }
