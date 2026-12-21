#!/usr/bin/env python3
"""A13/A16, didactic fault tree and drop energy, NOT machine control or safety PL.
Prespecified acceptance: 0 single independent channel faults retain hazardous power;
9 of the 15 pairs of six channel-specific faults can retain power;
49/64 total combinations retain power (each has at least one fault in each channel).
Common-cause challenge must expose unsafe scenarios (not hide them).
Mechanical model: no single independent fault creates uncontained descent when
both a power-off primary brake and independently acting anti-fall device are present.
Energy method checked against closed-form Newton work/energy (<=1e-9 N rel).
No model implies a real component or mechanism is safe.
"""
from itertools import product, combinations
from math import sqrt, isclose
from collections import Counter

def retains_power(faults):
    # Hazard demand exists; independent electrical paths ideally interrupt in series.
    p1 = any(x in faults for x in ('S1','L1','K1'))
    p2 = any(x in faults for x in ('S2','L2','K2'))
    return p1 and p2
names=('S1','S2','L1','L2','K1','K2')
counts=Counter(); minimal=[]
for bits in product((False,True),repeat=6):
    f={x for x,b in zip(names,bits) if b}
    if retains_power(f):
        counts[len(f)] += 1
        if not any(retains_power(f-{x}) for x in f): minimal.append(sorted(f))
assert counts[0]==0 and counts[1]==0 and counts[2]==9 and sum(counts.values())==49
assert len(minimal)==9
print('Electrical abstract: 64 combos; dangerous-power combos',dict(counts),'minimal cut sets',sorted(minimal))
# Common cause counterexamples, not independent single faults
assert retains_power({'S1','S2'}) and retains_power({'L1','L2'})
print('Common-cause guard actuator bypass or common logic corruption can defeat both paths; unmodeled power bridge also unsafe.')

def drop_uncontained(faults):
    # In an undocked phase, loss of commanded drive OR transmission rupture can
    # release load. Primary brake holds only if drive path is intact.
    drive_lost='P' in faults; transmission_failed='T' in faults
    primary_holds=(not transmission_failed and (not drive_lost or 'B' not in faults))
    secondary_holds='C' not in faults
    return not primary_holds and not secondary_holds
mn=('P','T','B','C'); mmin=[]; distinct=0
for bits in product((False,True),repeat=4):
    f={x for x,b in zip(mn,bits) if b}
    if drop_uncontained(f):
        distinct+=1
        if not any(drop_uncontained(f-{x}) for x in f): mmin.append(sorted(f))
assert sorted(mmin)==[['B','C','P'],['C','T']] and distinct==5
assert not any(drop_uncontained({x}) for x in mn)
print('Mechanical abstract: 16 combos, uncontained',distinct,'minimal cut sets',sorted(mmin))
print('Shared support rupture defeats model independence; physical anti-fall response during powered descent still must be demonstrated.')
# Mutations: unsafe designs must be rejected.
assert drop_uncontained({'T','C'}) # no independent catch (C) + transmission single failure in that design
assert not drop_uncontained({'P'}) # primary and catch both healthy, power loss safe in ideal model
assert drop_uncontained({'P','B','C'}) # no protection after primary hold failure and catch gone
print('Mutation: motor-shaft brake only cannot stop carriage after traction break.')
# Didactic worst-case gravity vertical component, force average only; no size/rating selection.
g=9.81; results=[]
for m,v,h,s in product((30.,35.,40.,45.),(0.,.25,.5),(.005,.02,.05),(.005,.02)):
    v_impact=sqrt(v*v+2*g*h)
    f=m*g+m*v_impact*v_impact/(2*s)
    e0=.5*m*v*v+m*g*h
    ref=(e0+m*g*s)/s
    assert isclose(f,ref,rel_tol=1e-9)
    results.append((f,m,v,h,s,e0))
assert len(results)==72
for item in [min(results),max(results)]: print('ForceN,mkg,v_ms,h_m,s_m,Epre_J',tuple(round(v,5) for v in item))
for x in results:
    if x[1:5]==(40.,.25,.02,.005): print('Representative',tuple(round(v,5) for v in x))
print('Potential energy over 0.2/0.6m, 40kg:',40*g*.2,40*g*.6,'J')
print('PASS scoped arithmetic and fault tree; force peaks, real catch, timing, PL and wiring remain unknown.')
