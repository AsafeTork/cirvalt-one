#!/usr/bin/env python3
"""Benchmarks A05-B02..04. Python standard library; didactic specimens only."""
from itertools import product
from math import isclose
import json

# B02: 2^4 corner enumeration computes absolute dimensions independently.
corners=[]
for opening,insert,alpha,dT in product((49.98,50.02),(49.88,49.92),(150e-6,230e-6),(0,40)):
    gap=opening*(1+16e-6*dT)-insert*(1+alpha*dT)
    corners.append((gap,opening,insert,alpha,dT))
worst=min(corners)
best=max(corners)
# Reference: base clearance + differential elongation.
expected_min=0.06+(49.98*16e-6-49.92*230e-6)*40
expected_max=0.14
assert abs(worst[0]-expected_min)<=1e-10
assert abs(best[0]-expected_max)<=1e-10
assert worst[0]<0<best[0]
assert min(o-i for _,o,i,_,_ in corners)>0
print(json.dumps(dict(benchmark="B02",corners=len(corners),min_clearance_cm=worst[0],max_clearance_cm=best[0],reference_min_cm=expected_min,mutation_hidden=True)))

# B03: cross-section strip integration against analytic reference.
density=7.9
width=length=10
thickness_initial=0.2
lost_mass=7.9
lost_thickness=lost_mass/density/(width*length)
h=thickness_initial-lost_thickness
I0=width*thickness_initial**3/12
Iref=width*h**3/12
errors=[]
for n in (10,40,160):
    dz=h/n
    I=sum(width*dz*(-h/2+(i+0.5)*dz)**2 for i in range(n))
    errors.append(100*abs(I/Iref-1))
assert abs(h-.19)<=1e-12
assert abs(Iref/I0-.857375)<=1e-12
sigma_ratio=(thickness_initial/h)**2
assert abs(sigma_ratio-1.1080332409972298)<=1e-12
assert errors[0]>errors[1]>errors[2] and errors[1]<.1
assert abs(I0/Iref-1)>.1 # mutant fails numeric criteria
print(json.dumps(dict(benchmark="B03",remaining_thickness_cm=h,EI_ratio=Iref/I0,stress_ratio=sigma_ratio,integration_error_percent=errors,mutation_detected=True)))

# B04: return-mapping for uniaxial perfect plasticity.
E=200000 # MPa
fy=200
strain=(0,.0005,.001,.002,.001)
epsp=0
stress=[]
plastic=[]
for eps in strain:
    trial=E*(eps-epsp)
    sig=max(-fy,min(fy,trial))
    epsp=eps-sig/E
    stress.append(sig)
    plastic.append(epsp)
assert all(abs(a-b)<=1e-8 for a,b in zip(stress,(0,100,200,200,0)))
assert all(abs(a-b)<=1e-12 for a,b in zip(plastic,(0,0,0,.001,.001)))
assert E*max(strain)>fy # mutant fails peak criterion
print(json.dumps(dict(benchmark="B04",stress_MPa=stress,plastic_strain=plastic,mutation_detected=True)))
print("A05: 3/3 didactic numerical checks passed; no physical validation or qualification decision.")
