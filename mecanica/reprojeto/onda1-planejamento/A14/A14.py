"""Q-A14-04 — benchmark didático, não orçamento nem seleção de peças.
Critérios pré-execução: inteiro em centavos; soma por categoria coincide com
soma de lançamentos; ID físico/custo único, pacote arredondado para cima,
frete por pedido único, ausência de dados impede liberação; reserva dentro
do teto; análise de um fator por vez e estresse combinado; testes negativos.
"""
from collections import defaultdict
from dataclasses import dataclass, replace
from itertools import product
from datetime import date
from pathlib import Path
import json

CAP = 350000
RESERVE = 20000
LIMITS = {"MEC": 100000, "EST": 80000, "RES": 40000, "ELE": 40000,
          "SEG": 40000, "FAB": 30000, "CONT": 20000}
# Critério de cobertura fixado fora da lista de custos, antes dos casos.
# Escopo real deve ser produzido por outro papel e comparado à engenharia.
EXPECTED = json.loads(Path(__file__).with_name("A14-scope.json").read_text())["items"]
AS_OF = date(2026, 12, 21)
@dataclass(frozen=True)
class Cost:
    id: str
    group: str
    qty: int
    pack: int
    cents: int
    status: str
    scope: str
    kind: str = "new"
    order_id: str = ""
    supplier: str = ""
    quote_id: str = ""
    quote_date: str = ""
    expires: str = ""
    availability: int = 0
    lead_days: int = 0
    currency: str = "BRL"

# Apenas exemplos de lançamentos, quantidades sem vínculo com um mecanismo.
# A mesma peça compartilhada é um único lançamento, com dois centros de uso.
BASE = (
    Cost("MEC-PL", "MEC", 1, 1, 80800, "estimate", "provisao generica"),
    Cost("MOV-EX", "MEC", 8, 1, 350, "advertised", "amostra 608-2RS"),
    Cost("FIX-SH", "MEC", 13, 10, 3200, "estimate", "estrutura+movimento"),
    Cost("EST-PL", "EST", 1, 1, 70000, "estimate", "estrutura+fachada"),
    Cost("RES-PL", "RES", 1, 1, 34000, "estimate", "reservatorio"),
    Cost("ELE-PL", "ELE", 1, 1, 31500, "estimate", "eletronica+alimentacao"),
    Cost("ELE-AD", "ELE", 3, 1, 990, "advertised", "amostra HX711"),
    Cost("SEG-PL", "SEG", 1, 1, 35000, "estimate", "protecoes+intertravamento"),
    Cost("FAB-PL", "FAB", 1, 1, 26000, "estimate", "fabricacao+acabamento+inspecao"),
    Cost("LOG-O1", "LOG", 1, 1, 10000, "estimate", "frete por pedido", "service", "ORDER-1"),
    Cost("LOG-O2", "LOG", 1, 1, 8000, "estimate", "frete por pedido", "service", "ORDER-2"),
)

