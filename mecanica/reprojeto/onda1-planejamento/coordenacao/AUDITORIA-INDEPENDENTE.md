# Revisão independente do plano G0/Q — 21/12/2026

Revisor: agente de auditoria, distinto de A01, A05, A13, A14 e coordenador autor do plano. Escopo: planejamento, não engenharia executiva nem certificação.

## Documentos examinados

WORKFLOW rev.04 (blob 8e6a622a), MEC rev.07 (a514ad49), EST rev.03 (2a22886b), ESTADO anterior à atualização 21/12 (c28445e4), PLANO.md no workspace. A revisão dos três primeiros documentos reafirma o teto global de R$3.500 e o escopo G0/Q, sem impor arquitetura E.

## Achados e ações necessárias

| ID | Achado | Correção / critério de fechamento |
|---|---|---|
| R01 | ESTADO ainda inicia com E escolhida e instrui otimizar exclusivamente E. | Atualizar estado corrente; manter ADR e estimativa anterior no histórico. |
| R02 | A15 participa de G2, mas Q pode ser postergado pela sequência textual. | Antecipar qualificação do A15 antes da revisão G2; ninguém atua no próprio escopo sem Q. |
| R03 | Passagem de onda precisa rastrear todo escopo, não somente metas resumidas. | Anexar a matriz 38 MEC + 11 EST e contrato de interfaces funcional com donos, unidades, limites, evidência prevista e status; distinguir requisito e meta. |
| R04 | V05 precisa explicitar rede, acionamento travado, energia residual e ocupação humana. | Registrar cenários e introduzir verificação de retenção/segurança real nas ondas futuras. |
| R05 | MEC-26 e MEC-27–31 não aparecem claramente na lista de ensaios. | Incluir testes de controle/dados (sem fila local persistente de transações pessoais; nova sessão bloqueada sem serviço indispensável) e manutenção/inspeção/vida/limpeza/drenagem/lubrificação/monitoramento. |
| R06 | EST-06 e MEC-20 merecem ensaios expressos. | Planejar estabilidade com recipientes cheios/expansão/ancoragem, massa remanescente, vazamento, mistura, enchimento, sementes aleatórias e repetição dos casos representativos. |
| R07 | BOM pode não capturar campos já previstos em MEC-14. | Incluir massa, material, dimensões, desenho/revisão, classe de manutenção, posições, quantidade, estoque/prazo e preço/NF/frete. |
| R08 | Custo central isolado não comprova viabilidade. | Orçamento integrado com premissas, cobertura de compras/fabricação/segurança/frete, reserva e sensibilidades. Dado crítico desconhecido impede ratificação. |
| R09 | Métricas múltiplas sem desempate podem reintroduzir ranking arbitrário. | Comparar somente alternativas funcionalmente elegíveis; documentar dominância, diferenças, incertezas; conflito relevante exige dados adicionais/decisão humana e registro. |

Referências de controle: MEC-01–38, EST-01–11, WORKFLOW §§ 2, 4, 6, 9. A lista de achados é encaminhada para correção pelo coordenador, não autoaprovada.

## Reexecução independente de A05 — conferência Decimal

- B02: abertura e inserto nos extremos de tolerância, expansão térmica diferencial. Folga extrema calculada independentemente = -0,36727680 cm. O encaixe didático não passa.
- B03: I0 = 0,006666666666666666666666666667 cm⁴; I = 0,005715833333333333333333333333 cm⁴. I/I0 = 0,857375; razão de tensões = 1,108033240997229916897506925. Confirma resultado ideal de seção uniforme; não representa ataque localizado/corrosão real de uma peça.
- B04: deformação plástica residual = 0,001; tensão de descarregamento = 0 MPa na trajetória ideal. Não representa fadiga, curva real da prensa ou do resíduo.
- Nenhum desses cálculos seleciona material, folga ou componente nem prova segurança da máquina.

Para A13, a abstração booleana depende da identificação de área desocupada nas fases de movimento e de autorização efetiva de acesso/manutenção; energia residual, isolamento e retenção físicos exigem comprovação posterior, não são demonstrados por indicador digital. Alerta de ocupação já encaminhado pelo coordenador para correção do benchmark.

## Veredicto delimitado

O plano tem escopo correto G0/Q e orçamento referencial cuja soma é R$3.500. Aprovação do **plano de preparação** condicionada ao registro das correções e anexação de matriz, interfaces e dossiês/revisões. Q integral de cada papel só após cobertura relevante demonstrada; benchmark aprovado não equivale a curso completo ou habilitação profissional. Não libera G1/G2 automaticamente, não autoriza CAD, compra, fabricação ou operação.
