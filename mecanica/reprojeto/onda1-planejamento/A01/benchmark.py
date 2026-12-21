"""A01 qualification benchmark. Synthetic fixtures, not CIRVALT design selection."""
from itertools import product
from pathlib import Path
import csv
import math

REQS = {f'MEC-{i:02}' for i in range(1,39)} | {f'EST-{i:02}' for i in range(1,12)}
TYPES={r: ('M' if r=='MEC-10' else 'R') for r in REQS}
MANDATORY = ('payload_envelope','containment_release','isolated_reaction',
             'front_expansion','safe_failure','supply_new','budget')

def trace_ok(rows):
    seen = [r['id'] for r in rows]
    return set(seen)==REQS and len(seen)==len(REQS) and all(
        r.get('tipo')==TYPES[r['id']] and all(r.get(k,'').strip() for k in ('owner','gate','evidence','interface')) for r in rows)

def gate_status(gates):
    if set(gates)!=set(MANDATORY) or any(x not in ('PASS','FAIL','UNKNOWN') for x in gates.values()):
        return 'INVALID'
    if 'FAIL' in gates.values(): return 'REJECT'
    if 'UNKNOWN' in gates.values(): return 'BLOCKED'
    return 'ELIGIBLE_FOR_COMPARISON'

def budget(lo,hi,verified,complete):
    # integer centavos, conservative range, no duplicate accounting or missing items
    if type(lo) is not int or type(hi) is not int or lo<0 or hi<lo:
        return 'INVALID'
    if verified is not True or complete is not True: return 'UNKNOWN'
    if lo>350000: return 'FAIL'
    if hi>350000: return 'UNKNOWN'
    return 'PASS'

def pareto(a,b):
    """All costs to minimize, compare only if gates all pass. Unknown => block."""
    if len(a)!=len(b) or not a or any(not math.isfinite(v) or v<0 for v in (*a,*b)): raise ValueError
    return all(x<=y for x,y in zip(a,b)) and any(x<y for x,y in zip(a,b))

def close(a,b):
    return abs(a-b)<=1e-9

def reactions(loads, span):
    # Ideal simply supported fixture (not a CIRVALT component).
    if span<=0 or any(p<0 or not 0<=x<=span for p,x in loads): raise ValueError
    rb=sum(p*x for p,x in loads)/span
    ra=sum(p for p,x in loads)-rb
    return ra,rb

if __name__=='__main__':
    rows=list(csv.DictReader((Path(__file__).parent/'trace.csv').open(encoding='utf-8'),delimiter=';'))
    assert trace_ok(rows)
    assert not trace_ok(rows[:-1])
    assert not trace_ok(rows+[rows[0]])
    bad=[dict(r) for r in rows]; bad[0]['owner']=''; assert not trace_ok(bad)
    bad=[dict(r) for r in rows]; bad[0]['id']='MEC-99'; assert not trace_ok(bad)
    bad=[dict(r) for r in rows]; next(r for r in bad if r['id']=='MEC-10')['tipo']='R'; assert not trace_ok(bad)
    bad=[dict(r) for r in rows]; next(r for r in bad if r['id']=='MEC-09')['tipo']='M'; assert not trace_ok(bad)
    bad=[dict(r) for r in rows]; del bad[0]['tipo']; assert not trace_ok(bad)
    assert sum(r['tipo']=='R' for r in rows)==48 and sum(r['tipo']=='M' for r in rows)==1
    print('Trace: 49/49 IDs (48 R, 1 M); seven negative mutations detected')

    # Oracle derived combinatorially in advance: all-pass 1, no-fail with unknown
    # 2**7-1=127, any fail 3**7-2**7=2059. No product judged viable.
    counts={k:0 for k in ('ELIGIBLE_FOR_COMPARISON','BLOCKED','REJECT')}
    for states in product(('PASS','FAIL','UNKNOWN'), repeat=len(MANDATORY)):
        counts[gate_status(dict(zip(MANDATORY,states)))]+=1
    assert counts=={'ELIGIBLE_FOR_COMPARISON':1,'BLOCKED':127,'REJECT':2059}
    assert gate_status({})=='INVALID'
    assert gate_status(dict.fromkeys(MANDATORY,'yes'))=='INVALID'
    assert gate_status(dict.fromkeys(MANDATORY,'PASS')|{'extra':'PASS'})=='INVALID'
    print('Gate:',counts,'and 3 invalid cases detected')

    tests = ((300000,350000,True,True,'PASS'),(350000,350000,True,True,'PASS'),
             (350001,350001,True,True,'FAIL'),(320000,350001,True,True,'UNKNOWN'),
             (100,300000,False,True,'UNKNOWN'),(100,300000,True,False,'UNKNOWN'),
             (300000,299999,True,True,'INVALID'),(-1,20,True,True,'INVALID'),
             (100,300000,'yes',True,'UNKNOWN'),(100,300000,True,1,'UNKNOWN'))
    for lo,hi,v,c,ref in tests: assert budget(lo,hi,v,c)==ref
    print('Budget: 10/10 boundaries, incomplete inputs and range checks')

    # Three toy vectors: exact inputs, lower is preferable. No scoring weights.
    # [BRL, s, footprint cm²]: A=(3200,18,12000), B=(3300,19,13000),
    # C=(3000,20,14000). A dominates B only; C is incomparable with A/B.
    toy={'A':(3200,18,12000),'B':(3300,19,13000),'C':(3000,20,14000)}
    actual={(i,j) for i in toy for j in toy if pareto(toy[i],toy[j])}
    assert actual=={('A','B')}
    print('Toy Pareto: A dominates B only; A/C incomparable; no selection')

    # Reference values from moments around two supports: P*x = Rb*L;
    # load includes only 25 kg plus illustrative 5 kg tare, L=1 m.
    p=30*9.81
    for x,ref in ((0.5,(147.15,147.15)),(.25,(220.725,73.575)),(.75,(73.575,220.725)),(0,(294.3,0)),(1,(0,294.3))):
        ra,rb=reactions([(p,x)],1)
        assert close(ra,ref[0]) and close(rb,ref[1])
        assert close(ra+rb,p) and close(rb,p*x)
    # independent distributed symmetry and force balance
    ra,rb=reactions([(49.05,.25),(245.25,.75)],1)
    assert close(ra,98.10) and close(rb,196.20)
    assert close(ra+rb,p)
    print('Analytical mechanics: 6/6 ideal equilibrium examples (N)')
