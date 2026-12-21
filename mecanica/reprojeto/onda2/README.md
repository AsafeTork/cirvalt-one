# CIRVALT ONE · P01 — checkpoint Onda 2
**Checkpoint histórico.** [ADR-004](../decisoes/ADR-004.md) e workflow rev.05 substituem a referência de otimização e o escopo de expansão física. Dados e reprovações abaixo permanecem válidos para as hipóteses antigas, não constituem decisão P01 atual.
**21/12/2026 | Workflow rev.04 | G0 entregue; Q parcial; G1/G2 bloqueados.**
Esta execução recupera os especialistas e o trabalho interrompido por limite de execução. É triagem técnica de concepção, não execução autorizada de G1/G2 enquanto Q faltar. Não houve CAD, modelo físico integral, ensaio físico, compra ou fabricação. Requisitos mecânicos rev.07 e estruturais rev.03 mantidos.

## 1. Consolidação da Onda 1 e evidência Q
A Onda 1 rev.04 tem planejamento entregue, 49 requisitos rastreados, 12 protocolos previstos, quatro benchmarks didáticos revisados e 17 arquivos conferidos em [onda1-planejamento](../onda1-planejamento/README.md). Q integral não foi comprovado. O trabalho seguinte envolveu seis grupos de especialistas (papéis, não pessoas habilitadas); autoria preservada. Não transferir Q automaticamente entre papéis.

| Grupo | Evidência recuperada | Disposição Q |
|---|---|---|
| A01/A02/A03 | mensagens e reconstrução da coordenação; sem dossiê/script de origem completos | A01 benchmark prévio permanece; A02/A03 parcial sem aprovação |
| A04/A10 | [relatório](A04/A04.md), [prova](A04/A04.py) | prova de geometria ideal/atrito reproduzida; Q parcial, não valida matéria deformável |
| A05/A06/A11/A12 | [prova](estrutura2/benchmark.py), [saída](estrutura2/benchmark-output.txt); reconstrução | viga e geometria reproduzidas; Q parcial, sem parecer completo de fabricação/corrosão/manutenção |
| A13/A16 | [relatório](seguranca/A13-A16.md), [falhas](seguranca/benchmark.py), [controle](seguranca/benchmark_controle.py) | provas lógicas reproduzidas; Q parcial, não demonstra proteção real |
| A14 | [BOM J](economia2/bom.csv), execução interrompida antes do dossiê final | benchmark prévio permanece; lista de anúncios/provisões auditada aritmeticamente, sem equivalência funcional |
| A15 | [auditoria](auditoria2/A15.md), [oráculo](auditoria2/oraculo.py) | revisão independente de quatro scripts e contraexemplos; Q parcial (V&V física pendente) |

