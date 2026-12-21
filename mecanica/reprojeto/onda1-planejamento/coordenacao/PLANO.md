# Onda 1 — Plano integrado e critérios de passagem | 21/12/2026
**Escopo G0/Q, não G1/G2.** Objetivo único: planejar a engenharia de um protótipo inicial funcional, seguro, modular e expansível por até R$ 3.500 de desembolso global. Referência mecânica R$1.000, ambição R$500; não são tetos rígidos por categoria. D/E e todas as dimensões anteriores são precedentes, não decisões para a nova base. Nenhum componente, motor, geometria final ou fabricação é autorizado nesta fase.

## 1. Contrato econômico
| Conta | Referência R$ |
|---|---:|
| MEC | 1000 |
| EST | 800 |
| RES | 400 |
| ELE (inclui HMI, pesagem, alimentação) | 400 |
| SEG | 400 |
| FAB (inclui acabamento e serviços) | 300 |
| Reserva | 200 |
| Total | 3500 |
Cada linha de BOM tem ID único, quantidade, unidade de compra e rendimento, função primária, interfaces, massa, material, dimensão, revisão/desenho, classe de manutenção, ocorrências, preço novo, data, fonte, prazo, estoque e frete/impostos para Bragança; partes compartilhadas entram uma vez. Frete deve ser alocado às contas ou destacado retirando verba das contas, nunca omitido. Custo disponibilizado pelo IFPA só pode ser deduzido do desembolso se confirmado pelo responsável; custo econômico de recursos e horas separado. Cenário-base usa disponibilidade comercial nova, não sucata, doação ou equipamento supostamente gratuito. Reserva não é custo já incorrido. Se exceder teto, reformular conceito ou solicitar ao responsável alteração formal; jamais excluir proteção ou requisito. Fazer análise de sensibilidade de frete, quantidade de material, serviços e preço, sem fingir cotação.

## 2. Plano de execução das ondas (papéis preservados de WORKFLOW)
| Etapa | Responsável principal | Entrega que libera próxima tarefa |
|---|---|---|
| Q inicial | A01/A05/A13/A14 | Dossiês, exercícios, provas reproduzidas por revisor distinto; critérios integrados |
| Q restante, antes da função | A02/A03/A04/A06/A11/A12/A16/A15 antes de G1/G2; A07/A08/A09/A10 antes de G3/G4 | Competência específica comprovada, não transferida automaticamente |
| Onda 2 G1 | A01 coordena A02–A06/A11–A14/A16 | Conceitos comparáveis, capacidade e carga, percurso, custos, fabricação, proteção e limites quantitativos |
| Onda 2 G2 | A01/A06/A14 + A13/A15 revisão | Uma decisão justificada, orçamento integrado e interfaces, tamanho inicial/expansão; não escolher por ranking arbitrário |
| Onda 3 G3 | A02–A07/A11 | CAD paramétrico, desenhos em cm/m, IDs, propriedades, lista de peças, montagem |
| Onda 3 G4 | A08/A09/A10/A13/A15 + autores | Ensaios digitais estáticos/dinâmicos, contatos, resíduos, convergência, revisão independente |
| Onda 4 G5/G6 | A15 e A14 + equipe e responsável humano competente | Integração, custo final, inspeção, manual, risco residual e autorização explícita |
| Onda 4 G7 | Equipe IFPA supervisionada | Ensaios físicos e confronto com simulação; operação pública só após avaliação competente |

## 3. Critérios objetivos para aceitar/rejeitar um conceito em G1/G2 (planejados)
Critérios eliminatórios primeiro: cobertura de todas as funções de MEC-05–09 e MEC-33–36, sem incompatibilidade demonstrada; carga de 25 kg útil mais tara, não confundir peso com força; retenção em falha, proteção do usuário e manutenção; orçamento integrado estimado <= R$3500 sem depender de achados; geometria compatível com recepção fixa e expansão. Desconhecido não passa como verdadeiro; em G2, ausência de quantidades, frete, serviços, estoque/prazo ou preço de itens críticos bloqueia ratificação, ainda que o cenário central esteja abaixo do teto. Segurança e risco material não são compensados por custo. Dimensionamento final e evidência física pertencem a G3–G7.
Comparação só entre conceitos que atendam critérios: desembolso total, capacidade útil inicial por área ocupada (inclui manutenção), capacidade útil por real, custo marginal por litro de expansão, tempo completo (10 s ideal, 20 s referência aceitável, desvios explícitos e aprovados), massa móvel, energia por depósito, tempo de montagem e manutenção, número de peças únicas e processos especiais. Medir valores reais ou intervalos justificados em configuração funcional equivalente; se incertezas sobrepostas, não afirmar superioridade. Registrar dominância e empates; conflito sem resolução por evidência requer decisão humana formal, sem rankings arbitrários. O responsável decide alterações de requisito, não o agente.

