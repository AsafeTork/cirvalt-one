# Inventário de ferramentas — onda 1 (20/12/2026)
Verificação do ambiente atual, não garantia de disponibilidade em uma próxima sessão. Nenhum modelo CIRVALT foi fabricado ou validado nestes testes.

| Ferramenta | Observação | Estado |
|---|---|---|
| Python 3.12.16 / Node 24.24.0 | versões consultadas | Disponível |
| NumPy 2.3.5 / SciPy 1.17.0 / SymPy 1.14.0 / Matplotlib 3.10.8 | importações e cálculo teste | Disponível para benchmarks |
| FreeCAD 1.0.0 | freecadcmd, criação de sólido válido em modo console | Smoke test aprovado |
| ParaView 5.13.2 | pvpython, pipeline de esfera | Smoke test aprovado em modo offscreen; GUI padrão falhou sem display |
| CalculiX (ccx), Gmsh | não encontrados no PATH; módulo Gmsh ausente | Não confirmados; procurar alternativa/instalação justificada no gate FEA |
| PyChrono | importação não disponível no Python atual | Não confirmado; gate MBD/DEM bloqueado sem ferramenta validada |

## Comandos e resultados observados
```python
import numpy as np
A=np.array([[3.,1.],[1.,2.]])
b=np.array([9.,8.])
x=np.linalg.solve(A,b)
print(x.tolist(),float(np.linalg.norm(A@x-b)))
# [2.0, 3.0] 0.0
```
```sh
printf '%s\n' 'import Part' 'shape=Part.makeBox(10,20,30)' 'print("CAD_SMOKE",shape.isValid(),shape.Volume)' 'exit()' | freecadcmd -c
# CAD_SMOKE True 6000.0 (unidades CAD internas; 6000 mm³)
QT_QPA_PLATFORM=offscreen pvpython -c 'from paraview.simple import Sphere; from paraview import servermanager; s=Sphere(ThetaResolution=12,PhiResolution=12); s.UpdatePipeline(); d=servermanager.Fetch(s); print("PV_SMOKE",d.GetNumberOfPoints(),d.GetNumberOfCells())'
# PV_SMOKE 122 240
```
O ParaView em modo GUI emitiu erro Qt xcb por falta de display; modo offscreen/pvpython funcionou com avisos UCX e hwloc. Testes acima comprovam apenas operação mínima de CAD/visualização e cálculo, não validam solver FEA/MBD/DEM nem o CIRVALT. Não instalar ferramentas grandes nem iniciar simulação física complexa antes de justificar e verificar dependências.
