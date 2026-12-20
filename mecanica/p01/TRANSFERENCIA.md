# P01 — passagem de resíduos do totem ao reservatório

**Situação em 19/12/2026:** conceito em estudo, sem decisão de construção e sem validação. Não incluir este subsistema no 3D de engenharia até a revisão de viabilidade. O módulo de pesagem e liberação existente fica preservado.

## Contexto recuperado

- Totem frontal conceitualmente de 1,86 m; revisão da interface com abertura de depósito a aproximadamente 95 cm para acessibilidade. Essas medidas não definem a posição final da saída do mecanismo.
- Caixa de armazenamento integrada atrás do totem: seis recipientes fixos de 200 L (1.200 L nominais); a forma, o arranjo, o volume útil e as posições executivas não estão confirmados.
- Conceito anterior: transferência por gravidade, funil fixo e calha rígida inclinada, girando em eixo central com acionamento lateral; a calha deve selecionar a saída sem depender de fiação rotativa.
- O 3D existente modela somente duas folhas de pesagem/liberação, acionamento, base e quadro. Nenhuma calha, funil, caixa, compartimento ou passagem de resíduos foi validado nele.

## Hipótese a verificar

A gravidade facilita a descarga, mas **não garante transporte de peças heterogêneas**. Para um corpo rígido ideal deslizando em plano uniforme, o início do deslizamento por gravidade exige aproximadamente `tan(θ) > μ_s`, com ângulo θ em relação à horizontal e coeficiente de atrito estático μ_s. A relação não prediz rolamento, tombamento, aderência, colisão, deformação, objetos encaixados em curvas ou formação de pontes. Não se deve fixar um ângulo único por intuição e afirmar que todos os objetos passam.

A inclinação disponível também depende do desnível entre a saída das folhas e a entrada dos recipientes: calhas longas demandam maior desnível para uma mesma inclinação. Considerar as seis posições do distribuidor, incluindo a mais desfavorável, e o enchimento do destino.

### Modos de falha a investigar

| Famílias de objetos (exemplos de ensaio, não lista de materiais aceitos) | Falha possível |
|---|---|
| Garrafas, latas e formas cilíndricas | Rolamento lateral, impacto e ricochete para saída errada |
| Caixas, peças irregulares, rígidas ou compridas | Travamento em garganta, mudança de seção ou curva |
| Plásticos flexíveis, papel e material amassado | Dobrar, apoiar-se nas paredes, aderir ou formar ponte |
| Resíduo úmido ou pegajoso permitido pelo futuro escopo | Aderência, sujidade e aumento da resistência ao deslocamento |
| Peças finas/pequenas | Retenção em folgas, raspadores, juntas e vedação |
| Compartimento próximo da capacidade | Retorno ou obstrução da saída; coleta não confirmada |

## Plano experimental antes de detalhar

1. Definir com a equipe classes efetivamente aceitas, massa, maior largura/comprimento/espessura, forma, variação e condição superficial; estabelecer o que é rejeitado. A abertura de 357 mm e hipótese de carga 10 kg do modelo atual não definem automaticamente o tamanho admissível de objetos.
2. Construir uma bancada simples **sem energizar mecanismos desprotegidos**, com calha de largura, inclinação e superfície ajustáveis, proteções, recipiente de contenção e inspeção visual. Comparar amostras de superfície reais, em condições secas e nas condições úmidas previstas.
3. Em ensaio inicial, medir ângulo de início de movimento, tempo de chegada, travamentos, distância, orientação e eventual resíduo retido; testar diversos formatos e orientações, não apenas objetos que deslizam bem. Gravar resultados por tipo, superfície, inclinação, condição e rota, sem dados pessoais.
4. Montar um percurso representativo da passagem completa incluindo entrada, mudanças de seção, distribuidor e saídas. Repetir as seis rotas, cargas e condições desfavoráveis, com recipientes em diferentes níveis de enchimento.
5. Registrar número de tentativas, sucessos no destino correto, paradas, tempo e intervenções. Definir tamanho de amostra e meta de sucesso com a equipe **antes** da campanha. Zero falhas na amostra não prova probabilidade zero de falha.
6. Se houver emperramento, melhorar a geometria/folgas/transições e superfície; se a força passiva continuar insuficiente, comparar auxílio mecânico (por exemplo, esteira ou empurrador protegido) quanto a confiabilidade, limpeza, consumo, manutenção, danos, espaço e isolamento da balança. Não escolher uma solução ativa sem revisão do mecanismo e novos ensaios.
7. Definir comprovação de saída correta e falha segura: alinhamento confirmado antes de liberar, supervisão da passagem e destino, parada em falha/tempo excedido, nenhuma nova entrada e nenhum crédito até comprovação física. A recuperação de emperramento deve ser feita em condição segura, sem acesso a partes móveis. O método de sensores ainda é uma escolha de projeto.

### Portão para o 3D de transferência

Somente aprovar detalhamento após: envelope dos objetos documentado; resultados de ensaios representativos; geometria e tecnologia escolhidas com critérios explícitos; confirmação de rota, detecção de falhas e estratégia de manutenção; checagem de espaço abaixo das folhas e de interferência com as células de carga/acionamento. Avaliação profissional e proteções exigidas antes de qualquer uso público.

### Registro de decisão

- **Pendente:** gravidade passiva é candidata, não solução aprovada.
- **Pendente:** arquitetura das seis rotas e dimensões do reservatório.
- **Pendente:** confirmação de descarga, resposta a falha e inspeção/limpeza.
- **Preservado:** modelo 3D digital do módulo de pesagem.

## Referências técnicas para orientar ensaios

- [Chute Design Essentials — Frittella](https://www.bulk-online.com/en/article/technical-article/chute-design-essentials-how-design-and-implement-chutes-bulk-solids?pages=8) — projeto de calha e atrito com superfície.
- [Bulk Materials Handling Introduction](https://www.complianceonline.com/images/supportpages/500634/sample_Bulk%20Materials%20Handling%20Introduction.pdf) — atrito, adesão e obstrução de calhas.

As referências tratam de materiais a granel e orientam a análise física; resíduos individuais variados exigem ensaios específicos de geometria e orientação.
