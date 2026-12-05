# CIRVALT ONE P01 — especificação do produto

**Estado:** direção consolidada do produto; requisitos sujeitos à validação escolar, de privacidade e de engenharia antes de operação real.

## Propósito

O ONE P01 é uma estação acadêmica que reúne descarte comum e triagem assistida de materiais. A meta do sistema é classificar os itens com a maior cobertura que o modelo validado permitir. A classificação está em desenvolvimento paralelo; até que exista integração validada, resultado ausente, baixa confiança ou falha significa revisão/rejeição segura.

## Jornada da pessoa

1. A pessoa acessa a página de participação, cria uma conta e fornece um identificador único da conta. O identificador deve ser único no serviço e não pode ser um dado excessivo: a equipe deve escolher o mínimo necessário, documentar finalidade e base legal, proteger o dado e atender aos direitos previstos na LGPD. O projeto não presume CPF ou outro documento civil.
2. A foto de perfil é opcional. Entrar no ranking e tornar o perfil acessível publicamente são escolhas explícitas, separadas do cadastro e revogáveis. A pessoa pode ver seu perfil ao selecionar seu nome no ranking.
3. Na estação, a tela inicial mostra o campo do código de acesso, uma explicação curta e instruções visuais simples. As instruções distinguem a bandeja inteligente da entrada de descarte comum localizada abaixo da estação.
4. A pessoa informa o código e coloca um item na bandeja. O app de câmera conecta-se ao CORE local e envia imagens para avaliação. A pessoa aguarda a decisão.
5. Se aceito, a bandeja inclina o item para o saco de recicláveis separado. Depois da confirmação física do ciclo e da pesagem válida, o sistema registra o material e o peso e atribui pontos pela política vigente.
6. Se rejeitado, a porta abre e o app informa que o item deve ser retirado. A estação não inicia outro ciclo até o sensor confirmar a retirada. O item não é contado como depósito aceito.
7. Para descarte comum, a pessoa usa a entrada inferior conectada à lixeira. Esse fluxo não passa pela classificação nem gera pontos.

## Ranking e perfis

- Pontos dependem do material e do peso efetivamente confirmado; nunca da sugestão do modelo isolada.
- O registro de pontos é idempotente por evento físico confirmado, para que repetição de mensagens não duplique pontuação.
- A política de pontuação é versionada e auditável. Nenhuma taxa material/peso será inventada em código: valores precisam de decisão explícita da equipe e validação da pesagem.
- O ranking contém apenas pessoas que escolheram participar publicamente. Um perfil selecionado mostra somente os campos que a pessoa autorizou, como nome público/foto opcional, pontuação e contribuições agregadas. E-mail, identificador privado, código, imagens de materiais e dados de autenticação nunca são campos públicos.
- Sair do ranking oculta o perfil publicamente sem apagar automaticamente os registros operacionais cuja retenção tenha uma finalidade válida. Exclusão, retenção e anonimização precisam seguir uma política documentada.

## Decisão e ciclo físico

Estados conceituais: `AGUARDANDO_CODIGO → SESSAO_RESERVADA → ITEM_PRESENTE → AVALIANDO → ACEITO | REJEITADO → COLETA_CONFIRMADA | AGUARDANDO_RETIRADA → CONCLUIDO | FALHA`.

- O código autoriza uma sessão, não um motor. Um código é de uso único, expira e é consumido atomicamente; cada estação admite apenas uma sessão ativa.
- A inferência informa classe, confiança, versão do modelo e evidência. A política de aceitação é independente do modelo e pode rejeitar uma classe mesmo quando ela foi reconhecida.
- Aceitação exige estação pronta, porta/intertravamentos válidos e decisão de política. A bandeja inclina apenas por comando autenticado e permitido pelo controlador local.
- A coleta só é concluída após evidência física do percurso, bandeja liberada, massa válida/calibrada, posição segura e porta fechada, conforme sensores efetivamente instalados. Um evento único gera no máximo um crédito de pontos.
- Rejeição abre a porta de retirada. Sensor de presença confirma que o objeto foi removido antes de liberar nova sessão. Timeout, sensor discordante, perda de energia/rede ou reinício bloqueiam o ciclo e pedem conciliação; não convertem o item em coleta.
- Descarte comum permanece uma rota mecânica separada, abaixo do projeto, para a lixeira.

## Responsabilidades dos componentes

### App da câmera