## 4. Matriz de preparação de ensaios
| ID | Condição / variável | Evidência futura | Aceite planejado |
|---|---|---|---|
| V01 | Vazio, 12,5 e 25 kg úteis; carga excêntrica e distribuída | Equilíbrio, pesagem/calibração e estrutura | 25 kg + tara contidos; erro de pesagem limite a definir no G1 e registrar antes de testar |
| V02 | Todas as posições e retornos; alturas inicial e expansão | Envelopes varridos, contatos, deformação, cabos; convergência temporal | Zero contato não intencional/penetração além da tolerância numérica declarada; recepção permanece fixa |
| V03 | Resíduos rígidos/flexíveis/irregulares, úmidos e secos; bloqueio e aderência | MBD/contato/DEM quando aplicável; testes comparáveis físicos | Destino correto e descarga positiva confirmada; falha detectada segura, sem falso sucesso |
| V04 | Força de compactação, torque, corrente, temperatura, ciclos | Curvas de atuadores e materiais; FEA e dinâmica com validação cruzada | Limites de componentes, margens por modo de falha; nenhum limite inventado |
| V05 | Falha de energia, rede, sensor, comando, acionamento travado, ocupação humana, energia residual, acesso e manutenção | Análise de risco, máquina de estados, testes de injeção e revisão | Nenhum movimento perigoso autorizado ou reinício automático; carga retida; isolação comprovada |
| V06 | Calor, umidade, chuva, poeira, corrosão, limpeza | Fichas, exposição e ensaio controlado | Limites e métodos definidos pelos cenários de instalação, verificar proteção e drenagem |
| V07 | Tempo completo, repouso, capacidade em uso e manutenção | Cronometragem/rendimento e volume útil descontado | 10 s ideal / 20 s aceitável como meta, sem relaxar proteção; expansão comprovada |
| V08 | Montagem e acesso, material, tolerância, reposição | Plano de fabricação, inspeção, BOM, preço/frete | IDs, dimensões e ferramentas rastreáveis; integral <= 3500 |
| V09 | Falha de rede/serviço, dados de usuário | Inspeção de persistência, tráfego e transições locais | Sem fila persistente de transações, comunicação autenticada/criptografada, sem sessão nova se serviço necessário indisponível; ciclo seguro independente da rede (MEC-26) |
| V10 | Desgaste, lubrificação, limpeza e revisão | Classificação de peças, vida, inspeções, drenagem e indicadores calibrados | Intervalos e critérios de substituição definidos; automação somente com benefício comprovado (MEC-27–31) |
| V11 | Reservatório cheio, excêntrico, ambiente e expansão | Estabilidade, tombamento, juntas e ancoragem; carga instalada | Margens por modo de falha verificadas, sem instabilidade ou acesso bloqueado (EST-06/10) |
| V12 | Resíduos representativos e combinações com semente registrada | Massa remanescente, vazamento, destino e distribuição de preenchimento | Sem falso sucesso, perdas ou destinos errados no escopo testado; limites de aceitação e incertezas definidos antes (MEC-20) |
Não executar ensaio físico, CAD nem escolher mecanismos nesta onda. Limites de força, precisão, volume útil e vida não são inventados: G1 fixa dados e critérios antes de dimensionar.

## 5. Dados a obter — dono e consequência de ausência
- A02/A04/A10: amostragem segura de resíduos representativos, dimensões, massa, umidade, dureza/deformabilidade, atrito. Não compactar resíduos perigosos desconhecidos; sem dados, não autorizar solução de descarga/compactação.
- A01/A06: levantamento local, altura acessível, aproximação, área externa e corredor de serviço; dimensões e configuração inicial/expansão. Sem local, estudo condicional, não declarar layout aprovado.
- A11/A05: confirmar com oficina IFPA equipamento, potência/tipo/espessura/material, área, tolerância, operador e custos; fontes/serviços locais. Sem confirmação, orçamento deve contemplar processo comercial disponível, sem supor laser.
- A02/A16: precisão/repetibilidade e protocolo de pesagem/identificação; metas e métodos antes de escolher sensores.
- A03/A04/A06/A12: perfil de utilização, cargas reais e condições ambientais; sem isso, vida útil e manutenção não aprovadas.
- A14: cotações completas com NF, estoque, frete e prazo de toda configuração; reservar custos de proteção, fixação, acabamento, eletrônica e ferramentas/serviços.
- A13/A15 e responsável IFPA: revisão humana, critérios de risco, local de ensaios segregados e procedimentos. Nenhum uso público autorizado nesta etapa.

## 6. Registro da evidência e revisão
Guardar requisito, entrada, versão, fonte, hipótese, teste e saída, tolerância, resultado, limitações, autor, revisor e decisão. Separar hipótese e fato verificado. Benchmark é prova específica de competência, não comprova desempenho da máquina. Passagem da Onda 1 exige matriz dos 49 IDs (38 MEC e 11 EST, distinguir metas), interfaces funcionais sem congelar dimensão, orçamento-alvo integrado, pendências com responsáveis/evidências de resolução, e Q inicial comprovado por papel. Q integral exige cobertura relevante demonstrada e revisão; lacunas impedem a liberação correspondente. Q de A15/A16 não é dispensado. Sem garantia de ausência absoluta de erros.
Referência metodológica consultada pelo coordenador: [NASA SE Handbook, apêndices D/E (matrizes de verificação e validação)](https://www.nasa.gov/reference/system-engineering-handbook-appendix/); [MIT 2.008, índice e aulas 16/17 de planejamento/custo](https://ocw.mit.edu/courses/2-008-design-and-manufacturing-ii-spring-2025/lists/lecture-notes/). Não são normas de conformidade do equipamento.

