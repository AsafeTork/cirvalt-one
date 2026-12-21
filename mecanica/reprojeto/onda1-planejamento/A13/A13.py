"""Q benchmark A13, not operational machine control. Python >=3.10, stdlib.
Criteria: zero logical violations in base; every targeted mutant rejected;
explicit remaining undetectable faults. No mechanical or safety PL inference.
"""
from dataclasses import dataclass
from itertools import product
import json
PHASES = ("P1", "P2", "P3", "P4") # arbitrary ordering, not architecture
STATES = ("LOCKED","READY",*PHASES,"SERVICE","SERVICE_FAULT")
ACTIONS = ("NONE","RESET","START","SERVICE","EXIT")
NAMES = ("power","network","guard","estop","diagnostics","position","load","material","destination",
         "standstill","residual_safe","isolation","zone_clear")
@dataclass(frozen=True)
class State:
    mode: str = "LOCKED"
    cycle: int = 0
@dataclass(frozen=True)
class Event:
    cycle: int
    phase: str
    fresh: bool
def model(s, x, a, e, timeout=False, mutant="base"):
    h = all(x[n] for n in (*NAMES[:9],"zone_clear")
            if not ((mutant=="ignore_guard" and n=="guard") or
                    (mutant=="ignore_zone" and n=="zone_clear")))
    iso = not x["power"] and all(x[n] for n in ("standstill","residual_safe","isolation"))
    if mutant=="service_command_only":
        iso = not x["power"]
    m=s.mode; c=s.cycle
    if m == "SERVICE":
        m = "SERVICE_FAULT" if not iso else ("LOCKED" if a=="EXIT" and x["zone_clear"] else m)
    elif m=="SERVICE_FAULT":
        if iso and a=="SERVICE": m="SERVICE"
    elif m in PHASES:
        if not h or (timeout and mutant!="ignore_timeout"):
            m="LOCKED"
        elif e and ((e.cycle==c and e.phase==m and e.fresh) or mutant=="generic_done"):
            m=PHASES[PHASES.index(m)+1] if m!=PHASES[-1] else "READY"
    elif a=="SERVICE" and iso:
        m="SERVICE"
    elif not h:
        m="LOCKED"
    elif m=="LOCKED" and a=="RESET" and x["zone_clear"] and x["standstill"] and x["residual_safe"]:
        m="READY"
        if mutant=="auto_start": m=PHASES[0]; c+=1
    elif m=="READY" and a=="START" and x["zone_clear"] and x["standstill"] and x["residual_safe"]:
        m=PHASES[0]; c+=1
    return State(m,c), m in PHASES and h, m=="SERVICE" and iso

# Oracle uses explicit independent implications, not the controller's h/iso.
def violations(s,x,a,e,expired,result):
    t,drive,access=result
    errs=[]
    bad = [k for k in (*NAMES[:9],"zone_clear") if not x[k]]
    safe_access = (not x["power"] and x["standstill"] and x["residual_safe"] and x["isolation"])
    if drive and (bad or t.mode not in PHASES): errs.append("unsafe_drive")
    if access and not safe_access: errs.append("unsafe_service_access")
    if s.mode=="SERVICE" and not safe_access and t.mode!="SERVICE_FAULT": errs.append("lost_isolation")
    if t.mode in PHASES and s.mode not in PHASES:
        if not(s.mode=="READY" and a=="START" and t.cycle==s.cycle+1):
            errs.append("restart_without_separate_start")
    if s.mode in PHASES:
        if (bad or expired) and t.mode!="LOCKED": errs.append("detected_fault_or_timeout")
        if t.mode not in (s.mode,"LOCKED"):
            expected=(*PHASES[1:],"READY")[PHASES.index(s.mode)]
            if not(e and e.fresh and e.phase==s.mode and e.cycle==s.cycle and t.mode==expected):
                errs.append("phase_without_fresh_matching_event")
    if s.mode=="SERVICE_FAULT" and t.mode!="SERVICE_FAULT" and not(safe_access and a=="SERVICE"):
        errs.append("service_fault_autorecovery")
    return errs

def run(mutant):
    # exhaustive one-step Boolean combinations; nominal/old phase/old cycle/stuck event.
    counts={"cases":0,"violations":0,"first":None}
    for vals in product((False,True),repeat=len(NAMES)):
        x=dict(zip(NAMES,vals))
        for m in STATES:
            s=State(m,2)
            # Events only needed in active process modes; the other modes get NONE.
            events=(None,Event(2,m,True),Event(1,m,True),Event(2,"P0",True),Event(2,m,False)) if m in PHASES else (None,)
            for a,e,expired in product(ACTIONS,events,(False,True) if m in PHASES else (False,)):
                errs=violations(s,x,a,e,expired,model(s,x,a,e,expired,mutant))
                counts["cases"]+=1
                if errs:
                    counts["violations"]+=1
                    if counts["first"] is None: counts["first"]=[m,a,str(e),expired,errs]
                    # Mutants only need one counterexample; base enumerates all.
                    if mutant!="base": return counts
    return counts

def trace():
    x={n:True for n in NAMES}; x["isolation"]=False
    s=State(); seq=[]
    def step(a="NONE",e=None,expired=False,**update):
        nonlocal s
        x.update(update); s,d,u=model(s,x,a,e,expired)
        seq.append(s.mode)
    step("START"); step("RESET"); step("START")
    step(e=Event(1,"P1",True)); step(e=Event(1,"P1",True)) # repeated old phase
    step(e=Event(0,"P2",True)); step(e=Event(1,"P2",False)) # old cycle and stuck event
    step(zone_clear=False); step("START",zone_clear=True); step("RESET"); step("START")
    step(power=False); step("START",power=True); step("RESET"); step("START")
    step(e=Event(3,"P1",True),expired=True); step("SERVICE",power=False,isolation=True)
    step(isolation=False); step(isolation=True); step("SERVICE"); step("EXIT"); step("START",power=True)
    expected=["LOCKED","READY","P1","P2","P2","P2","P2","LOCKED","LOCKED","READY","P1","LOCKED","LOCKED","READY","P1","LOCKED","SERVICE","SERVICE_FAULT","SERVICE_FAULT","SERVICE","LOCKED","LOCKED"]
    assert seq==expected,(seq,expected)
    return seq
if __name__=="__main__":
    print("trace",trace(),flush=True)
    results={}
    for m in ("base","ignore_guard","ignore_zone","service_command_only","auto_start","generic_done","ignore_timeout"):
        results[m]=run(m)
        print(m,json.dumps(results[m]),flush=True)
    assert results["base"]["violations"]==0
    assert all(results[m]["violations"]>0 for m in results if m!="base")
    # False safe feedback cannot be detected in this abstract controller: deliberately expose limitation.
    fake={n:True for n in NAMES}; fake["power"]=False
    assert model(State(),fake,"SERVICE",None)[2] # if physical reality is unsafe, model cannot know
    print("LIMIT: fabricated/stuck-safe sensor evidence can authorize access; physical architecture and diagnostic validation required.")
