# CIRVALT ONE · P01 — workflow de engenharia multiagente
**Rev. 04 | 21/12/2026 | Planejamento da execução; não é GitHub Actions nem orquestrador automático.**

## Missão e regras
Aplicar [requisitos mecânicos](REQUISITOS-MECANICOS.md) e [estruturais](REQUISITOS-ESTRUTURAIS.md). Preservar [projeto histórico](../p01/README.md); não transformar hipótese em decisão, resultado calculado em teste físico ou animação em certificação. O coordenador responde ao usuário e controla gates, orçamento, dependências, interfaces e integração. Cada especialista tem escopo próprio; nenhum se autoaprova. Os agentes são assistentes de pesquisa/engenharia, não profissionais licenciados nem pessoas que receberam diplomas.

## 1. Equipe prevista
Papéis lógicos: criar em ondas conforme a disponibilidade de subagentes (não assumir execução ilimitada). Especialistas entregam arquivos em seus escopos; coordenador integra. Um agente pode ter mais de um papel somente se demonstrar competência em cada um; autor e revisor não podem coincidir.

| ID | Área / responsabilidade | Prova de competência prévia | Entregável |
|---|---|---|---|
| A01 | Arquitetura e requisitos | Comparar 3 arquiteturas, diagramas de fluxo/interfaces, matriz de trade-offs | Alternativas e interfaces |
| A02 | Recepção, pesagem e bandeja | Equilíbrio, reação excêntrica e erro de medição vs referência | Dimensionamento e calibração |
| A03 | Transporte e elevação | Cinemática, força, potência, energia e estado seguro em falha | Alternativas de transporte |
| A04 | Compactação e descarga | Benchmark de força/deformação/contato; análise de bloqueio e limites dos materiais | Câmara e mecanismo de descarga |
| A05 | Materiais e corrosão | Matriz de materiais com fichas e propriedades justificadas | Seleção e revestimentos |
| A06 | Estrutura e reservatório | Viga e tombamento com solução analítica; volume útil e massa cheia | Estrutura e variantes de altura |
| A07 | CAD paramétrico e montagem | Conjunto editável, STEP, BOM e teste de interferências | CAD, vistas, desenhos |
| A08 | FEA e resistência | Viga analítica vs solver e refinamento de malha; caso não linear quando aplicável | Relatórios de resistência e fadiga |
| A09 | Dinâmica/MBD | Pêndulo, mecanismo com juntas e motor, energia/reação e refinamento temporal | Ciclo dinâmico e forças |
| A10 | Resíduos/DEM e contatos | Inclinação/atrito/impacto e ângulo de repouso; explicar limitações do DEM esférico | Trajetória e cenários de resíduos |
| A11 | Fabricação e montagem | Plano de corte, dobra, solda/fixação, tolerâncias, inspeção e montagem | Manual e arquivos de fabricação |
| A12 | Manutenção e limpeza | FMEA, seleção de vedação/lubrificação e custo de vida útil | Plano de revisão e higienização |
| A13 | Segurança e contingência | Matriz de perigos, mitigação, critérios de teste e análise de falha | Proteções e condições de parada |
| A14 | Orçamento e suprimentos | BOM de exemplo com fontes comparáveis e rastreáveis | Custo, opções e disponibilidade |
| A15 | Integração e ensaios independentes | Reproduzir benchmark de outro especialista e verificar rastreabilidade | Auditoria de evidências e plano físico |
| A16 | Controle e interfaces eletromecânicas | Máquina de estados com perda de energia, rede e sensor; provar transições seguras | Interface e sinais; não implementar backend nesta fase |