def estimate(rows):
    rows = tuple(rows)
    if not rows:
        raise ValueError("BOM vazia")
    if len({r.id for r in rows}) != len(rows):
        raise ValueError("ID duplicado")
    if {r.id for r in rows} != set(EXPECTED):
        raise ValueError("BOM diverge do contrato de escopo")
    if {r.group for r in rows} != (set(LIMITS)-{"CONT"}|{"LOG"}):
        raise ValueError("categoria requerida ausente")
    orders = [r.order_id for r in rows if r.group=="LOG"]
    if not all(i.strip() for i in orders) or len(orders) != len(set(orders)):
        raise ValueError("frete sem pedido ou pedido duplicado")
    groups = defaultdict(int)
    for r in rows:
        spec = EXPECTED[r.id]
        if r.group != spec["group"] or r.qty != spec["quantity"]:
            raise ValueError("categoria ou quantidade diverge do contrato")
        if not r.scope.strip():
            raise ValueError("escopo vazio")
        if r.order_id != spec.get("order_id", ""):
            raise ValueError("pedido diverge do registro logistico")
        if r.currency != "BRL" or r.status not in {"estimate", "advertised", "verified_quote"}:
            raise ValueError("moeda ou status desconhecido")
        if r.qty <= 0 or r.pack <= 0 or r.cents <= 0:
            raise ValueError("quantidade, pacote e custo positivo exigidos")
        if r.kind not in ("new", "service"):
            raise ValueError("baseline nao depende de doacao/reuso")
        if r.group not in set(LIMITS)-{"CONT"}|{"LOG"}:
            raise ValueError("categoria invalida ou reserva duplicada")
        groups[r.group] += ((r.qty+r.pack-1)//r.pack)*r.cents
    subtotal = sum(groups.values())
    total = subtotal + RESERVE
    category_ok = {k: groups[k] <= cap for k, cap in LIMITS.items() if k!="CONT"}
    # Cotação e verificação técnica são controles independentes.
    def quote_valid(r):
        if r.status != "verified_quote":
            return False
        try:
            start,end = date.fromisoformat(r.quote_date),date.fromisoformat(r.expires)
        except (ValueError, TypeError):
            return False
        required = ((r.qty+r.pack-1)//r.pack)*r.pack
        return (bool(r.supplier.strip()) and bool(r.quote_id.strip())
                and start <= AS_OF <= end
                and r.availability >= required and r.lead_days > 0)
    data_ready = all(quote_valid(r) for r in rows)
    return dict(groups=groups, subtotal=subtotal, total=total, headroom=CAP-total,
                cap_ok=total<=CAP, category_info=category_ok, data_ready=data_ready)

def change(id, cents, rows=BASE):
    return tuple(replace(r, cents=cents) if r.id==id else r for r in rows)

base = estimate(BASE)
# Referência analítica manual pré-definida, independente do agrupamento:
assert base["groups"]["MEC"] == 90000
assert base["groups"]["LOG"] == 18000
assert base["groups"]["ELE"] == 34470
assert base["subtotal"] == 307470
assert base["total"] == 327470 and base["headroom"] == 22530
assert base["cap_ok"] and not base["data_ready"]

factors = {"MOV-EX": (350,1013), "ELE-AD": (620,1490),
           "LOG-O1": (6000,18000), "LOG-O2": (6000,14000),
           "FAB-PL": (26000,42000)}
print("CENTRAL", dict(base["groups"]), base["subtotal"], base["total"], base["headroom"])
for id,(lo,hi) in factors.items():
    low, high=estimate(change(id,lo)),estimate(change(id,hi))
    print("OAT",id,low["total"],high["total"],
          low["total"]-base["total"],high["total"]-base["total"])
# Estresse combinado, sem alegar percentil: extremos de hipóteses.
low_rows=high_rows=BASE
for id,(lo,hi) in factors.items():
    low_rows=change(id,lo,low_rows); high_rows=change(id,hi,high_rows)
low, high = estimate(low_rows), estimate(high_rows)
assert low["total"] == 320360
assert high["total"] == 364274
assert low["cap_ok"] and not high["cap_ok"]
print("LOW_HIGH",low["total"], high["total"], high["headroom"])

n=0
for values in product(*(factors[k] for k in factors)):
    rows=BASE
    for id,cents in zip(factors,values):
        rows=change(id,cents,rows)
    scenario=estimate(rows)
    assert low["total"]<=scenario["total"]<=high["total"]
    n += int(scenario["cap_ok"])
print("CENARIOS DETERMINISTICOS DENTRO DO TETO",n,"/32; NAO PROBABILIDADE")

# Negativos: duplicar custo compartilhado e frete; assumir doação;
# aceitar preço zero; confundir categoria com reserva.
# Fixture artificial completa comprova o caminho lógico de dados preenchidos.
# Não é cotação, nem valida estoque ou qualquer fornecedor real.
fixture = tuple(replace(r, status="verified_quote", supplier="FIXTURE",
                        quote_id="FIXTURE-"+r.id, quote_date="2026-12-20",
                        expires="2026-12-25", availability=100, lead_days=1)
                for r in BASE)
assert estimate(fixture)["data_ready"]
mutants=(BASE+(BASE[2],),BASE+(BASE[-1],),
         (replace(BASE[0],kind="donated"),)+BASE[1:],
         change("MEC-PL",0),
         (replace(BASE[0],group="CONT"),)+BASE[1:],
         (), fixture[1:],
         (replace(fixture[0],scope=" "),)+fixture[1:],
         fixture[:-1]+(replace(fixture[-1],order_id="ORDER-1"),),
         (replace(fixture[0],qty=2),)+fixture[1:])
for m in mutants:
    try: estimate(m)
    except ValueError: pass
    else: raise AssertionError("mutante nao rejeitado")
data_mutants = (
    (replace(fixture[0],expires="2026-12-20"),)+fixture[1:],
    (replace(fixture[0],supplier=" "),)+fixture[1:],
    (replace(fixture[0],quote_id=" "),)+fixture[1:],
    (replace(fixture[0],quote_date="2026-12-22"),)+fixture[1:],
    fixture[:2]+(replace(fixture[2],availability=13),)+fixture[3:],
    (replace(fixture[0],lead_days=0),)+fixture[1:],
    (replace(fixture[0],quote_date="inv"),)+fixture[1:]
)
for m in data_mutants:
    assert not estimate(m)["data_ready"]
print("NEGATIVOS",len(mutants),"rejeitados;",
      len(data_mutants),"impedem data_ready; benchmark aritmetico OK; dados nao liberados")
