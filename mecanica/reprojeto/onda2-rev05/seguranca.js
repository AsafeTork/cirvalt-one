function audit(){
 const out={}; for(const N of [14,5,16]){let pass=0;const falsePos=Array(N).fill(0);for(let n=0;n<2**N;n++){const bits=Array.from({length:N},(_,i)=>!!(n&(1<<i)));const ref=bits.every(Boolean);if(ref)pass++;for(let i=0;i<N;i++){if(!ref&&bits.filter((_,j)=>i!==j).every(Boolean))falsePos[i]++}}if(pass!==1||falsePos.some(v=>v!==1))throw Error("audit");out[N]={vectors:2**N,pass,mutants:falsePos.length,falsePos};}return out
}
console.log(JSON.stringify(audit(),null,2));
