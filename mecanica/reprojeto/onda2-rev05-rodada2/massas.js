function massas(){
 // Triagem: números de erro hipotéticos, não especificação de balança.
 const eIn=0.05,eResidual=0.05,eBin=0.10; // kg; delta inclui duas leituras
 const cases=[
  {id:"nominal",mIn:25,res:0,dest:25,other:0,expected:true},
  {id:"wrong_destination",mIn:25,res:0,dest:0,other:25,expected:false},
  {id:"lost_between",mIn:25,res:0,dest:0,other:0,expected:false},
  {id:"adhered",mIn:25,res:1,dest:24,other:0,expected:false},
  {id:"mixed_bins",mIn:25,res:0,dest:24,other:1,expected:false},
  {id:"tiny_item_below_uncertainty",mIn:0.007,res:0,dest:.007,other:0,expected:false},
  {id:"small_remnant_below_uncertainty",mIn:25,res:.02,dest:24.98,other:0,expected:true}
 ];
 const out=cases.map(c=>{const residualOK=Math.abs(c.res)<=eResidual, otherOK=Math.abs(c.other)<=eBin, positive=c.dest-eBin>0, balanceOK=Math.abs(c.mIn-c.res-c.dest-c.other)<=eIn+eResidual+2*eBin, deliverOK=Math.abs(c.mIn-c.dest)<=eIn+eBin+eResidual;
 const pass=residualOK&&otherOK&&positive&&balanceOK&&deliverOK;if(pass!==c.expected)throw Error(c.id);return {...c,pass}});
 return {eIn,eResidual,eBin,output:out,conclusion:"Massa balanceada detecta contraprovas macroscópicas, mas pode aceitar resíduo pequeno abaixo da incerteza; não garante ausência de filme/fio ou destino físico. Usar inspeção/rota contida independente e calibrar, não creditar item abaixo da resolução sem procedimento validado."}
}
console.log(JSON.stringify(massas(),null,2));
