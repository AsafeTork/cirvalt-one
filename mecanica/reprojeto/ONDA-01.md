# Onda 1 — revisão independente e checkpoint (20/12/2026)
**Registro histórico das provas iniciais; Q parcial, G1 não liberado.** A etapa foi reaberta pelo responsável por não fechar a arquitetura. O fechamento subsequente selecionou D, registrado no [ADR-001](decisoes/ADR-001.md); os conceitos anteriores abaixo são históricos. Quatro especialistas pesquisaram fontes e executaram provas. O coordenador (não autor das provas) reproduziu os quatro scripts e aplicou verificações independentes; A01 também revisou a primeira versão do A13. Não há conclusão de curso integral, máquina projetada, validação física ou compra autorizada.

## Evidências
| Papel | Dossiê | Script | Resultado de revisão |
|---|---|---|---|
| A01 arquitetura | [A01](qualificacao/A01.md) | [JS](testes/Q-A01/A01.js) | 9 notas, 5 gates, 2 referências físicas; reprodução e aritmética racional independente OK |
| A05 materiais | [A05](qualificacao/A05.md) | [JS](testes/Q-A05/A05.js) | 4 materiais; erro de integração 0,015625% em exemplo ideal de viga; SciPy quad independente e massas OK |
| A13 segurança | [A13](qualificacao/A13.md) | [JS](testes/Q-A13/A13.js) | 196.608 combinações lógicas, 0 violações no modelo-base, 84/2 nos mutantes; falha no estado SERVICE identificada na revisão e corrigida abstratamente; reexecução OK |
| A14 orçamento | [A14](qualificacao/A14.md) | [JS](testes/Q-A14/A14.js) | 3 cenários, cálculo por Decimal independente, reserva/reuso/ordenação OK |

Reprodução: `python3 testes/REVISAO-ONDA1.py` a partir de mecanica/reprojeto (Python, SciPy, Node). SHA e saída observada:
```
A01 sha256 ffd3cab69ab85e4eea403ba5a6d7b9ad9f3006cab344c2e5e61f55cf823ad38c
equilibrio ABC
docagem BAC
eixos CAB
A01 OK (proxy)
A05 sha256 3c68e4665465c2a49ed9ece81506d1678a63f7d21793f9613428736d0e8a5ca0
S320 0.093397 2.512
304L 0.098067 2.528
316L 0.098067 2.56
6060-T6 0.284251 0.864
A05 OK (ideal beam)
A13 sha256 bbde923099feb5b786a681cc6626eb8d0644a5f964e4eb6e5a8a19fc4f6418f1
A13 OK (abstract logic only) 196608
A14 sha256 342dde3770f657c3c5d08c1afbde5a29c2d0c5eb376d0def27945c6204d11a6f
A 4971.2 745.68 5716.88
B 6467.4 970.11 7437.51
C 9012.6 1351.89 10364.49
A14 OK (hypothetical BOM)
4/4 benchmarks reproduced; not machine validation
```

**Limites de aprovação:** os quatro benchmarks passam no escopo específico, não a engenharia completa. A01: notas são proxies subjetivos de topologia; pesquisa de resíduos, interfaces e curso ainda incompletos. A05: resistência e deformação de viga ideal não representam a estrutura, soldas, impacto, fadiga, corrosão ou prensa; fontes são de produtos específicos. A13: revisão cruzada encontrou ausência de proteção lógica contra perda de isolamento em SERVICE; rev.2 acrescentou SERVICE_FAULT e nova recuperação deliberada. Persistem ausência de evidência fresca por fase (bit done genérico), ocupação humana, tempo físico, energia residual, falhas não detectadas e validação profissional. A14: cálculo consistente não demonstra equivalência funcional nem preço real; cotação/estoque local, mão de obra e frete não verificados, velocidade/regime do atuador proxy incompatíveis com conclusão direta da meta de tempo. Curso integral/escopo completo não comprovados; estado Q_PARCIAL / benchmark aprovado para os quatro.

## Estudos de arquitetura (não seleção)
A01 mapeou: A — bandeja contida móvel XYZ com doca de prensagem; B — estação fixa de pesagem/compactação com repasse a transportador; C — elevação com reservatórios indexados (movimenta inventário cheio, risco/custo adicional). A vence proxy equilibrado; B vence se docagem domina; C vence se eixos dominam. Todos têm gate bloqueado, sem dados físicos. Preservar para comparação, sem fixar layout, mecanismo ou dimensões.

A14 avaliou **classes hipotéticas distintas das letras A/B/C do A01**: compartilhamento de 1 acionamento, 3 eixos e 6 independentes. Não cruzar os valores como orçamento dos conceitos A01, nem afirmar que um único motor atende toda a função. Desembolso com reserva:
| Classe proxy | Baixo | Central | Alto |
|---|---:|---:|---:|
| 1 acionamento | R$ 4.445,98 | R$ 5.716,88 | R$ 7.454,50 |
| 3 acionamentos | R$ 5.916,31 | R$ 7.437,51 | R$ 9.529,80 |
| 6 acionamentos | R$ 8.386,53 | R$ 10.364,49 | R$ 13.095,10 |
São hipóteses ilustrativas para sensibilidades de custo, não propostas de compra ou equivalência de desempenho. Excluem totem, reservatórios e ensaios profissionais; não há teto, nem aprovação dos preços. A referência de 100 mm a 5 mm/s levaria 20 s só ida sem carga: estudar acionamentos e trajetória antes de decidir.

