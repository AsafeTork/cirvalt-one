"""ADR-001: compare architecture topology and conditional cost proxies.
Unit of comparison: same capacity, common fixed press, weighing, verified discharge and protection.
This is not validated CAD, actuator sizing, or a quotation.
"""
from itertools import product

def span(values):
    values=list(values)
    return min(values),max(values)

# Decision priorities in order: eliminate intermediate handoffs; avoid moving storage inventory;
# only then optimize controlled motion axes. 1 is undesirable for the first two.
topology={"A":(0,0,3),"B":(1,0,4),"C":(0,1,2),"D":(0,0,2)}
choice=min(topology,key=topology.get)
assert choice=="D"
for x,v in topology.items(): print("topology",x,v)
print("reference",choice)
# A14 indicative part + driver per axis, shared across compared alternatives.
axis=(650,800); dock=(200,500); repass=(200,450)
A=span(3*x+d for x,d in product(axis,dock))
B=span(4*x+r for x,r in product(axis,repass))
BminusA=span(x+r-d for x,r,d in product(axis,repass,dock))
carrousel=span(drive+steel*rate+410.4+hours*lab+guard
  for drive,steel,rate,hours,lab,guard in product(axis,(20,50),(9.5,16),(4,8),(60,90),(200,600)))
C=span(x+car+d for x,car,d in product(axis,carrousel,dock))
CminusA=span(car-2*x for car,x in product(carrousel,axis))
assert A==(2150,2900) and B==(2800,3650) and BminusA==(350,1050)
D=span(2*x+d for x,d in product(axis,dock))
BminusD=span(2*x+r-d for x,r,d in product(axis,repass,dock))
CminusD=span(car-x for car,x in product(carrousel,axis))
assert D==(1500,2100) and BminusD==(1000,1850)
print("A incremental BRL",A,"B",B,"D",D,"B-A correlated",BminusA,"B-D correlated",BminusD)
print("carousel proxy BRL",tuple(round(x,2) for x in carrousel),"C",tuple(round(x,2) for x in C))
print("C-A proxy",tuple(round(x,2) for x in CminusA),"C-D proxy",tuple(round(x,2) for x in CminusD),"D saves one axis",axis)
# Physical bounds: 25 kg payload only, excludes tare, friction, acceleration, efficiency.
m=25;g=9.81
print("payload weight N",m*g)
for h in (.2,.4,.6):
  print("illustrative rise m",h,"ideal work J",round(m*g*h,2))
H,L,vZ,vX=.4,1.2,.2,.4
T=2*H/vZ+2*L/vX
assert T==10
print("illustrative xz transport roundtrip seconds",T,"remaining at 20 s",20-T)
print("No physical gate marked validated.")
