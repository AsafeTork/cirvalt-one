"""Triagem de custos: BOM de J recebida, não cotação ou lista de compra."""
from pathlib import Path
from decimal import Decimal as D
import csv
from collections import defaultdict
rows=list(csv.DictReader((Path(__file__).resolve().parents[1]/"economia2/bom.csv").open()))
groups=defaultdict(D); bases=defaultdict(D)
assert len({r["id"] for r in rows})==len(rows)
for r in rows:
    t=D(r["quantidade"])*D(r["preco_unit"])
    groups[r["grupo"]]+=t; bases[r["base"]]+=t
    assert t>0 and (r["base"]!="A" or r["fonte"])
total=sum(groups.values()); assert total==sum(bases.values())
for k,v in groups.items(): print(k,v)
for k,v in bases.items(): print("base",k,v)
print("J total indicativo",total,"excesso",total-D(3500))
assert total==D("9279.51")
# Sensibilidade XZ: troca APENAS de acionamentos e um driver comum.
# Não é BOM XZ. Guias, cargas, corrente, retenção, montagem e quantidade não reconciliadas.
delta_mec=D("490")+D("364.28")-D("790")
delta_ele=D("59.90")
print("XZ proxy",total+delta_mec+delta_ele,"mec",groups["MEC"]+delta_mec)
print("XZ proxy motor vertical 790",total+delta_mec+delta_ele+D("300"))
print("J reduction necessary percent",round(100*(total-D(3500))/total,2))
print("Mechanical reduction to 1000 / 500",round(100*(groups["MEC"]-1000)/groups["MEC"],2),round(100*(groups["MEC"]-500)/groups["MEC"],2))
