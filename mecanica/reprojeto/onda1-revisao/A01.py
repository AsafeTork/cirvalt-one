"""Benchmark de geometria conceitual D/E. SI. Não dimensiona nem valida hardware."""
from math import isclose
P=.60; FRONT=.80; M=.10; RUNOUT=.30; FRONT_CLEAR=1.20; SIDE_CLEAR=.80
BIN_W=.50; CASS_EXT=.44; CASS_INT=.40; CASS_H=.35; INSIDE_H=.30
PAD=.05; GATE=.42; EJECT=.42; P_EJECT=.39; POSITION_TOL=.02
Z0=.80; GAP=.10; HEADSPACE=.03; TOP=CASS_H+EJECT+.15; TOP_PAD=.13
V_X=.40; V_Y=.40; V_Z=.20; RHO=(50,150,300); FILL=.75
def box(lo,hi): return tuple(lo),tuple(hi)
def overlap(a,b): return all(max(a[0][i],b[0][i])<min(a[1][i],b[1][i])-1e-9 for i in range(3))
def sweep(a,b,lo,hi):
    return box([min(a[i],b[i])+lo[i] for i in range(3)],
               [max(a[i],b[i])+hi[i] for i in range(3)])
def inside(b,c):
    return all(b[0][i]>=c[0][i]-1e-9 and b[1][i]<=c[1][i]+1e-9 for i in range(3))
def run(ncols,nrows,h,runout=RUNOUT):
    W=max(.8,nrows*P+2*M); D=FRONT+2*M+ncols*P+runout
    mouth=.10+h; z=mouth+GAP; roof=z+TOP+TOP_PAD
    housing=box((0,-W/2,0),(D,W/2,roof))
    points=[(FRONT+M+P/2+i*P,(j-(nrows-1)/2)*P,z) for i in range(ncols) for j in range(nrows)]
    # volumes de armazenamento, tratados como ocupados até boca, exceto corredor de ejeção nominal
    bins=[box((x-BIN_W/2,y-BIN_W/2,.10),(x+BIN_W/2,y+BIN_W/2,mouth)) for x,y,_ in points]
    base=(.40,0,Z0); top=(.40,0,z); r=CASS_EXT/2+PAD
    defects=[]; checks=0; gapmin=999.0
    for i,p in enumerate(points):
        pos=(p[0],0,z)
        # movimentos sequenciais; volumes varridos exatos para caixa retangular rígida em translação axial
        for k,(a,b) in enumerate([(base,top),(top,pos),(pos,p),(p,pos),(pos,top),(top,base)]):
            bnd=sweep(a,b,(-r,-r,-PAD),(r,r,TOP))
            checks+=1
            if not inside(bnd,housing): defects.append((i,k,"outside"))
            if any(overlap(bnd,q) for q in bins): defects.append((i,k,"bin_collision"))
        # fundo abre em +X SEM transporte; caixa geom. varrida e tolerância através do curso
        gate=sweep(p,(p[0]+GATE,p[1],p[2]),(-r,-r,-PAD),(r,r,0))
        checks+=1
        if not inside(gate,housing): defects.append((i,"gate","outside"))
        if any(overlap(gate,q) for q in bins): defects.append((i,"gate","bin_collision"))
        # pusher cruza a boca em .02; apenas verifica seção com tolerância, não comportamento dos resíduos.
        penetrate=EJECT-INSIDE_H-GAP
        effective_clear=(BIN_W-max(P_EJECT,CASS_INT))/2-POSITION_TOL
        gapmin=min(gapmin,effective_clear)
        checks+=1
        if penetrate<0 or penetrate>HEADSPACE or effective_clear<=0: defects.append((i,"eject","interface"))
    xmax=points[-1][0]-base[0]; ymax=max(abs(y) for _,y,_ in points)
    vz=z-Z0
    t=2*xmax/V_X+2*ymax/V_Y+2*vz/V_Z
    t_parallel=2*max(xmax/V_X,ymax/V_Y)+2*vz/V_Z
    geom=ncols*nrows*BIN_W**2*h
    useful=ncols*nrows*BIN_W**2*(h-HEADSPACE)*FILL
    # manutenção lateral ambos lados de matriz; fila pode ser acessível de um único lado
    site=(W+SIDE_CLEAR*nrows)*(D+FRONT_CLEAR)
    site_two=(W+2*SIDE_CLEAR)*(D+FRONT_CLEAR)
    return dict(D=D,W=W,roof=roof,xmax=xmax,ymax=ymax,z=vz,t=t,parallel=t_parallel,geom=geom,useful=useful,
                site=site,site_two=site_two,plan=W*D,shell=W*D*roof,checks=checks,defects=defects,gap=gapmin)
for h in [.8,1.2]:
    for name,cols,rows in [('D',6,1),('E',3,2)]:
        a=run(cols,rows,h); print(f"{name} h={h:.2f}: gabinete={a['W']:.2f}x{a['D']:.2f}x{a['roof']:.2f}m area={a['plan']:.2f}m2 area_servico={a['site']:.2f}m2 (2 lados {a['site_two']:.2f})")
        print(f" alcance X/Y/Z={a['xmax']:.2f}/{a['ymax']:.2f}/{a['z']:.2f}m t_seq={a['t']:.2f}s t_xy_paralelo={a['parallel']:.2f}s teto_bruto={a['shell']:.3f}m3")
        print(f" volume geom={a['geom']:.3f} util_condicional={a['useful']:.3f}m3 util/area={a['useful']/a['plan']:.3f}m3/m2 massa_estoque_hipotetica={[round(v*a['useful'],1) for v in RHO]}kg")
        print(f" sweep={a['checks']} checks falhas={a['defects']} folga_lateral_ejecao={a['gap']:.3f}m")
        assert a['checks']==48 and not a['defects']
# Teste negativo: sem runout, portao da última posição extrapola a envoltória externa
for cols,rows in [(6,1),(3,2)]:
    failed=run(cols,rows,.8,runout=0)['defects']
    assert any(k=='gate' and q=='outside' for _,k,q in failed)
    print(f"NEGATIVO sem runout {cols}x{rows}: {failed}")
# Conferência manual de envelope e tempo da matriz na configuração expandida
assert isclose(run(3,2,1.2)['D'],3.1)
assert isclose(run(3,2,1.2)['t'],17.5)
print("GEOMETRIA CONCEITUAL OK; interação materiais, estruturas, acionamento, tolerâncias reais e segurança não verificadas")