Captura imagens e as envia ao CORE local por um canal autenticado na rede da estação. A integração do app será revista depois da definição do backend. Há um CORE/classificador experimental separado em `CIRVALT_CORE`; não se presume inferência no celular nem que o modelo já esteja validado para decidir a máquina.

### CORE local no notebook

É o coordenador de borda da estação: recebe quadros do app, conversa com o classificador experimental, reúne dados do ESP32, aplica a política, registra eventos e mantém uma fila local durável. Deve permitir que uma sessão já autorizada seja concluída com segurança sem internet. Não é hospedagem pública da página, da conta ou do ranking.

### Serviço de plataforma

Responsável por conta, autenticação, preferência de ranking, perfil público autorizado, códigos de sessão, dados sincronizados e consulta ao ranking. A implementação/deploy depende de escolher uma infraestrutura disponível. Quando a internet cair, o CORE continua a operação local permitida e sincroniza eventos idempotentes ao restabelecer conexão.

### Admin

Interface operacional para administrar usuários e seus estados, dados e solicitações de privacidade; moderar participação pública; revisar ranking e política de pontos; acompanhar estado da máquina e componentes; ver histórico de eventos, classificador e qualidade de integração; operar somente ações autorizadas e auditadas. A UI web antiga era um mockup e foi retirada. O Admin Android atual precisa ser reavaliado para esta especificação.

### ESP32 e máquina

ESP32 lê sensores, impõe intertravamentos locais e executa apenas comandos permitidos. Não classifica materiais. A máquina fornece presença, abertura/fechamento, rota, peso e confirmação física conforme o hardware instalado. O código atual ainda não implementa o ciclo completo nem ACK de coleta.

A representação acadêmica isolada do ESP32 está no [Wokwi](https://wokwi.com/projects/482506912506317825) e é descrita em [`ESP32_SIMULACAO_WOKWI.md`](ESP32_SIMULACAO_WOKWI.md). Ela demonstra comandos de servos, sensores, leitura bruta do HX711 e telemetria; não é uma integração com o CORE ou validação de hardware real.

### Modelo 3D

O modelo atual, já testado como representação de projeto, é a referência da configuração física pretendida. Ele permanece disponível como artefato local de engenharia. Ensaios reais de materiais, montagem, carga, colisão e segurança continuam sendo evidências distintas.

## Dados para análise

O sistema precisa conservar os registros necessários para analisar participação, classes sugeridas, confiança e versão do modelo, correções, decisões, estados e sensores, massa válida, confirmação física, pontuação/política e falhas. Cada campo deve ter finalidade, acesso e retenção definidos. Imagens de materiais não são automaticamente necessárias: armazenamento de imagem requer finalidade própria, acesso limitado e prazo de retenção explícito. Foto de perfil é um dado separado e nunca deve ser confundida com imagem do item.

## Privacidade e LGPD

Antes do piloto com participantes, documentar controlador/operador, finalidade e base legal de cada campo, aviso de privacidade, participação pública opt-in, consentimento específico quando aplicável, canal de acesso/correção/oposição/exclusão, retenção, segurança, resposta a incidentes e regras para menores. Minimizar dados; não exibir o identificador único de login no perfil público. Remover a conta do ranking deve ser fácil. Este requisito não constitui análise jurídica nem atesta conformidade.

## Critérios para afirmar que está funcionando

- Conta: unicidade concorrente, sessão autenticada, recuperação e limites contra abuso verificados.
- Ranking: somente opt-in, campos públicos permitidos, pontos reproduzíveis da política versionada, sem duplicação.
- CORE offline: eventos persistem a reinícios, não se perdem durante desconexão e sincronizam sem duplicação.
- Classificação: versão/métricas validadas por objeto físico independente; falha e incerteza são tratadas explicitamente.
- Máquina: sensores e atuadores reais confirmam intertravamentos, retirada, separação e coleta; nenhum teste de UI substitui ensaio físico.
- Dados e perfis: consentimentos, autorização, retenção e solicitações de privacidade exercitados antes de operação com pessoas.

## Implementação atual versus intenção

Esta especificação substitui as afirmações de fluxo em simulações e documentos de política anteriores. No código atual não há cadastro real, conta, código de estação, ranking público, pontuação, classificação integrada, notificação de retirada nem ciclo físico completo. O app de câmera, Admin Android, backend local, firmware e modelo 3D têm níveis de prontidão diferentes; o estado de cada um deve ser descrito sem transformar protótipos em funcionalidades operacionais.
