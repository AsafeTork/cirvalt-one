"""Independent review of Onda 1. Run python3 REVISAO-ONDA1.py [flat-folder]. Requires Node, Python 3 and SciPy."""
import hashlib,json,subprocess,sys
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal as D
from scipy.integrate import quad
base=Path(__file__).resolve().parent
def run(id):
    file=Path(sys.argv[1])/f"{id}.js" if len(sys.argv)>1 else base/f"Q-{id}"/f"{id}.js"
    print(id, "sha256", hashlib.sha256(file.read_bytes()).hexdigest())
    return subprocess.check_output(["node",str(file)], text=True)
# A01 independent rational arithmetic
out=run("A01"); x={"A":[0,3,0,1],"B":[1,4,0,0],"C":[0,2,1,1]}; scales=[2,4,1,1]
for name,w,expected in [("equilibrio",[25,25,35,15],"ABC"),("docagem",[10,10,20,60],"BAC"),("eixos",[5,80,5,10],"CAB")]:
    r={k:sum(F(a,b)*F(c,100) for a,b,c in zip(v,scales,w)) for k,v in x.items()}
    order="".join(sorted(r,key=r.get))
    assert order==expected
    expected_line=name+" "+" ".join(f"{k}={float(r[k]):.4f}" for k in order)
    assert expected_line in out
    print(name,order)
assert all(f"{k} BLOQUEADO" in out for k in x)
assert F(25)*F("9.81")==F("245.25") and F(25)*F("9.81")*F(".4")==F("98.1")
assert "F_carga=245.25 N; E_carga=98.10 J" in out
print("A01 OK (proxy)")
# A05 separate adaptive integration
r=json.loads(run("A05")); L,b,h=.4,.04,.02; force=25*9.80665; I=b*h**3/12
vals={"S320":(7850,210e9),"304L":(7900,200e9),"316L":(8000,200e9),"6060-T6":(2700,69e9)}
for x in r["report"]:
    rho,E=vals[x["id"]]; z=quad(lambda t:force*(L-t)**2/(E*I),0,L)[0]*100
    assert abs(z-x["refCm"])<=.00000051 and abs(rho*L*b*h-x["massKg"])<1e-8 and x["errorPct"][2]<.1
    print(x["id"],round(z,6),x["massKg"])
assert r["criteria"] is True
print("A05 OK (ideal beam)")
# A13 rerun revised enumeration + check explicit service fault trace
out=run("A13")
r,_=json.JSONDecoder().raw_decode(out)
assert r["base"]["cases"]==196608 and r["base"]["violations"]==0
assert r["mut_ignoreGuard"]["violations"]==84 and r["mut_resetStarts"]["violations"]==2
assert "NONE:SERVICE_FAULT | START:SERVICE_FAULT | EXIT:SERVICE_FAULT" in out
print("A13 OK (abstract logic only)",r["base"]["cases"])
# A14 independent Decimal reconciliation
for line in run("A14").splitlines():
    x=json.loads(line); s=sum(D(str(a)) for a in x["items"]); reserve=(s*D(".15")).quantize(D(".01")); total=(s+reserve).quantize(D(".01"))
    assert s==D(str(x["noReserve"])) and reserve==D(str(x["reserve"])) and total==D(str(x["mid"]))
    assert x["low"]<=x["mid"]<=x["high"] and D(str(x["mid"]))-D(str(x["materialReuseCash"]))==D("165.60")
    print(x["id"],s,reserve,total)
print("A14 OK (hypothetical BOM)")
print("4/4 benchmarks reproduced; not machine validation")
