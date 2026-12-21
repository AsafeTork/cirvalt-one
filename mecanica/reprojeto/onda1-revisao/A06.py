"""Q-A06: geometry/volume and provisional material-count benchmark; not a CAD/strength/price approval."""
from math import isclose
import json
PITCH=.60; BIN=.50; FRONT=.80; MARGIN=.10; RUNOUT=.30; TOP=2.37
Z_RECEPTION=.80; BAG_BASE=.10; Z_GAP=.10; CASS_H=.35; EJECTOR_STROKE=.42; HEADROOM=.15; BIN_HEADSPACE=.03
CASS_OUT=.44; SWEEP=.54; FRONT_SERVICE=1.20; SIDE_SERVICE=.80

def calc(rows,cols):
    W=max(.80,cols*PITCH+2*MARGIN); D=FRONT+rows*PITCH+2*MARGIN+RUNOUT
    n=rows*cols; x0=MARGIN+FRONT/2
    centers=[(MARGIN+FRONT+(i+.5)*PITCH, W/2+(j-(cols-1)/2)*PITCH) for i in range(rows) for j in range(cols)]
    # Actual bar lengths approximate; no profile section choice, no allowance for cut losses yet.
    stations=rows+2; perimeter=4*(W+D); uprights=2*stations*TOP; cross=2*stations*W
    unbraced=perimeter+uprights+cross
    side_access=SIDE_SERVICE*(1 if cols==1 else 2)
    # Rear omitted only if removal perpendicular to the sides is physically feasible.
    service_area=(W+side_access)*(D+FRONT_SERVICE)
    result={"W_D_H_m":[W,D,TOP],"plan_m2":W*D,"service_rectangle_m2":service_area,"side_access_total_m":side_access,"shell_3d_m3":W*D*TOP,
       "runout_room_after_last_center_m":PITCH/2+MARGIN+RUNOUT,"slide_open_from_center_m":CASS_OUT/2+.42,"X_travel_max_m":max(x-x0 for x,y in centers),"Y_travel_max_m":max(abs(y-W/2) for x,y in centers),"pitch_clearance_m":PITCH-SWEEP,"rim_to_cassette_gap_each_side_m":(BIN-CASS_OUT)/2,
       "chassis_m_before_bracing":unbraced,"chassis_m_with_bracing_15_to_25pct":[1.15*unbraced,1.25*unbraced],"shell_sheet_sides_roof_m2":2*TOP*(W+D)+W*D,"optional_floor_sheet_m2":W*D,"configs":{}}
    for h in [.8,1.2]:
        opening_z=BAG_BASE+h; discharge_z=opening_z+Z_GAP; lift=discharge_z-Z_RECEPTION
        volume=n*BIN*BIN*h
        margin_top=TOP-(discharge_z+CASS_H+EJECTOR_STROKE+HEADROOM)
        assert margin_top>=-1e-12 and PITCH>=SWEEP and BIN>=CASS_OUT
        assert isclose(RUNOUT+MARGIN,.40)
        # For slide runout, last bin center to rear wall = PITCH/2 + margins/runout.
        # Fully-open one-sided slide footprint extends cassette half-length+stroke.
        assert PITCH/2+MARGIN+RUNOUT >= CASS_OUT/2+.42
        result['configs'][h]={"opening_z_m":opening_z,"cassette_floor_z_m":discharge_z,"lift_from_front_m":lift,"clearance_above_reserved_m":margin_top,"nominal_inner_litres":1000*volume,"fillable_geometry_excluding_headspace_litres":1000*n*BIN*BIN*(h-BIN_HEADSPACE),"fill_60_90pct_litres":[600*n*BIN*BIN*(h-BIN_HEADSPACE),900*n*BIN*BIN*(h-BIN_HEADSPACE)],"internal_volume_efficiency_before_fill":volume/result['shell_3d_m3'],"bin_sheet_m2_if_rigid":n*(4*BIN*h+BIN*BIN),"full_mass_sensitivity_kg_for_density_100_300_600kgm3":[volume*d for d in (100,300,600)]}
    assert isclose(result['configs'][.8]['nominal_inner_litres'],1200)
    assert isclose(result['configs'][1.2]['nominal_inner_litres'],1800)
    return result
# Elementary independent benchmark: midpoint force on a pinned/roller beam; load fictitious,
# not the design load; validates arithmetic only. Reactions by equilibrium and symmetric split.
L=1.4; F=1000.; Rb=F*(L/2)/L; Ra=F-Rb; M=Ra*L/2
assert isclose(Ra,Rb) and isclose(M,F*L/4) and isclose(Ra+Rb-F,0)
print(json.dumps({'row':calc(6,1),'matrix':calc(3,2),'fixed_reception_m':Z_RECEPTION,'max_common_discharge_plane_m':BAG_BASE+1.2+Z_GAP,'max_common_z_lift_m':BAG_BASE+1.2+Z_GAP-Z_RECEPTION,'equilibrium_benchmark':{'span_m':L,'force_N':F,'reactions_N':[Ra,Rb],'Mmax_Nm':M}},indent=2))
