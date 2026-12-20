# CIRVALT ONE · P01 — requisitos do protótipo

O P01 é uma estação acadêmica de descarte e triagem assistida. A proposta é reconhecer o tipo de resíduo, medir sua massa, encaminhá-lo ao compartimento correto e creditar a participação. Este documento descreve **como deveria funcionar**, não certifica que o protótipo realizou o fluxo completo.

> **Atualização de escopo físico (20/12/2026):** o reprojeto segue [requisitos mecânicos](mecanica/reprojeto/REQUISITOS-MECANICOS.md) e [estruturais](mecanica/reprojeto/REQUISITOS-ESTRUTURAIS.md), com meta de 25 kg e arquitetura ainda em estudo. As posições de servo e o fluxo de classificação por câmera abaixo pertencem ao registro histórico do protótipo anterior; não definem automaticamente o novo projeto. O [workflow](mecanica/reprojeto/WORKFLOW.md) especifica a qualificação e as etapas de validação. Sem liberação para fabricação ou uso.

## Fluxo de uso previsto

1. A pessoa entra em sua conta no portal e vincula sua participação a um código curto exibido no telão. O código é temporário e de uso único. A estação aceita uma sessão por vez e mostra quando está pronta.
2. Com a bandeja livre e imóvel, o sistema confirma o zero da balança previamente calibrada. A porta libera o acesso somente se a estação estiver pronta para receber o item.
3. A pessoa coloca o item na bandeja. O ESP32 espera uma leitura estável e envia a massa ao CORE. A câmera recebe um comando autenticado, liga apenas para enquadrar e capturar a bandeja, envia a imagem e volta ao modo inativo. Foto e massa devem corresponder à mesma sessão.
4. O CORE combina a massa e o resultado da classificação. Quando o material é reconhecido com confiança e a estação está apta, o mecanismo deve encaminhá-lo à saída correta. Se a imagem for inconclusiva, o objeto estiver fora do escopo ou houver falha, o ciclo não deve decidir a rota por conta própria.
5. Só depois de evidência física confiável de coleta concluída, o PASS registra os pontos pelo tipo e pela massa, uma única vez, e atualiza o ranking. Validar o código, emitir um pulso para o servo, observar a retirada ou receber uma imagem, isoladamente, não confirma o descarte.

## Regras essenciais

| Área | Requisito |
| --- | --- |
| Estação (CORE) | Controlar a porta e as posições esquerda, centro e direita da bandeja dentro de limites mecanicamente testados. Sem forçar movimento na inicialização, em falha ou fora da sessão permitida. Registrar estados com identificação da sessão. |
| Pesagem | Calibrar com referência de massa conhecida. Aceitar a tara só com a bandeja confirmadamente vazia e imóvel. Separar leitura estável, em estabilização, indisponível e não calibrada. Não exibir zero fictício nem descartar pequenas variações reais só para esconder ruído. |
| Visão | Usar câmera imóvel, enquadramento da bandeja, iluminação conhecida e modelo validado com fotos da cabine real. Amostras fora do escopo ou dúvida devem exigir revisão, sem acionar a separação automática. |
| Rede | A troca de rede não deve exigir endereço IP gravado nem USB durante a operação. Usar comunicação autenticada, tentativas limitadas, expiração de comandos e reconexão. Ao perder contato, não simular disponibilidade, pesos ou coletas. |
| Portal (PASS) | Conta, participação e ranking. Códigos expiram e não podem ser reaproveitados; repetição de um evento válido não gera crédito extra. Mostrar perfil e foto públicos apenas conforme a escolha da pessoa. |
| Telão e operação (IMPACT) | O telão só exibe código sincronizado e utilizável. O Admin mostra o estado observado, a qualidade da leitura e falhas. Controles de teste e tara exigem autorização e precondições; confirmação de software não comprova movimento. |
| Manutenção | Atualização do ESP32 por Wi-Fi é requisito de recuperação: firmware autenticado, verificado antes de instalar e reversível em caso de falha. Não confundir transporte de telemetria com atualização remota comprovada. |
| Privacidade | Separar dados de teste de dados reais; limitar foto à bandeja e não registrá-la além do que a operação exigir. Não publicar credenciais, fotos privadas, dados locais nem segredos da estação. |

## Como verificar uma futura retomada

- Testar em bancada com bandeja vazia, massa conhecida e itens leves; registrar massa, estado e repetibilidade.
- Observar fisicamente porta e bandeja em cada posição e na perda de conexão. Validar a classificação com imagens reais, incluindo bandeja vazia e classes desconhecidas.
- Rodar uma sessão completa e conferir o mesmo identificador no código, na pesagem, na captura, na coleta e no crédito. Repetir com erro de rede, imagem inconclusiva e reenvio de evento; nenhum desses casos deve criar pontos incorretos.
- Verificar teclado, foco, leitura dos estados e uso em celular e monitor. Os arquivos web versionados preservam a interface; sem serviços operacionais não há cadastro, classificação ou atuação real.

## Situação registrada em dezembro de 2026

O fluxo completo em hardware não foi validado. A transmissão de teste do ESP32 sem USB foi observada, mas os contadores do conversor da balança estavam fora da faixa esperada e nenhuma calibração válida foi salva. A câmera recuperou o pareamento após reiniciar, mas não foi verificada uma coleta física com foto, classificação e pontuação. Esses registros não demonstram atuação física, atualização remota do firmware ou ranking em produção.
