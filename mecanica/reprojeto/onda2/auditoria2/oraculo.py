#!/usr/bin/env python3
"""Independent A15 analytic/didactic screening, not CAD/simulation or manufacture."""
from math import pi, cos, sin, hypot, sqrt, isclose
from decimal import Decimal as D
from fractions import Fraction as F
from itertools import product
# Criteria set before run: arc-chord numerical path converges to analytic length
# within 1e-5 m at 200 samples per arc; catch envelope, direction and unknowns;
# exact Decimal price conditional arithmetic; independent beam/fault-tree checks.
r=.08
half_tray=.22
half_bin=.25
g=9.81
def path(height, stop):
    h=height
    assert h>=2*r and stop>=.50+2*r
    q=[(0.,.80),(.50,.80)]
    n=200
    q += [(.50+r*sin(pi/2*i/n),.80+r*(1-cos(pi/2*i/n))) for i in range(1,n+1)]
    q.append((.50+r,.80+h-r))
    q += [(.50+r+r*(1-cos(pi/2*i/n)),.80+h-r+r*sin(pi/2*i/n)) for i in range(1,n+1)]
    q.append((stop,.80+h))
    numerical=sum(hypot(x1-x0,z1-z0) for (x0,z0),(x1,z1) in zip(q,q[1:]))
    analytic=stop+h+(pi-4)*r
    assert abs(numerical-analytic)<1e-5
    return q,analytic,numerical

def tmin(d,v,a=.5):
    # point mass, starts & finishes at rest, speed cap, tangential accel only
    return d/v+v/a if d>=v*v/a else 2*sqrt(d/a)
for bins in (2,3):
    centers=[1.23,.0,.0]; centers=[1.23+.55*i for i in range(bins)]
    d_gab = 2.10 if bins==2 else 2.65
    left=-half_tray; right=centers[-1]+half_bin
    required=right-left
    # Mutant: pretending x=0 front while tray's initial x extends to -0.22
    assert required>d_gab
    print(f'GEOM {bins} bins: minimum D={required:.2f} m bare envelopes; quoted D={d_gab:.2f}; deficit={required-d_gab:.2f} m')
    for h in (.20,.60):
        lip=.70+h
        for centered in (True,False):
            stop=centers[-1] if centered else centers[-1]-half_bin-half_tray
            q,length,numerical=path(h,stop)
            # strict rectangular overlap with first bin (interior bins only).
            # no carriage rotation, tray body only; z is underside assumption.
            lips=[(.70+h,c-half_bin,c+half_bin) for c in centers]
            cmin=min(z-b for x,z in q for b,lft,rgt in lips if min(x+half_tray,rgt)>max(x-half_tray,lft))
            assert cmin>0
            print(f'PATH {bins} bins h={h:.2f} centered={centered} stop={stop:.2f}: L={length:.6f} m, error={abs(length-numerical):.8f} nominal min tray-to-bin lip clearance={cmin:.3f}')
            for v in (.20,.30,.40):
                t=2*tmin(length,v)
                print(f' TIME v={v:.2f}, a=.5: transport={t:.2f}s, other allowance @20s={20-t:.2f}s, centripetal={v*v/r:.3f}m/s²')
# full rectangular item 0.40 width, translated without tipping:
item_l,item_r=.22,.62
assert not (-half_bin<=item_l and item_r<=half_bin)
y_shift=half_bin+half_tray
combined_width=.50+.44
assert combined_width>.70
print(f'DISCHARGE transverse centered: [0.22,0.62] is not inside [-.25,.25]; offset bare width={combined_width:.2f} m > .70')
# longitudinal adjacent placement, item interval within bin (kinematic final state only)
for c in (1.23,1.78,2.33):
    tray_center=c-half_bin-half_tray
    door=tray_center+half_tray
    assert isclose(door,c-half_bin)
    assert door+.40<c+half_bin
print('DISCHARGE longitudinal adjacent: end projection fits by 0.10m; falling trajectory, contact, pusher, sealing not checked')
# electrical minimal cut sets: alternative independent Cartesian product
paths=({'S1','L1','K1'},{'S2','L2','K2'})
population=[set(k for k,p in zip(('S1','L1','K1','S2','L2','K2'),flags) if p) for flags in product((False,True),repeat=6)]
cuts=[{l,r} for l,r in product(*paths)]
assert len(cuts)==9
assert sum(any(c<=f for c in cuts) for f in population)==49
# beam oracle pure rational mm for published hypothetical beam; no safety proof
b=F(30);t=F(15,10);L=F(660);P=F(3924,10);E=F(200000)
I=(b**4-(b-2*t)**4)/12
stress=P*L*b/(8*I)
delta=P*L**3/(48*E*I)
assert abs(float(stress)-41.84)<.01 and abs(float(delta)-.506)<.001
print(f'SECTION/FAULT oracles: 30×30×1.5 mm I={float(I):.3f} mm4, sigma={float(stress):.3f} MPa, delta={float(delta):.6f} mm; 49 of 64 electrical abstract unsafe combinations.')
# Gravity and peak mechanical power lower bound for chosen mass+tara hypotheses
for m in (25,33,40):
    print(f'ENERGY m={m}: dU 20/60cm={m*g*.2:.2f}/{m*g*.6:.2f}J; mech vertical 0.30m/s={m*g*.30:.2f}W (ignores friction, acceleration, efficiency)')
# Conditional partial subtotal not a universal lower bound across architecture.
items={'3 bars 30x30':D('92.58')*3,'3 bars 20x20':D('42.64')*3,'6 sheets':D('89.50')*6,
       'fasteners paint doors provis':D('140'),'bins provis':D('200'),
       'drive candidate':D('670.24'),'relay candidate':D('468.71'),'monitor advertised':D('241.89'),
       'power candidate':D('80'),'reserve':D('200')}
subtotal=sum(items.values()); remaining=D('3500')-subtotal
assert subtotal==D('2943.50') and remaining==D('556.50'),(subtotal,remaining)
print('CONDITIONAL partial subtotal',subtotal,'remaining cap',remaining,'before guide/drive train, press/pusher, weighing, controls/safety remainder, fabrication, shipping, etc.')
print('A15 PASS scoped arithmetic; no integrated architecture approval.')
# A04 updated 2 cm external gap changes stop: x74/129, swept stroke .46m.
# Compare selected illustrative actuator/gear speed, sequential phases;
# A04 nominal press 16:1, 65rpm => two strokes of 60° output.
press_t=2*60*(1/6)*16/65
eject_v=107*2*pi/60*.016
eject_t=2*.46/eject_v
print('A04 updated stop x=1.29m; optimistic phase sums:')
for h,v in product((.20,.60),(.30,.40)):
    _,L,_=path(h,1.29)
    travel=2*tmin(L,v)
    print(f'h={h} v={v} L={L:.6f} travel={travel:.3f} press={press_t:.3f} eject={eject_t:.3f} lower-scenario={travel+press_t+eject_t:.3f} s')
    # These sums are not universal minima; phases assumed sequential and speeds nominal.
assert press_t+eject_t+2*tmin(path(.60,1.29)[1],.4)>20
# A04 adverse force oracle using Decimal and explicit force terms.
force_adverse=D('.5')*(D('25')*D('9.81')+D('100'))+D(30)+D(30)+D('25')*D('.4')
force_critical=D('.8')*(D('25')*D('9.81')+D('500'))+D(100)+D(50)+D('25')*D('.4')
assert force_adverse==D('242.625') and force_critical==D('756.2')
print('A04 independent force scenario',force_adverse,force_critical,'N > 200N provisional cap (blocks, no completion).')
