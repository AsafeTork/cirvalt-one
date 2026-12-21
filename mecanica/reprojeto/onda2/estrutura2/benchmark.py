from math import pi, ceil, isclose
from fractions import Fraction as F
# criteria before run: a beam solution exact within 0.1% of midpoint numerical work integration;
# Euler buckling scaling ratio; tipping moment sums equal independently computed support reactions;
# area/volume dimensions and costs count only full sheets/bars.
E=200e9; rho=7850; g=9.81

def section(b,t):
    return (b*b-(b-2*t)**2,(b**4-(b-2*t)**4)/12)

def beam(P,L,b,t):
    A,I=section(b,t)
    stress=P*L*b/(8*I)
    delta=P*L**3/(48*E*I)
    # unit virtual load moment m=x/2 on 0..L/2, M=P*x/2; integrate 2 halves
    n=1000; dx=L/(2*n)
    numeric=2*sum(P*((i+.5)*dx)**2/(4*E*I)*dx for i in range(n))
    assert abs(numeric/delta-1)<.001
    return stress/1e6,delta*1000,numeric*1000
# benchmark reference solid rectangle I independent rational area of discretized strips
for b,t in [(.02,.0012),(.03,.0015)]:
    A,I=section(b,t)
    n=10000; dx=b/n; a=0.; Im=0.
    for i in range(n):
        x=-b/2+(i+.5)*dx
        width=b if abs(x)>(b/2-t) else 2*t
        a+=width*dx; Im+=width*dx*x*x
    assert abs(a/A-1)<.002 and abs(Im/I-1)<.002
    Pcr=pi*pi*E*I/(1.86**2)
    Pcr2=pi*pi*E*I/(.93**2)
    assert isclose(Pcr2/Pcr,4)
    print('section_mm',b*1000,t*1000,'kg_per_m',A*rho,'I_mm4',I*1e12,'Euler_pin_1.86m_N',Pcr)
# hypothetical load 40 kg moving gross; 2x dynamic factor sensitivity, not safety factor
for L in [.55,.66,.95]:
    for P in [40*g,2*40*g]:
        for b,t in [(.02,.0012),(.03,.0015)]:
            s,d,dn=beam(P,L,b,t)
            print(f'beam_L={L:.2f}_P={P:.1f}_b={b:.2f}: sigma={s:.2f} MPa delta={d:.3f} mm, numeric={dn:.3f}')
# tipping reference, unanchored empty 50kg, symmetric CG at width center; force 150N at 1.5m illustrative
W=.70; m=50; Fh=150; h=1.5
N=m*g; M=Fh*h
r1=N/2-M/W; r2=N/2+M/W
assert abs((r2-r1)*W/2-M)<1e-10 and abs(r1+r2-N)<1e-10
assert r1<0  # overturns in this didactic case
print('tipping_example_Nm',N*W/2,M,'reactions_N',r1,r2)
# two vs three bins, share cabinet walls, clear dimensions per parent interface
for n,D in [(2,2.37),(3,2.92)]:
    for Hbin,Hroof in [(0.8,1.55),(1.2,1.95)]:
        height_front=1.86
        # approximate stepped/slope envelope, front bay 0.66m; excess front side area included conservatively if positive
        Hf=max(Hroof,height_front); ex=(Hf-Hroof)*.66
        area=2*(D*Hroof+ex)+W*(Hf+Hroof)+D*W+.15*W # allowance roof slope
        nmin=ceil(area/2)
        # footprint plus side service lane .80m over full length; front approach 1.20m across total width; these are planning not accessibility rules
        area_closed=W*D; area_service=(W+.8)*(D+1.2)
        geom=n*.5*.5*Hbin*1000; useful=n*.5*.5*(Hbin-.03)*.75*1000
        fullmass_250=useful*.25; fullmass_1000=useful # sensitivity, density not approved
        print(f'n={n} Hbin={Hbin} D={D} skin_area={area:.3f} m2 min_sheets={nmin} machine={area_closed:.3f}m2 incl_service={area_service:.3f}m2 gross_L={geom:.2f} est_useful_L={useful:.2f} kg250={fullmass_250:.2f} kg1000={fullmass_1000:.2f} useful_per_machine={useful/area_closed:.2f} useful_per_service={useful/area_service:.2f}')
print('PASS analytic benchmarks; structural actual loads and safe margins unresolved.')
