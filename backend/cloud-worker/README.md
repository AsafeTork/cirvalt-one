# CIRVALT ONE P01 — API hospedada

API pública e painel administrativo hospedados no Sites Worker, com banco D1 persistente. O endereço de serviço é `https://cirvalt-one-p01.goodlychord5.chatgpt.site`; a interface oficial continua em GitHub Pages.

## Estado publicado

- `/healthz`: confirma API e banco.
- Login administrativo com credencial inicial guardada em variáveis secretas e sessões Bearer de 12 horas.
- D1 guarda a impressão HMAC do e-mail administrativo, hash PBKDF2 da senha, sessões, configuração MQTT cifrada, fila de comandos e auditoria.
- Configuração MQTT pode ser salva sem estação online; a senha é cifrada com `P01_CONFIG_ENCRYPTION_KEY`.
- Comandos de LED, servo e teste exigem CORE online, ciclo em repouso, MQTT conectado e limites de servo confirmados pelo firmware.
- O cadastro de participantes permanece fechado. Ranking sem adesões e pontos fabricados.

## Integração CORE pendente

O Worker expõe `POST /v1/station/heartbeat`, `GET /v1/station/config`, `GET /v1/station/commands` e `POST /v1/station/commands/ack`, autenticados por `x-core-token`. O notebook ainda precisa de um cliente de saída que use esses endpoints, receba MQTT e publique telemetria. Sem esse cliente conectado, o estado permanece **desconectado** e os controles ficam bloqueados. Não enviar comandos físicos nem declarar o ciclo da estação operacional antes do teste com notebook, ESP32 e sensores reais.

Também faltam a abertura legal do cadastro, ferramentas de gestão de participantes e ingestão dos eventos físicos validados que alimentam o ranking. Esses dados não são aceitos por esta API.

## Configuração

As variáveis são configuradas no ambiente do Site e não devem entrar no Git:

- `P01_ADMIN_EMAIL`, `P01_ADMIN_EMAIL_KEY`
- `P01_ADMIN_PASSWORD_SALT`, `P01_ADMIN_PASSWORD_HASH`
- `P01_CONFIG_ENCRYPTION_KEY`
- `P01_CORE_DEVICE_TOKEN`
- `P01_ALLOWED_ORIGINS`

O arquivo `.openai/hosting.json` declara o Site e o binding lógico `DB`. A migração imutável inicial está em `drizzle/0000_cloud_admin.sql`. Para alterar o esquema, adicionar uma nova migração e avançar `drizzle/meta/_journal.json`; não editar uma migração já aplicada.

Build e validação do artefato são feitos com o Worker ESM starter oficial de Sites. Depois, a publicação é feita pelo fluxo Sites do projeto `appgprj_6b15f78c9f0c8191a87e88cb92791375`. O código fonte não contém chaves nem credenciais.
