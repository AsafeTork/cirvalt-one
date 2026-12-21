"""A04: deterministic conservative geometry/contact proxies; no real waste simulation.
Run python3 A04.py. Values in SI, scenarios hypothetical not material measurements.
"""
import math
from itertools import product
L=W=.40
H=.30
C_EXT=.44
S_PRESS=.05
span_x=.396 # X-normal panels span Y
span_y=.290 # Y-normal panels span X
clear_nom=.005
face=.39
gap=.10
over=.02
stroke=H+gap+over
S_GATE=.42
# Two pairs of orthogonal moving plates. Check nominal swept geometric intervals
# for all independent stroke pairs; plate thickness projects away from chamber.
clearances=[]
for i,j in product(range(51),repeat=2):
    x=S_PRESS*i/50; y=S_PRESS*j/50
    # X plates start at each side ±.20, move inward along X.
    # Y plates span x interval [-span_y/2,+span_y/2].
    # separation in X alone is sufficient regardless of position in Y.
    clearances.append(L/2-x-span_y/2)
assert min(clearances)>0 and abs(min(clearances)-clear_nom)<1e-10
# Full-clear aperture assumes all four platens flush/retracted verified.
assert face<L and abs(stroke-.42)<1e-10 
assert S_GATE>L
coverage=(face**2)/(L*W)
# Gate translates past cassette envelope along X.
print("geometry",f"plate_samples={len(clearances)} min_clearance_m={min(clearances):.3f}",f"pusher_area_ratio={coverage:.6f}",f"gate_open_swept_m={C_EXT+S_GATE:.2f}",f"stroke_m={stroke:.2f}")
print("cassette_volume_L",L*W*H*1000,"25kg_requires_bulk_avg_kg_m3",25/(L*W*H))
print("geometry_volume_ratio_if_uniform",((L-2*S_PRESS)*(W-2*S_PRESS))/(L*W),"not measured compaction")
# m, friction coefficient, residual N per wall, bridge/adhesion proxy, guide drag, acceleration
scenarios=[
    ("neutral",25,.20,50,0,50,.2),
    ("adverse",25,.50,250,250,100,.2),
    ("critical",25,.80,500,700,150,.2)]
for name,m,mu,n,bridge,drag,a in scenarios:
    wall=mu*4*n
    req=wall+bridge+drag+m*a # intentionally no gravity credit
    down=max(0,req-m*9.81)
    work=req*stroke
    print(name,"wall_N",round(wall,1),"eject_no_gravity_credit_N",round(req,1),
          "if_gravity_credited_N",round(down,1),"work_bound_J",round(work,1),
          "mechanical_W_at_0.1m_s",round(req*.1,1))
# Geometry/time benchmark only: extension + retraction, no acceleration, dwells.
for speed in (.005,.05,.10,.15):
    print("pusher_speed_m_s",speed,"ideal_extend_return_s",round(2*stroke/speed,2))
# Ideal two support reaction bound (one axis only). A 0.19 m offset produces a couple;
# one side may see uplift, so captive guides and stiff plate needed.
F=2455; e=.19; b=.34
r1=F/2+F*e/b; r2=F/2-F*e/b
print("edge_moment_Nm",round(F*e,1),"guide_pair_reactions_N",round(r1,1),round(r2,1))
# Discharge authorization and completion test of supervisory predicates only.
# Safe physical interlock independent of this model still needed.
# parked, bin_ready, guard_closed, sideplates_home, gate_open, drive_ok, no_jam,
# pusher_travel_ok, pusher_returned, empty_confirmed, gate_closed
cases=0; enabled=0; completed=0
for bits in product([False,True],repeat=11):
    parked,ready,guard,side,opening,drive,nojam,travel,returned,empty,closed=bits
    eject=parked and ready and guard and side and opening and drive and nojam and not closed
    done=parked and ready and guard and side and drive and nojam and travel and returned and empty and closed and not opening
    assert not eject or (all(bits[:7]) and not closed)
    assert not done or (travel and returned and empty and closed and not opening and nojam)
    assert not (done and eject)
    cases+=1; enabled+=eject; completed+=done
print("predicate_cases",cases,"enabled",enabled,"completed",completed,"invariants_ok")
