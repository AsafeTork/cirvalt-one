const phases=["TRANSPORT","PRESS","DISCHARGE","RETURN"];
const states=["LOCKED","READY",...phases,"SERVICE","SERVICE_FAULT"];
const acts=["NONE","RESET","START","NEXT","SERVICE","EXIT"];
const keys=["power","net","guard","estopClear","diag","position","massOK","materialOK","binOK","home","done","isolation"];
const active=s=>phases.includes(s);
const permissive=x=>keys.slice(0,9).every(k=>x[k])&&!x.isolation;
const serviceSafe=x=>x.isolation&&!x.power;
function step(s,a,x,mut=""){
  if(s==="SERVICE_FAULT") return a==="SERVICE"&&serviceSafe(x)?"SERVICE":"SERVICE_FAULT";
  if(s==="SERVICE") return !serviceSafe(x)?"SERVICE_FAULT":a==="EXIT"?"LOCKED":"SERVICE";
  if(a==="SERVICE") return !active(s)&&serviceSafe(x)?"SERVICE":"LOCKED";
  if(!(mut==="ignoreGuard" ? keys.slice(0,9).filter(k=>k!=="guard").every(k=>x[k])&&!x.isolation : permissive(x)))return "LOCKED";
  if(s==="LOCKED") return a==="RESET"&&x.home?(mut==="resetStarts"?"TRANSPORT":"READY"):"LOCKED";
  if(s==="READY") return !x.home?"LOCKED":a==="START"?"TRANSPORT":"READY";
  if(a==="NEXT"&&x.done){if(s==="RETURN")return x.home?"READY":"LOCKED";return phases[phases.indexOf(s)+1]}
  return s;
}
function run(mut=""){
 let cases=0,enabled=0,errors=[],singleFaults=0,serviceCases=0;
 for(const s of states)for(const a of acts)for(let bits=0;bits<2**keys.length;bits++){
  const x=Object.fromEntries(keys.map((k,i)=>[k,Boolean(bits & (1<<i))]));
  const t=step(s,a,x,mut), motion=active(t);cases++;enabled+=Number(motion);
  if(active(s)&&a==="NONE"&&keys.slice(0,9).filter(k=>!x[k]).length===1&&!x.isolation&&x.home&&x.done){singleFaults++;if(t!=="LOCKED")errors.push("single fault "+s)}
  if(t==="SERVICE"&&s!=="SERVICE")serviceCases++;
  if(t==="SERVICE"&&(!x.isolation||x.power||active(s)))errors.push("unsafe service");
  if(s==="SERVICE"&&(!x.isolation||x.power)&&t!=="SERVICE_FAULT")errors.push("loss of isolation not locked");
  if(s==="SERVICE_FAULT"&&t!=="SERVICE_FAULT"&&!(a==="SERVICE"&&x.isolation&&!x.power&&t==="SERVICE"))errors.push("unsafe service recovery");
  if(motion&&(!keys.slice(0,9).every(k=>x[k])||x.isolation))errors.push("unsafe "+s+" "+a+" "+bits);
  if(!active(s)&&motion&&!(s==="READY"&&a==="START"&&x.home))errors.push("unexpected start "+s+" "+a);
  if(s==="SERVICE"&&!["SERVICE","LOCKED","SERVICE_FAULT"].includes(t))errors.push("service exit");
  if(active(s)&&active(t)&&t!==s&&!(a==="NEXT"&&x.done&&phases.indexOf(t)===phases.indexOf(s)+1))errors.push("phase bypass");
 }
 return {cases,enabled,singleFaults,serviceCases,violations:errors.length,first:errors[0]||null}
}
const base=run(),mut_ignoreGuard=run("ignoreGuard"),mut_resetStarts=run("resetStarts");
console.log(JSON.stringify({base,mut_ignoreGuard,mut_resetStarts},null,2));
if(base.violations||!mut_ignoreGuard.violations||!mut_resetStarts.violations)throw Error("benchmark criteria");
let s="LOCKED";const x=Object.fromEntries(keys.map(k=>[k,true]));x.isolation=false;
const trace=[];for(const [a,patch] of [["START",{}],["RESET",{}],["START",{}],["NEXT",{}],["NONE",{power:false}],["START",{power:true}],["RESET",{}],["START",{}],["NEXT",{}],["NEXT",{}],["NEXT",{}],["NEXT",{}],["SERVICE",{isolation:true,power:false}],["NONE",{isolation:false}],["START",{power:true}],["EXIT",{}],["NONE",{isolation:true,power:false}],["SERVICE",{}],["EXIT",{}],["START",{power:true,isolation:false}],["RESET",{}]]){Object.assign(x,patch);s=step(s,a,x);trace.push(a+":"+s)}console.log(trace.join(" | "));
