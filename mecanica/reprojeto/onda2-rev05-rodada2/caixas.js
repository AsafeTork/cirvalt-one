function caixas(){
 const block=[40,40,30],perms=[[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]];
 const types=[{id:"56L-outer",size:[60,40,24],kind:"external",price:46.74},{id:"CN6435",size:[56.5,36.5,33.75],kind:"internal",price:null},{id:"CN90F",size:[64,42,36.3],kind:"internal",price:259.2},{id:"supported-bag-frame",size:[45,45,40],kind:"concept",price:null}];
 const result=types.map(t=>({...t,fit:perms.some(p=>p.every((j,i)=>block[j]<=t.size[i])),minMargAlongOrdered:t.size.map((n,i)=>+(n-block[i]).toFixed(2))}));
 const bag={flatWidthCm:95,circumferenceNominalCm:190,squarePerimeterCm:180,slackNominalCm:10,grossFrameLiters:45*45*40/1000,impactEnergy25kgDrop20cm:25*9.81*.2,load25kgN:25*9.81};
 if(result[0].fit||result[1].fit||!result[2].fit||!result[3].fit)throw Error("geometry");
 return {block,result,bag,limit:"Só encaixe ortogonal nominal; não garante fundo afunilado, tolerâncias, abertura, saco folgado, inserção com resíduos nem resistência. CN90F tem preço, não ficha de carga. Saco requer suporte integral, retirada sem levantamento e ensaio."}
}
console.log(JSON.stringify(caixas(),null,2));