## 2. Portão Q — qualificação antes do projeto
Um resumo superficial ou alegação de ter feito um curso não aprova ninguém.
1. Ler as especificações e registrar questões, pré-requisitos e limites da atribuição.
2. Pesquisar em fontes primárias: cursos abertos de universidades, textos científicos, documentação e fichas de fabricantes, normas e manuais oficiais. Verificar pertinência/versão. Ler todos os módulos gratuitos relevantes ao papel, incluindo exercícios; se um curso integral acessível for escolhido, registrar cada módulo efetivamente estudado, atividades e cobertura. Se seção ou artigo estiver indisponível, dizer isso e buscar alternativa. Não declarar leitura integral sem evidência, não fingir atividades presenciais, não alegar certificação.
3. Produzir dossiê de qualificação com URL/autor/edição/data de acesso, seção, notas próprias, fórmulas/hipóteses, exemplos, limitações, exercícios resolvidos e bibliografia de artigos pertinentes. Contrastar fontes conflitantes. Fornecer links, não copiar material protegido integralmente. Registrar pesquisas até obter cobertura necessária; ausência de fonte confiável bloqueia a conclusão.
4. Executar a prova prática da tabela com entradas, saída numérica, solução de referência independente e script/arquivo reproduzível. Definir tolerância antes (por exemplo, erro <=5% em um benchmark simples de viga, sem tratar como margem de segurança universal). Refinar malha/passo quando aplicável, registrar discrepâncias. Para áreas não numéricas, checklist objetivo. 
5. Revisor distinto roda novamente os testes e desafia as hipóteses. Coordenador marca Q_APROVADO apenas com evidência satisfatória; Q_REPROVADO exige estudo/correção/reteste. Competência não se transfere automaticamente para outro papel. Qualificação não equivale a formação profissional/habilitação.

