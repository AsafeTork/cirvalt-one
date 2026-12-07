# NETWORK · contratos e clientes

**ID do domínio:** `CV-P01-NETWORK-47ebccfe-4266-42db-86b2-643c756fb2be`

NETWORK faz CORE, PASS, firmware e clientes se encontrarem por interfaces testáveis. Ele não possui regra de aceitação, consentimento ou pontos.

## Organização

- `modules/transports/mqtt/`: conexão, tópicos e serialização do estado do hardware.
- `adapters/`: bordas de integração mantidas nas raízes compatíveis com as plataformas de deploy.
- `CORE/modules/camera/android/` e `IMPACT/modules/operations/android/` são consumidos pelo source set Android; NETWORK transporta contratos e não é dono dessas interfaces.
- `modules/transports/mqtt/`: ponte MQTT; novos protocolos devem seguir aqui com contrato explícito.

## Contratos necessários

Todo transporte define autenticação, payload tipado e limitado, timeout, erro recuperável/terminal, repetição segura, correlação e versão. MQTT público só serve para demonstração sem dados reais. Não supor acesso entre dispositivos sem uma rede local. mDNS é descoberta oportunista, não mecanismo de segurança.

## Build e adaptadores

`CORE/toolchain-android/` continua dono da configuração Gradle e do empacotamento porque Gradle/Android Studio espera uma raiz convencional. O source set aponta para os módulos Android de CORE e IMPACT; scripts e manifestos de build continuam no local oficial do toolchain.
## Regra de comentários identificados

Todo arquivo-fonte contém um cabeçalho `CIRVALT MODULE` com ID único, domínio e propósito. Cada módulo funcional dentro do arquivo recebe outro comentário identificado no formato `CIRVALT MODULE: CV-... | Responsabilidade: ...`. A explicação registra o que o módulo possui, seus limites e como conversa com outros módulos; comentário genérico ou que apenas narra a linha seguinte não cumpre a regra.

Separe módulos por responsabilidade e mantenha comentários junto do código que descrevem. Use português direto, termos do domínio, frases completas e IDs estáveis pesquisáveis com `rg`. Ao mover lógica, mova seu comentário e ID; ao criar responsabilidade nova, crie ID novo. Não reutilize IDs nem coloque credenciais ou dados pessoais em comentários. Testes de arquitetura verificam presença e unicidade dos IDs.
