# Estado do reprojeto — 20/12/2026

**Fase atual: Onda 1 reexecutada; arquitetura de referência E selecionada no [ADR-002](decisoes/ADR-002.md), gate de engenharia bloqueado.** A implementação estudada não está aprovada para fabricação: custo e tempo de ciclo insatisfatórios e validação física/digital ainda não realizada.
Protocolo de controle rev. 02 publicado; quatro dossiês e scripts entregues; quatro benchmarks reproduzidos independentemente no escopo definido. Revisão de segurança encontrou e corrigiu lacuna lógica de isolamento, persistindo limitações. Cursos integrais/qualificação completa, modelo final e ensaios físicos não realizados. Ver [checkpoint da onda 1](ONDA-01.md), [inventário](FERRAMENTAS.md) e [script de auditoria](testes/REVISAO-ONDA1.py).

| Papel | Estado | Próxima evidência |
|---|---|---|
| A01 | Q_PARCIAL_BENCHMARK_APROVADO | Complementar formação/escopo; consultar [dossiê](qualificacao/A01.md) |
| A02 | Q_PENDENTE | Dossiê, benchmark e revisão independente |
| A03 | Q_PENDENTE | Dossiê, benchmark e revisão independente |
| A04 | Q_PENDENTE | Dossiê, benchmark e revisão independente |
| A05 | Q_PARCIAL_BENCHMARK_APROVADO | Complementar formação/escopo; consultar [dossiê](qualificacao/A05.md) |
| A06 | Q_PENDENTE | Dossiê, benchmark e revisão independente |
| A07 | Q_PENDENTE | Dossiê, benchmark e revisão independente |
| A08 | Q_PENDENTE | Dossiê, benchmark e revisão independente |
| A09 | Q_PENDENTE | Dossiê, benchmark e revisão independente |
| A10 | Q_PENDENTE | Dossiê, benchmark e revisão independente |
| A11 | Q_PENDENTE | Dossiê, benchmark e revisão independente |
| A12 | Q_PENDENTE | Dossiê, benchmark e revisão independente |
| A13 | Q_PARCIAL_BENCHMARK_APROVADO | Complementar formação/escopo; consultar [dossiê](qualificacao/A13.md) |
| A14 | Q_PARCIAL_BENCHMARK_APROVADO | Complementar formação/escopo; consultar [dossiê](qualificacao/A14.md) |
| A15 | Q_PENDENTE | Dossiê, benchmark e revisão independente |
| A16 | Q_PENDENTE | Dossiê, benchmark e revisão independente |

Bloqueios: capacidade real da máquina laser, envelope e materiais de resíduos, arquitetura, dados ambientais, critérios de pesagem, vida útil/fluxo, orçamento final, capacidade e altura do depósito. A estrutura e depósito inicial serão definidos mediante orçamento e viabilidade; a expansão é requisito.

G0 e a decisão de referência não liberam modelagem executiva, compra ou fabricação. Próxima ação: otimizar exclusivamente a referência E segundo o [ADR-002](decisoes/ADR-002.md), reduzindo acionamentos e massa móvel, dimensionando funções de retirada, elevação e seleção de destino, e integrando estrutura e orçamento; qualificar A02/A03/A04 e demais papéis relevantes. D foi superada. Completar lacunas de qualificação documentadas sem repetir provas aprovadas. G1 completo e CAD executivo bloqueados até os critérios. Não desenvolver alternativas descartadas sem nova evidência.

Avaliação do responsável acrescentou MEC-33–38 e EST-09–11. ADR-001 superado. A nova onda entregou escolha de layout e bloqueio comprovado da implementação estimada, sem alegar validação inexistente. Preservar evidências anteriores.

## Revisão integrada
Evidências reproduzíveis e harmonização em [onda1-revisao](onda1-revisao/). A01/A06/A04/A14 executaram estudos limitados, não qualificação integral; o dossiê de A04 foi reconstruído a partir da evidência disponível. Estimativa central inicial E: R$ 43.218,38 incluindo estrutura e reserva; ciclo ilustrativo expandido 21,6 s somente transporte/expulsão. Não liberar CAD executivo.

## 21/12/2026 — nova base aprovada pelo responsável
Teto global R$3500, referência mecânica R$1000 buscando R$500. Onda 1 retorna ao planejamento e qualificação inicial; arquitetura E não é obrigatória. Planejamento rev.04 registrado; execução especializada e revisão independente desta rodada ainda não realizadas. Não liberar G1/G2 ou fabricação. Próximo passo: Q de A01/A05/A13/A14 com foco em interfaces, materiais/fabricação, segurança e custo comercial comprovável. Preservar histórico.