## Índice de pesquisas / reaproveitamento
- A01: MIT 2.007 aula 02/milestone 3 + NASA SE Handbook §§4.3/4.4 — funções, interfaces e trade-offs; fontes e cobertura em A01.
- A05: MIT 3.032 aulas 3/5/13/24/35 e solução 1; fichas ArcelorMittal, Outokumpu, Hydro, Röchling; artigos de corrosão (resumos) — dados materiais e lacunas em A05.
- A13: NR-12 e manual MTE (trechos), ISO 12100 (resumo), OSHA eTool (não legislação brasileira), EPA — riscos e limites em A13.
- A14: MIT 2.008 aulas 16/17 (trechos), anúncios HX711, atuadores, células, mancais e metalon — rastreabilidade e cotações pendentes em A14.
Não repetir as mesmas consultas sem justificar atualização ou lacuna; reutilizar notas citadas, não alegar leitura integral.

## Recursos, bloqueios e próxima ação
[Inventário executado](FERRAMENTAS.md): FreeCAD e ParaView (headless) passaram smoke tests; Python/Node e bibliotecas numéricas disponíveis. CalculiX, Gmsh e PyChrono não confirmados. Validação de solver e integração em ambiente de execução é necessária para FEA/MBD/DEM. Não há acesso verificado à cota de uso semanal; não estimar tokens. Usamos quatro agentes, reutilizamos fontes e encerramos a onda no checkpoint.

Próxima ação: aprofundar lacunas relevantes de qualificação (não repetir benchmarks já aprovados), qualificar A02/A03/A04 e demais disciplinas necessárias ao G1, definir envelope útil/curso/cargas, dados de resíduos e condições de limpeza, confirmar laser e materiais locais, estimar alternativas funcionalmente equivalentes e submeter ao coordenador/usuário. Não iniciar CAD executivo, compra ou fabricação. Sem aprovação estrutural, de segurança ou validação física.

## Revisão de fechamento
Em 20/12/2026 o coordenador, A01, A13 e A14 revisaram a decisão. A arquitetura D (cassete X–Z, pesagem e prensa fixas co-localizadas, fila traseira estacionária) é a referência escolhida. Ver [ADR-001](decisoes/ADR-001.md) e [prova de cálculo](testes/ADR-001.py). As opções A/B/C foram rejeitadas para detalhamento nesta revisão. Não confundir escolha com aprovação física/digital. Workflow rev.03 exige resultado decisório e marca bloqueios explicitamente.

## Segunda reabertura — avaliação integrada do responsável
O responsável identificou lacunas de integração entre fachada, aproveitamento espacial, descarga e orçamento integral. O ADR-001 foi suspenso em 20/12/2026, e requisitos MEC-33–38/EST-09–11 foram acrescentados. Onda 1 será reexecutada com A01 (arquitetura), A06 (estrutura), A04 (compactação/descarga), A14 (orçamento integrado). Este registro mantém a decisão anterior apenas como histórico; não ratifica D.

## Resultado da segunda execução
O [ADR-002](decisoes/ADR-002.md) escolhe E como referência única de layout, substituindo D, e rejeita a implementação estudada para construção. O requisito MEC-35 rev.06 distingue três funções (retirada da bandeja da região frontal, elevação e seleção/descarga no subreservatório) sem fixar a implementação ou número de motores. [Estudos, código e auditoria](onda1-revisao/) documentam geometria, estrutura, compactação/descarga e orçamento integrado. Os cenários harmonizados estimam E inicial em R$ 25.387,23 / 43.218,38 / 77.989,50 (baixo/central/alto); ciclo expandido ilustrativo de 21,6 s antes de pesagem/compactação. O gate não está aprovado: evidência analítica e geométrica não substitui simulação física realista, qualificação integral, cotação e ensaios. Próxima ação: redução comprovada de custo/tempo com integração funcional, sem fabricar antes dos gates.

## Terceira execução — rev.04 (21/12/2026)
Exclusivamente planejamento G0/Q, sem arquitetura selecionada. [Checkpoint corrente e arquivos verificados](onda1-planejamento/README.md) substitui conclusões de referência históricas para o novo teto. Teto global R$3500; referência mecânica R$1000 buscando R$500, componentes novos comercialmente disponíveis. G0 entregue e conferido; quatro provas didáticas revisadas, Q parcial, não declarar Onda 1 integralmente concluída nem liberar G1/G2. Nenhuma fabricação ou CAD executivo iniciados.

## Consolidação e transição — 21/12/2026
G0 consolidado com a revisão 04 e evidências preservadas. A execução subsequente de triagem da Onda 2 foi recuperada após interrupção: [checkpoint](onda2/README.md), [ADR-003](decisoes/ADR-003.md). Q permanece parcial por papel; os benchmarks reexecutados não substituem dossiês completos ou revisão independente. G1/G2 bloqueados; nenhum avanço para CAD ou fabricação.
