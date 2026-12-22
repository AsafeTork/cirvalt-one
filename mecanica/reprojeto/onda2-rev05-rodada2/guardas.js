function guardas(){
 let states=0,single=0,oneBad=0,twoBad=0,multiTwoBad=0;
 for(let n=0;n<128;n++){
 const [w1,w2,f1,f2,r,fr1,fr2]=Array.from({length:7},(_,i)=>!!(n&(1<<i)));
 const danger=(w1&&w2)||r,feedback=(!w1||f1)&&(!w2||f2),u1=feedback&&(!r||fr1),u2=u1&&(!r||fr2),isSingle=[w1,w2,f1,f2,fr1,fr2].filter(Boolean).length<=1;
 states++;if(isSingle){single++;if(danger&&u1)oneBad++;if(danger&&u2)twoBad++}else if(danger&&u2)multiTwoBad++;
 }
 const g=(b)=>{const a=300,ea=20,eb=30,margin=b-a-ea-eb;let count=0;for(let x=0;x<=1000;x++)if(x<=a+ea&&x>=b-eb)count++;return {marginCm:margin/100,doubleOpenSamples:count}};
 const geom=[g(450),g(340),g(350)];if(single!==14||oneBad!==1||twoBad!==0||multiTwoBad!==13||geom[0].doubleOpenSamples!==0||geom[1].doubleOpenSamples!==11||geom[2].doubleOpenSamples!==1)throw Error("mismatch");
 return {states,single,oneBad,twoBad,multiTwoBad,geom,warning:"Modelos lógicos e intervalos didáticos, não segurança física, categoria, PL ou dimensionamento. Duas verificações não garantem independência; falhas comuns e tempo não incluídos."};
}
console.log(JSON.stringify(guardas(),null,2));
