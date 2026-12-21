from math import sqrt, pi, isclose
from decimal import Decimal as D
# Geometry in metres; front coordinate refers to centre of empty receiving tray.
front, rear, w = -.27, 2.10, .70
bins=(1.23,1.78); outer=.44; inner=.40
assert isclose(rear-front,2.37)
stops=tuple(b-.25-outer/2-.02 for b in bins)
assert all(isclose(x,y) for x,y in zip(stops,(.74,1.29)))
for b,s in zip(bins,stops):
    near=b-.25
    assert isclose(near-(s+inner/2),.04)
    assert isclose(near+.02-(s-inner/2),.46)
    assert near+.02 < b+.25
# Bare bounding boxes: NOT CAD or blockage proof.
assert .58+outer/2 < bins[0]-.25
print('Nominal discharge stops:',stops,'cabinet D',rear-front,'footprint',w*(rear-front))
def travel(d,v,a):
    return 2*sqrt(d/a) if d<v*v/a else d/v+v/a
press=2*60*(1/6)*16/65
eject=2*.46/(107*2*pi/60*.016)
for h in [.20,.60]:
    txz=2*(travel(.58,.45,.7)+travel(stops[-1]-.58,.45,.7)+travel(h,.25,.7))
    lj=.50+pi*.08+(h-.16)+(stops[-1]-.66)
    tj=2*travel(lj,.45,.7)
    print(f'h={h:.2f} XZ_transport={txz:.3f} J_transport={tj:.3f} press={press:.3f} eject={eject:.3f} XZ_partial={txz+press+eject:.3f} J_partial={tj+press+eject:.3f}')
    assert txz+press+eject >20
    print('Payload+tara assumed 40kg; potential energy J',40*9.81*h)
print('Vertical gravitational power XZ/J at demonstrated-only assumed speeds:',40*9.81*.25,40*9.81*.45)
print('J lateral acceleration on 8cm curve at .45m/s:',.45**2/.08)
for H in [.40,.80,1.20]:
    gross=2*.5*.5*H*1000
    useful=2*.5*.5*(H-.03)*.75*1000
    print(f'Two bins {H}m gross={gross:.2f}L proxy useful={useful:.2f}L')
# independent partial arithmetic using priced/reference rows, NOT universal lower bound.
partial=sum(map(D,['2132.63','202.10','282.57','33.45','19.90','36.29','200']))
assert partial==D('2906.94')
print('Partial structure+bins+HMI+reserve R$',partial,'remaining R$',D('3500')-partial)
print('All assertions scoped, no physical validation; sample fit, cost and timing incomplete.')