## 3. Trilhas iniciais verificadas (não cursadas nesta preparação)
Material de partida, a ampliar por pesquisa de artigos peer-reviewed e catálogos específicos dos componentes.
- A01/A02/A03: [MIT 2.007 Design and Manufacturing I](https://ocw.mit.edu/courses/2-007-design-and-manufacturing-i-spring-2009/) e [MIT 2.001 Mechanics & Materials I](https://ocw.mit.edu/courses/2-001-mechanics-materials-i-fall-2006/). Resolver listas e consultar soluções; atualizar parâmetros para o projeto.
- A04/A05: [MIT 3.032 Mechanical Behavior of Materials](https://ocw.mit.edu/courses/3-032-mechanical-behavior-of-materials-fall-2007/) (elasticidade, plasticidade, fratura); confrontar fichas de materiais e ensaios representativos de resíduos, não extrapolar um material homogêneo a todos.
- A06: [MIT 1.050 Solid Mechanics](https://ocw.mit.edu/courses/1-050-solid-mechanics-fall-2004/), 2.001 acima, manual de aplicação NR-12 e [orientação IEC sobre IP](https://www.iec.ch/ip-ratings); não declarar conformidade só pelo resumo.
- A07: [documentação FreeCAD](https://github.com/FreeCAD/FreeCAD-documentation), [tutorial PartDesign](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Creating_a_simple_part_with_PartDesign.md). Tutorial não equivale a curso completo; complementar com curso aberto e teste.
- A08: [MIT 2.092 FEA I](https://ocw.mit.edu/courses/2-092-finite-element-analysis-of-solids-and-fluids-i-fall-2009/) e [MIT 2.094 FEA II](https://ocw.mit.edu/courses/2-094-finite-element-analysis-of-solids-and-fluids-ii-spring-2011/); curso utiliza ADINA, transferir conceitos e validar no solver escolhido. CalculiX/FreeCAD são candidatos, não ferramentas instaladas/qualificadas.
- A09: [MIT 2.003SC Engineering Dynamics](https://ocw.mit.edu/courses/2-003sc-engineering-dynamics-fall-2011/) e [PyChrono tutoriais v9](https://api.projectchrono.org/9.0.0/tutorial_table_of_content_pychrono.html).
- A10: [Chrono DEM tutoriais](https://api.projectchrono.org/development/tutorial_table_of_content_chrono_dem.html), [contatos Chrono v9](https://api.projectchrono.org/9.0.0/collisions.html). Fixar versão realmente usada; calibrar atrito/restituição/rigidez efetivos. Sacolas e papelão deformáveis exigem método e dados adequados.
- A11/A14: [MIT 2.008 Design and Manufacturing II](https://ocw.mit.edu/courses/2-008-design-and-manufacturing-ii-spring-2025/lists/lecture-notes/) (cortes, união, montagem, custo, variação). A14 deve coletar 2–3 ofertas comparáveis se possível; registrar fornecedor, URL, data/validade, estoque, prazo, NF, impostos, frete para Bragança, reaproveitamento e mão de obra separada. Marcar estimado/cotado/verificado.
- A12: [SKF Bearing Maintenance Handbook](https://www.skf.com/binaries/pub12/Images/0901d1968013be94-SKF-bearing-maintenance-handbook---10001_1-EN%281%29_tcm_12-463040.pdf), [SKF grease life](https://evolution.skf.com/us/grease-life-in-lubricated-for-life-deep-groove-ball-bearings-4/), [igus autolubrificação](https://toolbox.igus.com/motion-plastics-blog/how-the-dry-run-works-in-self-lubricating-plain-bearings/). Usar fichas específicas e avaliar condições severas.
- A13/A16: [NR-12 oficial 2024](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/nr-12-atualizada-2024.pdf/view), [manual MTE](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/manuais-e-publicacoes/manual-de-aplicacao-da-nr-12.pdf/@@download/file), [ISO 12100 resumo oficial](https://www.iso.org/standard/12100?browse=tc). A13/A16 buscar literatura adicional sobre controle seguro e falhas conforme arquitetura; texto integral ISO pode ser pago, não alegar leitura/conformidade.
- A15: [NASA-STD-7009B](https://standards.nasa.gov/standard/nasa/nasa-std-7009) como referência de V&V e credibilidade, não certificação. Checar dados, critérios, incerteza, resultados e reprodutibilidade independentes.

## 4. Estados e ondas de trabalho
| Gate | Trabalho | Saída exigida / condição |
|---|---|---|
| G0 | Base de requisitos, inventário legado e limites | IDs e pendências documentados, escopo sem retroagir modelo anterior |
| Q | Onda de estudo e prova dos especialistas | Cada papel qualificado por evidência, revisado; bloqueia trabalho técnico de responsabilidade até aprovação |
| G1 | A01–A06, A11–A14 concebem alternativas em paralelo | Arquiteturas comparadas, custo preliminar, riscos, interfaces; rejeitar hipóteses inviáveis |
| G2 | A01/A14/A06 consolidam solução, custos e variantes | Decisão registrada com usuário; tamanho inicial do depósito condicionado a orçamento e capacidade útil. Não congelar arquitetura antes disso |
| G3 | A02–A07 e A11 detalham subconjuntos em paralelo | CAD editável, BOM, propriedades, interfaces, desenhos preliminares; revisão de montagem e fabricação |
| G4 | A08–A10/A13/A15 e autores simulam | Matriz normal/adversa/extrema; V&V, malha/passo, evidência bruta, reprodução, limitações; correção até critérios atendidos ou bloqueio explícito |
| G5 | Integração virtual e orçamento final | Interfaces e ciclo testado, colisões, massa/capacidade, custos/fornecedores, variantes do reservatório, revisão independente |
| G6 | Revisão humana de engenharia e plano físico | Supervisão, avaliação de riscos, plano de testes, liberação de fabricação por responsáveis competentes |
| G7 | Fabricação modular, ensaios físicos e primeira integração supervisionada | Comparar simulação x medição, aceitar somente dentro do escopo comprovado; operação pública depende da avaliação de segurança e autorização aplicável |

Ondas de agentes: coordenador delega até a capacidade de concorrência disponível, com tarefas independentes; começa Q por especialistas de arquitetura/segurança/materiais e simulação. Em seguida Q dos demais, alternando pesquisa, benchmarks e auditoria; G1 só inicia por papéis qualificados. Reutilizar agentes com escopo claro; não declarar 16 instâncias simultâneas. Revisores cruzados não podem revisar o próprio trabalho. Manter tópicos bloqueados à espera de dados reais (máquina laser, materiais locais, ensaios), não inventar dados para avançar.

## 5. Contrato de arquivos e controle
Para próxima execução, criar conforme produção (não são artefatos existentes):
- `qualificacao/Axx.md` — dossiê, módulos estudados, exercícios, benchmarks, revisor, estado.
- `decisoes/ADR-xxx.md` — opções, evidências, trade-offs, decisão e responsável.
- `interfaces/ID.md` — dimensões, carga/envelopes, tolerâncias e responsabilidades.
- `projeto/Axx/` — entregáveis para cada especialista; CAD/STEP/BOM/dados/fontes.
- `testes/ID/` — protocolo, inputs, script, versão, dados brutos, relatório, saídas e critérios.
- `orcamento/` — BOM, fontes/cotações, alternativas, reserva e comparação.
- `ESTADO.md` — registro de progresso e bloqueios a atualizar após cada gate.

Cada entrega deve conter requisito(s) ID, premissas, fontes, entradas, resultados, dados ausentes, revisão/commit, dependências e próxima ação. Ferramentas/código versionados, licenças respeitadas; não publicar dados pessoais, credenciais ou documentos privados de fornecedores. Trabalhar em branches por módulo (`reprojeto/Axx-...`), sem sobrescrever outras áreas. PR com testes/verificação; coordenador resolve interfaces e consolida. O projeto histórico permanece consultável; alterações nele precisam de decisão separada.

## 6. Critério de conclusão
Não marcar "concluído" se faltar benchmark, propriedade física, teste, evidência, revisão ou condição de segurança. Registrar falhas e correções; sem autoaprovação. O projeto digital pode ser aceito apenas para as condições simuladas, com incerteza declarada e revisão independente. Sem alegar fabricação, testes físicos ou conformidade antes de realizados/avaliados.

## 7. Protocolo de controle de recursos e retomada (Rev. 02)
- Executar em ondas de até quatro especialistas simultâneos nesta estratégia inicial; coordenador revisa e integra. O limite efetivo depende do ambiente e da conta. Não presumir acesso a medidor de cota, não inventar tokens consumidos e não prometer concluir todas as fases antes do reset.
- Definir escopo e entregável pequeno antes de delegar. Onda 1: A01 planejamento de arquitetura/interfaces, A05 materiais, A13 segurança/contingência, A14 orçamento/viabilidade; exclusivamente planejamento e Q, conforme seção 9. Infraestrutura e auditoria pelo coordenador; outras áreas permanecem pendentes. G1 completo só após qualificação das disciplinas relevantes.
- Reutilizar trilhas já documentadas e referências lidas mediante registro do que foi efetivamente estudado. Criar índice de pesquisas com URL, escopo, seções, responsável, data e evidência; evitar múltiplas buscas iguais. Ausência de prova prática não é dispensada pelo reaproveitamento de notas.
- Dar prioridade a perguntas que invalidam arquiteturas (carga, percurso, riscos, fabricação e custo). Separar evidência em fatos com fonte, suposições, estimativas e pendências. Não pesquisar indefinidamente: quando duas tentativas de obtenção de uma informação essencial não resolverem, registrar bloqueio/alternativa e seguir apenas com partes independentes. Escalonar novas buscas se a decisão exigir.
- Executar scripts e benchmarks reproduzíveis em ferramentas disponíveis, guardar entradas, saídas e versões, evitar repetir execução sem necessidade. Registrar inventário e testes de disponibilidade antes da simulação; presença de executável não prova funcionamento, nem modelo físico validado. Não instalar pacotes grandes sem justificativa e disponibilidade.
- Usar janela de trabalho limitada por unidade de entrega e checkpoint no fim de cada prova ou bloqueio. Persistir no repositório dossiê, código, resultados, fontes, revisão, estado, IDs, dependências e próxima ação. Ao retomar, ler ESTADO.md, documentos existentes e somente fontes pertinentes. Nunca presumir que agentes de uma sessão passada continuem em execução.
- Revisão independente: outro agente ou coordenador que não criou a prova verifica método, reproduz execução e registra diferenças. Qualificação parcial e bloqueio são resultados válidos; não aprovar por pressão de cota.
- Indicar custo de uso apenas qualitativamente/enquanto não houver medidor de cota verificado. Se usuário informar saldo baixo, priorizar checkpoints e interromper após a onda ou ponto seguro; consultar usuário antes de ampliar escopo. Nenhuma ação posterior autônoma ou em segundo plano é prometida sem mecanismo de execução disponível.
- Checkpoint mínimo: ID de onda, tarefa, status, arquivos/commits, decisão, evidência, bloqueio, custo/tempo observável se disponível, próxima ação. Estado do fluxo: G0 -> Q -> G1...; Q parcial nunca libera G1 completo. A qualificação inclui leitura relevante verificável; se não completar a cobertura planejada, registrar o restante em vez de declarar curso integral.

## 8. Protocolo de fechamento de decisões (Rev. 03)
- Resultado de pesquisa, alternativas, pontuações e benchmarks são meios, não a entrega final de uma etapa de decisão. Uma etapa de decisão só termina com uma opção de referência explicitamente escolhida, razões técnicas e econômicas, requisitos rastreados, condições de validade, riscos e alternativas rejeitadas justificadamente. Não entregar um ranking aberto como decisão.
- Definir antes da análise as prioridades derivadas dos requisitos, critérios eliminatórios e critérios de comparação. Usar fontes primárias e artigos pertinentes, geometria, cálculos, dados verificáveis, simulações adequadas e análise de sensibilidade; evitar pontuações arbitrárias sem vínculo com mecanismos reais. Se ferramentas, evidências ou dados faltarem, esgotar caminhos razoáveis e propor um ensaio específico de resolução.
- Estados distintos: DECIDIDO (escolha de referência documentada, argumentos e critérios), VALIDADO_DIGITALMENTE (provas quantitativas reproduzíveis do modelo específico), VALIDADO_FISICAMENTE (medição/ensaios reais), BLOQUEADO (dado ou evidência essencial impossível de obter agora; não equivale a concluído). Não forçar uma conclusão factual ou alegar segurança/viabilidade comprovada onde ela não existe.
- Decisões de arquitetura podem ser fechadas antes do dimensionamento e da validação física, desde que não aleguem que todos os requisitos foram satisfeitos. Congelar a opção de referência no escopo da etapa para evitar retrabalho; parâmetros ainda não dimensionados são tarefas objetivas da etapa seguinte, não uma lista aberta de opções arquiteturais.
- Cada decisão deve identificar quando reabrir: falha de requisito obrigatório, evidência contraditória, mudança de orçamento/interface ou risco não mitigável. Não reabrir por preferência subjetiva. Se não há prova suficiente nem para uma escolha de referência racional, o portão permanece bloqueado, com plano de resolução, responsável e próxima evidência; não reportar a onda como concluída ou validada.
- Especialistas devem produzir decisões no limite do próprio escopo, com revisão independente. Coordenador integra e decide conflitos explicitamente; resultados de qualificação não autorizam fabricação, compra nem operação pública. Segurança e qualidade não podem ser trocadas por custo ou conveniência.

## 9. Revisão 04 — planejamento orientado ao custo (21/12/2026)
Onda 1 é exclusivamente planejamento e qualificação inicial: definir requisitos, interfaces, estratégia de pesquisa, critérios eliminatórios, orçamento e provas de competência. Não congelar arquitetura nem antecipar CAD, simulação integral ou fabricação. Onda 2: mecanismos e concepção integrada (G1/G2); Onda 3: CAD e simulação (G3/G4); Onda 4: fabricação planejada, orçamento final e validação (G5–G7, com revisão humana antes de fabricar). Q é obrigatório por papel antes de sua atividade técnica. Missão única: protótipo funcional seguro e expansível até R$3500 de desembolso total; referência mecânica R$1000, buscar R$500 sem impor teto rígido por categoria. Componentes novos comercialmente disponíveis; doações/reuso apenas economia adicional. Recursos IFPA somente após confirmação. ADR-002 é histórico, não restrição arquitetural. A01 define interfaces e critérios; A05 materiais/fabricação; A13 segurança; A14 orçamento e disponibilidade. Cada papel entrega dossiê especializado, benchmark reproduzível e revisão distinta. Critérios de passagem: requisitos rastreados, plano de provas, orçamento-alvo integrado, Q comprovado; não confundir plano com viabilidade demonstrada. Erros exigem correção e reteste; não prometer ausência absoluta de erros.
