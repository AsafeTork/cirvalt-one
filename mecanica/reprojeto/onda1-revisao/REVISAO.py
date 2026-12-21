import subprocess,json,math,pathlib
from decimal import Decimal as D
p=pathlib.Path(__file__).resolve().parent
def execute(file):
 return subprocess.check_output(['node' if file.endswith('.js') else 'python3',str(p/file)],text=True)
a=execute('A01.py'); assert a.count('sweep=48 checks falhas=[]')==4 and a.count('NEGATIVO sem runout')==2
b=execute('A04.py'); assert 'plate_samples=2601' in b and 'critical wall_N 1600.0 eject_no_gravity_credit_N 2455.0' in b and 'predicate_cases 2048' in b
s=json.loads(execute('A06-integrado.py')); assert s['matrix']['W_D_H_m']==[1.4,3.0999999999999996,2.45] and math.isclose(s['matrix']['plan_m2'],4.34)
for name in ('row','matrix'):
 c=s[name]; assert math.isclose(c['configs']['1.2']['fillable_geometry_excluding_headspace_litres'],1755); assert math.isclose(c['configs']['0.8']['fillable_geometry_excluding_headspace_litres'],1155)
rows=[json.loads(x) for x in execute('A14-integrado.js').splitlines()]; assert len(rows)==12
for r in rows:
 subtotal=sum(D(str(v)) for v in r['groups'].values()); factor={'low':D('.10'),'mid':D('.15'),'high':D('.25')}[r['scenario']]
 assert abs(subtotal-D(str(r['subtotal'])))<D('.02') and abs((subtotal*(1+factor))-D(str(r['cash'])))<D('.02')
for r in rows:
 if r['scenario']=='mid': print(r['layout'],r['expanded'],r['cash'],r['usableL'])
print('A01 192 verificações e duas contraprovas; A04 2601 verificações de placa e 2048 predicados; A06 geometria; A14 12 cenários reconciliados')
print('Revisão: 16 + 5.6 = 21.6 s antes das etapas restantes no cenário expandido; NÃO passa meta de 20 s.')
print('Não valida física, ergonomia, segurança, preço real ou dimensão de fabricação.')
