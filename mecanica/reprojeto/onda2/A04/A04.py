"""A04/A10 Onda 2, geometric/mechanical proxy, not a physical simulation. Python stdlib.
No material properties measured; use only for concept rejection / test specification.
"""
from math import pi, sin, cos, radians, isclose
from itertools import product
m=25.; g=9.81
# geometry nominal; no CAD, thickness/tolerances/hinge details unknown
L=.40; H=.30; stroke_press=.05; spanx=.396; spany=.290
clear=[L/2-x*stroke_press/50-spany/2 for x,y in product(range(51),repeat=2)]
assert len(clear)==2601 and isclose(min(clear),.005)
assert L/2-stroke_press-spanx/2 < 0 # full-width crossing rejected
print('press_geometry',len(clear),'samples, min clearance',round(min(clear),5),'m; two full-width plates intersect')
# Lateral transfer nominal; full width passage; destination centers illustrative
outer=.44; gap=.02; inside=.02; binwidth=.50
for b in (1.23,1.78):
    near=b-binwidth/2; center=near-outer/2-gap
    initial=center-L/2; exit=center+L/2; end=near+inside
    assert isclose(near-exit,.04) and isclose(end-initial,.46)
    assert end< b+binwidth/2
    print('dock',round(b,3),'center',round(center,3),'gap to internal floor',round(near-exit,3),'sweep',round(end-initial,3))
# Door panel rotates up outwards around a horizontal axis; ignores thickness.
# z=0 floor, z_h=.32 m; θ=0 closed and 110 deg open. Envelope sampled.
points=[(.32*f/100*sin(radians(t)),.32-.32*f/100*cos(radians(t)))
        for t,f in product(range(111),range(101))]
assert min(z for x,z in points)>=0 and max(x for x,z in points)<=.320000001
assert max(z for x,z in points)>.42
print('door envelope outward',round(max(x for x,z in points),4),'above floor',round(max(z for x,z in points),4),'m before tolerance')
# Must not use these as actual safe forces: power and energy budgets only.
# 4 panels, 120 N each, 0.05 m; cap provisional and requires independent force validation.
Fj=120; W=4*Fj*stroke_press
Pwin=3*65*2*pi/60
eta_link=.60
for n in (50,65,80):
    Pout=3*n*2*pi/60*eta_link
    print('press rpm',n,'J closing',W,'power available W',round(Pout,2),'ideal minimum t closing',round(W/Pout,3))
# Gear ratio 12:1 illustrative constant Jacobian linkage spanning 60 degrees output.
# Both cap and trajectory must be established by test; no motor duty cycle proof.
theta=pi/3; reduction=12
Tload=4*Fj*stroke_press/theta
assert Tload>3*reduction*.60 # fixed ratio + 60deg + efficiency=0.60 insufficient! reject it
print('12:1 press torque at nominal eff',3*reduction*.60,'vs need',round(Tload,3),'Nm; rejected; 16:1 ideal output',3*16*.60)
assert 3*16*.60>Tload
for n in (50,65):
    tclose=60*(1/6)*16/n
    print('16:1',n,'rpm closing/return kinematic bound',round(2*tclose,3),'s')
# horizontal ejector nominal; gearmotor curves unknown, rated point used only.
T=5.4; rpm=107; r=.016; eta=.7
omega=rpm*2*pi/60; Pnom=T*omega; Fnom=eta*T/r; v=omega*r; s=.46
Fcap=200; assert Fnom>Fcap
print('ejector', 'nominal output W',round(Pnom,3),'ideal available traction N',round(Fnom,3),'speed',round(v,4),'m/s','sweep + return s',round(2*s/v,3),'cap J',round(Fcap*s,3))
# Force requested: bottom friction + 2 lateral residual normals + adhesion/bridges + mechanism drag + inertia
# Assumptions explicit, not empirical data. All cases 25kg. No gravity assistance credited.
scenarios=[('neutral',.2,0,0,20,.4),('adverse',.5,50,30,30,.4),('critical',.8,250,100,50,.4)]
for name,mu,N,Fbridge,drag,a in scenarios:
    F=mu*(m*g+2*N)+Fbridge+drag+m*a
    ok=F<=Fcap
    print('eject_scenario',name,round(F,3),'N', 'within provisional cap' if ok else 'BLOCK: safe fault, not success')
assert isclose((.2*m*g)+20+m*.4,79.05)
assert .5*(m*g+2*50)+30+30+m*.4>Fcap
# Interface with independent support pair: eccentric edge load can lift one guide.
F=Fcap; e=.19; b=.34
R1=F/2+F*e/b; R2=F/2-F*e/b
assert R2<0
print('pusher interface edge moment',round(F*e,3),'Nm; support reactions',round(R1,3),round(R2,3),'N; captive guide required')
# Same full load, compressed geometry only—not volume outcome / density.
print('nominal volume (L)',L*L*H*1000,'25kg avg minimum bulk density for fitting inside',round(25/(L*L*H),3),'kg/m3')
print('pusher nominal coverage',round(spanx*.29/(L*H)*100,3),'%; thin items may bypass')
