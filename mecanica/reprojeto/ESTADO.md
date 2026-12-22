# Estado do reprojeto — 22/12/2026

**Onda 2 aberta; G2 ainda não aprovado.** Decisão confirmada: seleção e descarga automáticas, verificação de enchimento e retirada pela equipe, corte IFPA gratuito, sem dobra/solda, preferência peças planas aparafusadas. Responsável não conhece modelo da máquina, trará depois; não presumir corte de aço. [Triagem fabricação plana](onda2-rev05-fabricacao-plana/README.md): cálculo ideal de travessa dupla reduz flecha mas juntas não validadas; EST+FAB plano indicativo R$1021,61 vs R$899,77; custo só diminui se evitar mais R$121,84 de serviços. Cassete rotativo com forro de expulsão reprovado como implementação: R$2321,72 MEC parcial, torque/descarga/travas não comprovados. Q parcial, nenhuma arquitetura ratificada; não liberar CAD. Nenhuma compra/fabricação. Histórico abaixo.

## Histórico
# Estado do reprojeto — 22/12/2026

**Onda 2 aberta (G2 não aprovado).** Responsável confirmou seleção e despejo automáticos, acompanhamento de enchimento e retirada pela equipe treinada, corte gratuito IFPA e ausência de dobra/soldagem, preferência por montagem de peças planas aparafusadas. [ADR-004 atualizado](decisoes/ADR-004.md). Não presumir capacidade de corte, recursos ou frete gratuitos; capacidade/modelo solicitado. Recalcular estrutura e custo com essas restrições, sem reduzir carga (25kg), proteção, teto R$3500 ou confirmação de descarga. Critérios continuam 100% antes de aprovar. Histórico abaixo.

## Histórico
# Estado do reprojeto — 22/12/2026

**Atual: Onda 2 aberta; não encerrada; G2 não aprovado.** Esclarecimento do responsável: reprovação de um candidato não encerra a execução da onda. Continuar iterativamente no mesmo gate até atender 100% dos critérios aplicáveis. No momento a próxima iteração eficaz depende de duas confirmações externas solicitadas: autorização (ou não) de seleção manual do recipiente pelo operador no P01, mantendo descarga/confirmação automáticas e proteções; acesso real a fabricação institucional sem custo ou contratação paga. Até resposta, preservar seleção automática, teto R$3500, não presumir recurso gratuito. [Rodada anterior e matriz](onda2-rev05-rodada2/README.md).

### Sensibilidade de resolução financeira
| Cenário | Pré-MEC | Saldo para MEC | Déficit para MEC R$500 |
|---|---:|---:|---:|
| Otimista não qualificado, fabricação paga | 3453,49 | 46,51 | 453,49 |
| Proteções industriais mais rastreáveis, fabricação paga | 4361,28 | -861,28 | 1361,28 |
| Otimista se fabricação gratuita confirmada | 3173,49 | 326,51 | 173,49 |
| Proteções industriais se fabricação gratuita confirmada | 4081,28 | -581,28 | 1081,28 |

Não são cotações ou mínimos de mercado. A hipótese de fabricação gratuita não aprova o orçamento; não excluir proteções para alcançar números. Sem arquitetura ratificada, não liberar Onda 3. O estado de reprovação abaixo refere-se a resultados de rodada, não encerramento da onda. Nenhuma nova arquitetura, compra ou fabricação.

### Confirmação do responsável — fabricação (22/12/2026)
IFPA disponibiliza gratuitamente a máquina de corte; não há máquinas de dobra e soldagem disponíveis. Não presumir espessura, dimensões, materiais compatíveis ou capacidade de corte (a confirmar). Priorizar peças planas cortadas e montagem por fixadores/encaixes que sejam estruturalmente demonstrados; orçar dobra/soldagem externa quando indispensável, incluindo insumos e frete. Não descontar integralmente a provisão de fabricação: gabaritos, inspeção, fixadores, montagem, ensaios e serviços não confirmados permanecem. Operador do P01 significa membro treinado da equipe experimental sob supervisão, distinto do usuário que deposita; seleção manual do recipiente ainda NÃO autorizada. Manter seleção automática e proteções vigentes até decisão expressa. Onda 2 aberta; sem aprovação G2.

## Histórico preservado
# Estado do reprojeto — 22/12/2026

**Corrente: Onda 2 rev.05 rodada 2 reprovada, Q parcial, G1/G2 bloqueados.** [Relatório](onda2-rev05-rodada2/README.md), [matriz dos 50 IDs](onda2-rev05-rodada2/MATRIZ.csv). Três grupos e coordenação investigaram correia reversível, piso retrátil/indexação e proteção comercial/dupla barreira/chave retida. Composição otimista não qualificada pré-MEC R$3453,49, sobra R$46,51; proteção industrial mais rastreável R$4361,28 sem MEC. Mecanismos parciais R$2311,32/3280,84, contraprovas de descarga e tração. Não selecionar arquitetura nem liberar CAD. Perguntas sobre seleção manual experimental e recursos reais IFPA enviadas; manter requisitos até resposta, não presumir disponibilidade ou doação. P02 somente plano. 100% critérios obrigatórios não demonstrados: Onda 2 reprovada, não concluir falsamente. Nova rodada condicionada às evidências explícitas do relatório; não repetir triagem idêntica.

## Histórico
# Estado do reprojeto — 22/12/2026

