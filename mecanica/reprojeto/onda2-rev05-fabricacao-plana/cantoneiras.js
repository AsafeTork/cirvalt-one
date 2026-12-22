function paired(){
const b=25.4,t=3.18,E=2e5,L=600,P=500,A1=b*t,A2=A1,A3=t*t,A=A1+A2-A3;
const c=(A1*b/2+A2*t/2-A3*t/2)/A;
const ix=b*t**3/12+A1*(t/2-c)**2+t*b**3/12+A2*(b/2-c)**2-(t**4/12+A3*(t/2-c)**2);
const ixy=A1*(b/2-c)*(t/2-c)+A2*(t/2-c)*(b/2-c)-A3*(t/2-c)**2;
const imin=ix-Math.abs(ixy), pairIxx=2*ix,pairIyy=2*(ix+A*c*c), minPair=Math.min(pairIxx,pairIyy);
const v=(I)=>P*L**3/(48*E*I);
const forceMoment=P*L/4,stress=forceMoment*(b-c)/pairIxx;
return {simple:{A,centroid:c,Imin:imin,deflectionMm:v(imin)},pairedIdeal:{Ixx:pairIxx,Iyy:pairIyy,Imin:minPair,deflectionMm:v(minPair),stressMPa:stress},note:"Seção dupla em T ideal, conexão perfeita, carga central, sem torção, folgas, flambagem local, furos, juntas ou carga real. Não aprovado nem elimina ensaio."}
}
console.log(JSON.stringify(paired(),null,2));
