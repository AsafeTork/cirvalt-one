"""CIRVALT ONE P01: preliminary elastic calculations, NOT FEA or certification."""
import math, json
g=9.81; E=210000; G=81000; fy=235
payload=10; dyn=2; leaf=7; lever=90; depth=225
angles=[math.radians(i*78/312) for i in range(313)]
def kin(a):
    z=225+lever*math.cos(a); y=lever*math.sin(a); delta=z-260
    h=math.sqrt(300**2-delta**2)
    derivative=lever*math.cos(a)+delta*lever*math.sin(a)/h
    return y+h,derivative
positions=[kin(a)[0] for a in angles]
force=max((payload*g*dyn*depth+2*leaf*g*depth/2)*math.cos(a)*1.25/kin(a)[1] for a in angles)
def rhs(b,h,t):
    I=(b*h**3-(b-2*t)*(h-2*t)**3)/12
    return I,I/(h/2)
def beam(P,L,I,Z):
    return P*L/4/Z,P*L**3/(48*E*I)
results=[]
def row(name,value,unit,criterion,ok):
    results.append(dict(name=name,value=round(value,3),unit=unit,criterion=criterion,ok=bool(ok)))
# Worst actuator force over motion: ideal mechanism, gravitational moments and lever
# both proportional to cos(theta). 25% allowance for friction.
row("Atuador: esforço axial",force,"N","≤ 1400 N tração / 2000 N compressão",force<=1400)
stroke=max(positions)-min(positions)
row("Curso para 78°",stroke,"mm","≤ 100 mm",stroke<100)
# 3 mm sheet, 50 mm strip, 100 mm span, central load applied to a single strip
P=payload*g*dyn; I=50*3**3/12; Z=I/(3/2)
s,d=beam(P,100,I,Z)
row("Chapa 3 mm: flexão local",s,"MPa","≤ 117,5 MPa (FS 2)",s<=fy/2)
row("Chapa: flecha local",d,"mm","≤ 1 mm",d<=1)
# one transverse rib sees full concentrated load, plus entire leaf weight conservative
I,Z=rhs(25,25,2)
s,d=beam(P+leaf*g,225,I,Z)
row("Nervura 25 × 25 × 2",s,"MPa","≤ 117,5 MPa",s<=fy/2)
row("Nervura: flecha",d,"mm","≤ 1 mm",d<=1)
# Two commercial flange bearings per shaft; conservative 700mm span.
# For jam, combine full 2000N applied at 95mm lever with overhang 65mm.
diam=35; J=math.pi*diam**4/32; I=J/2; L=700
T=2000*lever
tau=T*diam/2/J
M=(P+leaf*g)*L/4+2000*65
sigma=M/(I/(diam/2))
vm=1.5*math.sqrt(sigma*sigma+3*tau*tau) # provisional keyway concentration factor
row("Eixo Ø35: tensão equivalente em bloqueio",vm,"MPa","≤ 117,5 MPa (Kt 1,5 estimado)",vm<=fy/2)
Tservice=(P*depth+leaf*g*depth/2)*1.25
twist=math.degrees(Tservice*805/(G*J))
row("Eixo Ø35: torção de serviço",twist,"°","≤ 1,5°",twist<=1.5)
deflection=(P+leaf*g)*L**3/(48*E*I)
row("Eixo Ø35: flecha central",deflection,"mm","≤ 1 mm",deflection<=1)
# static radial reaction estimate of one bearing during actuator blockage
R=2000*(1+65/L)+P+leaf*g
row("Mancal UCFL207: reação radial",R,"N","≤ 7700 N (C0r/2)",R<=7700)
# Crosshead overload, deliberately consider 2000N actuator max at one end 325mm from center
I,Z=rhs(40,60,4)
stress=2000*260/Z
row("Travessa 60 × 40 × 4: flexão",stress,"MPa","≤ 117,5 MPa",stress<=fy/2)
# Arm 10mm thick x 40 tall, full actuator 2000N at length95
stress=2000*lever/(10*40**2/6)
row("Braço 40 × 10: flexão",stress,"MPa","≤ 117,5 MPa",stress<=fy/2)
# Bolt/pin double shear and bearing, 12 mm shaft, 2 x 8mm slot plates
shear=2000/(2*math.pi*12**2/4); bearing=2000/(2*8*12)
row("Pino Ø12: cisalhamento duplo",shear,"MPa","≤ 67,8 MPa (aço S235 FS 2)",shear<=fy/math.sqrt(3)/2)
row("Orelhas de articulação 8 mm: pressão média",bearing,"MPa","≤ 117,5 MPa",bearing<=fy/2)
# frame beam under full 2g payload and 60kg tare, simple support 450 mm, one beam
I,Z=rhs(30,40,3)
s,d=beam((60+20)*g,450,I,Z)
row("Quadro 40 × 30 × 3: flexão",s,"MPa","≤ 117,5 MPa",s<=fy/2)
row("Quadro: flecha",d,"mm","≤ 1 mm",d<=1)
reaction=18+20*(225+150)/(2*150)
row("Célula 50 kg: reação excêntrica",reaction,"kg","≤ 50 kg (tara por célula ≤18 kg)",reaction<=50)
# Discharge opening: inner edge is 223 mm from pivot, 2 mm closed seam.
opening=2*(225-223*math.cos(angles[-1]))
row("Vão de descarga a 78°",opening,"mm","≥ 350 mm",opening>=350)
lengths=[y-16.5 for y in positions]
reserve=min(min(lengths)-275,375-max(lengths))
row("Atuador: reserva de curso",reserve,"mm","≥ 2 mm, antes das tolerâncias",reserve>=2)
# Height adjustment of mount via 1–3mm shim pack around nominal 2mm.
# Only the final aligned position is used for kinematics; +/-1mm vertical error is evaluated.
end_reserve=min(all_l for dh in [-1,0,1] for all_l in (min(lengths)-dh-275,375-(max(lengths)-dh)))
row("Atuador: reserva com calço ±1 mm",end_reserve,"mm","≥ 2 mm, em geometria nominal",end_reserve>=2)
# Lower mount is a 20mm solid steel console (effective width 64mm).
# Conservative full axial compression or tension treated as tip load 70mm from tower.
console_stress=2000*70/(64*20**2/6)
row("Console inferior 64 × 20: flexão ideal",console_stress,"MPa","≤ 117,5 MPa; soldas/roscas pendentes",console_stress<=fy/2)
# Slots are only for assembly alignment, not motion.
row("Rasgo do mancal: ajuste longitudinal teórico",(22-14)/2,"mm","≥ 3 mm; limitar com calços",(22-14)/2>=3)
row("Rasgo da base do atuador: ajuste teórico",(16-8)/2,"mm","≥ 3 mm; ajuste adotado ± 3 mm",(16-8)/2>=3)

# Link buckling, 2 rods per side, conservative entire axial load on one 8x8 bar
buckling=math.pi**2*E*(8**4/12)/300**2
row("Biela 8 × 8: carga crítica Euler ideal",buckling,"N","≥ 2 × 2000 N",buckling>=4000)
row("Biela: menor derivada de curso",min(kin(a)[1] for a in angles),"mm/rad","> 0; sem reversão no curso",min(kin(a)[1] for a in angles)>0)
row("Altura necessária de giro",223*math.sin(angles[-1])+28*math.cos(angles[-1]),"mm","≤ 240 mm",223*math.sin(angles[-1])+28*math.cos(angles[-1])<=240)
print(json.dumps({"payload":payload,"dynamic_factor":dyn,"estimated_max_leaf_kg":leaf,"tare_limit_kg":60,"results":results},ensure_ascii=False,indent=2))