**Corrente: G0 consolidado, Q parcial, Onda 2 rev.05 aberta; G1/G2 bloqueados.** [Retomada e evidências](onda2-rev05/README.md). Três grupos de especialistas retomaram estudos direcionados. Câmara fixa com expulsor bidirecional eliminada nesta composição: contraexemplo de folga/descarga, caixa incompatível com envelope e custo indicativo R$5839,44 com telão VGA proxy, incompleto. Subtotal pré-mecânica R$4462,62 já acima do teto. Não selecionar referência, não avançar CAD, compra ou fabricação. Próxima evidência: cotações integradas de estrutura, segurança, HMI e serviços; margem não-mecânica alvo ≤R$2500 (MEC referência R$1000) ou ≤R$3000 (MEC meta R$500); se caminho não demonstrado, solicitar decisão do responsável, não reduzir segurança/carga. Q específico complementar, estudos anteriores preservados. P02 apenas plano conforme ADR-004.

## Histórico
# Estado do reprojeto — 21/12/2026

**Estado corrente: G0 consolidado, Q parcial, Onda 2 aberta; G1/G2 não aprovados.** A avaliação do responsável gerou [ADR-004](decisoes/ADR-004.md), workflow rev.05, MEC rev.08 e EST rev.04. P01 experimental supervisionado, capacidade inicial funcional e retirada/controle manual do enchimento conforme risco; P02 expansão multidirecional documental. Retirada preferência XZ; nenhuma arquitetura selecionada. Teto total R$3500; referência mecânica R$1000 buscando R$500; manter carga, segurança, eficiência e descarga ativa. Próxima ação: resolver Q restante e G1/G2 na mesma onda, usando provas já úteis, sem CAD executivo nem fabricação; não propor referência de estudo como entrega final. A aprovação requer um único conceito que satisfaça os gates conceituais e revisão independente; simulação física digital e ensaios posteriores continuam indispensáveis.

## Histórico anterior
# Estado do reprojeto — 21/12/2026

**Checkpoint corrente: planejamento da Onda 1/G0 consolidado; Q parcial; Onda 2 triagem executada, G1/G2 bloqueados.** [Relatório integrado e evidências](onda2/README.md). [ADR-003](decisoes/ADR-003.md) define XZ apenas como referência para otimização, não ratifica arquitetura. Implementação estudada rejeitada: orçamento J indicativo R$9.279,51; sensibilidade XZ R$9.403,69 sem BOM equivalente; ciclo XZ parcial 20,674/23,874s, descarga e segurança não comprovadas. Seis scripts reproduzidos sem divergência; Q integral não demonstrado. A14 interrompido antes do dossiê final. Nenhum CAD, compra, fabricação ou validação física. Não avançar Onda 3. Próxima ação: resolver Q por papel e bloqueios do checkpoint dentro da Onda 2, antes de decisão ratificada.

## Histórico anterior (preservado; não é o estado corrente)

# Estado do reprojeto — 21/12/2026

**Fase atual: Onda 1 rev.04, planejamento integrado G0 entregue e conferido; Q inicial parcial, quatro provas revisadas e aprovadas no escopo didático. Não liberar G1/G2.** A arquitetura E do ADR-002 permanece histórica, não obrigatória; nenhum conceito foi selecionado nesta rodada. [Checkpoint corrente](onda1-planejamento/README.md).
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

G0 e a decisão de referência não liberam modelagem executiva, compra ou fabricação. Próxima ação: complementar Q dos quatro papéis conforme dossiês e qualificar A02/A03/A04/A06/A11/A12/A15/A16 antes de suas tarefas de Onda 2. G1/G2 e CAD executivo bloqueados até critérios. Não impor topologia histórica; não repetir provas aprovadas sem nova evidência.

Avaliação do responsável acrescentou MEC-33–38 e EST-09–11. ADR-001 superado. A nova onda entregou escolha de layout e bloqueio comprovado da implementação estimada, sem alegar validação inexistente. Preservar evidências anteriores.

## Revisão integrada
Evidências reproduzíveis e harmonização em [onda1-revisao](onda1-revisao/). A01/A06/A04/A14 executaram estudos limitados, não qualificação integral; o dossiê de A04 foi reconstruído a partir da evidência disponível. Estimativa central inicial E: R$ 43.218,38 incluindo estrutura e reserva; ciclo ilustrativo expandido 21,6 s somente transporte/expulsão. Não liberar CAD executivo.

## 21/12/2026 — nova base aprovada pelo responsável
Teto global R$3500, referência mecânica R$1000 buscando R$500. Onda 1 retorna ao planejamento e qualificação inicial; arquitetura E não é obrigatória. Planejamento rev.04 executado; quatro especialistas e um agente de auditoria, com revisão e reexecução independente pelo coordenador. Q integral não comprovado. Não liberar G1/G2 ou fabricação. Próximo passo: completar Q individual com lacunas documentadas, sem iniciar concepção até liberação correspondente. Preservar histórico.

### Evidência corrente
Links: [A01](onda1-planejamento/A01/dossie.md), [A05](onda1-planejamento/A05/A05.md), [A13](onda1-planejamento/A13/A13.md), [A14](onda1-planejamento/A14/A14.md), [plano](onda1-planejamento/coordenacao/PLANO.md). 49 IDs rastreados, 12 protocolos previstos; 17 arquivos de evidência verificados. Benchmark econômico hipotético não é orçamento real. Nenhum CAD ou mecanismo novo.