Coordenador reexecutou seis scripts e comparou saídas por diff: todas as saídas byte a byte iguais às recebidas. Os scripts da coordenação são autoria própria, revisão independente ainda não comprovada. Usar Python 3, a partir da pasta onda2; executar A04/A04.py, estrutura2/benchmark.py, seguranca/benchmark.py, seguranca/benchmark_controle.py, auditoria2/oraculo.py, coordenacao/integracao.py e coordenacao/orcamento.py. Não converter sucesso de asserção em aprovação do equipamento. Trilha metodológica [NASA-STD-7009B](https://standards.nasa.gov/standard/nasa/nasa-std-7009) e [manual NR-12](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/manuais-e-publicacoes/manual-de-aplicacao-da-nr-12.pdf); sem declaração de conformidade.

## 2. Decisão
[ADR-003](../decisoes/ADR-003.md): referência única de **otimização conceitual** XZ retilínea, cassete fechado de piso fixo, prensa de doca por quatro faces, expulsão longitudinal positiva e dois subreservatórios fixos expansíveis. Rejeitar a implementação estimada presente, inclusive a J, para construção. Não ratificar G2: não demonstrados custo, tempo, descarga integral, segurança/retensão e envelopes. A decisão não é congelamento de arquitetura definitiva (MEC-38); a referência serve exclusivamente para resolução objetiva e comparação futura após Q. Não usar outra arquitetura histórica como obrigatória.

## 3. Resultado quantitativo integrado
| Indicador | Inicial | Expandida |
|---|---:|---:|
| altura hipotética dos dois recipientes (cada 50×50cm) | 80cm | 120cm |
| capacidade geométrica total | 400 L | 600 L |
| capacidade útil proxy (3cm livres e 75% ocupação) | 288,75 L | 438,75 L |
| área ocupada protótipo (sem serviço) | 1,659 m² | 1,659 m² |
| curso vertical hipotético | 20cm | 60cm |
| XZ transporte ida/volta | 10,619s | 13,819s |
| XZ com prensa/ejeção nominal | 20,674s | 23,874s |
| J com prensa/ejeção nominal | 17,657s | 19,435s |

O tempo é subtotal otimista (sem estabilização de pesagem, porta, intertravamentos, detecção de vazio, docagens ou recuperação). J mais rápida no proxy não significa viável: curva de 8cm a 0,45m/s, aceleração lateral 2,53m/s²; potência gravitacional instantânea de subida ~176,58W para massa móvel postulada 40kg, contra 98,10W em XZ a 0,25m/s. Sem margens de perdas e potências reais. A rejeição da descarga lateral centrada advém de contraexemplo geométrico em A15; descarga longitudinal ainda depende de ponte, forças e cobertura. O [script integrado](coordenacao/integracao.py) e [saída](coordenacao/integracao-output.txt) harmonizam as hipóteses, não são CAD.

Doca de prensagem com quatro faces de curso curto (hipótese 5cm), reações isoladas da balança; uma face é reutilizada como expulsor, retorno positivo. Forças de descarga de 79,05 N neutra, 242,625 N adversa e 756,2 N crítica excedem o limite provisório de 200 N nos dois últimos casos. A cobertura nominal 95,7% do expulsor não garante retirada de películas/fios. Não limitar arbitrariamente formato do usuário; definir materiais perigosos e falha segura, jamais forçar material desconhecido.

## 4. Orçamento integrado – não cotação final
A14 registrou BOM da variante J antes da interrupção. A soma independente por Decimal ([prova](coordenacao/orcamento.py), [saída](coordenacao/orcamento-output.txt)):
| Grupo | R$ |
|---|---:|
| Estrutura | 1.570,93 |
| Reservatório | 561,70 |
| Mecânica J | 2.811,73 |
| Eletrônica | 1.572,36 |
| Segurança | 1.772,79 |
| Fabricação | 440,00 |
| Logística | 350,00 |
| Reserva | 200,00 |
| **Total indicativo J** | **9.279,51** |

R$5.469,51 anúncios, R$3.610,00 provisões e R$200 reserva. Excesso de R$5.779,51 sobre teto; redução necessária 62,28% sobre o estudo. Comparação XZ puramente de sensibilidade: trocando motor J R$790 por Z R$490 + X R$364,28 e somando driver R$59,90, R$9.403,69 (mecânica R$2.876,01); com motor Z a R$790, R$9.703,69. **Não é BOM XZ:** guias lineares, transmissão, retenção, fontes, montagem, proteções, desempenho e frete não equivalentes ou confirmados; não interpretar preços como limites mínimos de mercado. Preços indicativos declarados pelos responsáveis: [Z](https://www.mercadolivre.com.br/motor-bike-bicicleta-triciclo-patinete-24v-250w-dc-escovado/up/MLBU735994518), X Imobras 100501924 (preço proxy registrado nas mensagens, anúncio exato não preservado), [Z alternativa](https://www.vinitronica.com.br/motor-para-bike-scooters-mini-carros). O subtotal de estrutura/reservatórios/HMI/reserva de R$2.906,94 emprega monitor alternativo R$202,10 e deixa R$593,06 antes do restante; não misturar com BOM J monitor R$241,89. A15 usou BOM anterior menor; sua soma histórica não é orçamento atualizado.

## 5. Fechamento de bloqueios e próxima rodada (exclusivamente Onda 2)
| Gate / IDs | Resultado | Evidência obrigatória de resolução |
|---|---|---|
| Q | bloqueado | completar por papel módulos/estudo/exercícios, prova com tolerância e revisor distinto; revisar A15 e coordenação |
| MEC-03/11/12/14/37, EST-02/07/11 | implementação estudada reprovada no teto | A14+A05+A06: BOM completa ≤R$3500 com reserva e frete, ofertas novas comparáveis, sem recurso IFPA presumido; refazer orçamento de XZ e caminhos de carga compartilhados antes de detalhar |
| MEC-05/06/07/08/09/36 | não comprovado | A02/A04/A10: envelope de amostras seguras, 0/12,5/25kg, centro e cantos, erro proposto a aprovar; dados de atrito/aderência e curva de motor, limite de força fundamentado, massa residual quantificada, detecção de falha sem declarar sucesso |
| MEC-10/17/18/34/35/38, EST-03/09/10 | XZ reprovado na meta nominal; geometria parcial | A01/A03/A06: cronograma com todas fases ≤20s como meta, envelopes diafragma/porta/ponte/guias/manutenção em ambas alturas, fachada fixa, cálculo de reação e comparação de tempo sem comprometer proteção |
| MEC-23/24/25/26, EST-05/06 | bloqueado | A13/A16: riscos, falha única/comum, retenção independente, parada e acesso sem energia perigosa, clima, controle e custo; revisão competente sem corte de proteções |
| MEC-27–31, EST-01 | pendente | A11/A12: dados de laser, materiais/uniões, acesso, plano inicial de limpeza, lubrificação só onde necessária, revisão e reposição |
| MEC-13/15/16/19–22/32, EST-08 | fases futuras | preservar protocolos; nada foi validado digital ou fisicamente, não iniciar CAD |

Onda 1 não está integralmente aprovada. Não liberar Onda 3; caso Q, custo ou segurança persistam, o gate deve continuar bloqueado. Revisão independente das evidências de concepção após completar Q; nenhum aceite de fabricação implícito.
