# CORE local — CIRVALT ONE P01

Serviço de borda do notebook. Ele sobe sem internet, grava em SQLite no USB e
escuta em todas as interfaces para continuar acessível quando a rede ou o IP
mudar. Não é hospedagem pública, plataforma de contas ou controlador de motor.

## Endereço e rede

- Painel da estação no notebook: http://127.0.0.1:8088/
- Entrada do participante: http://127.0.0.1:8088/participar
- Na mesma rede com mDNS: http://cirvalt-p01.local:8088/
- Verificação técnica: http://127.0.0.1:8088/healthz
- Descoberta DNS-SD: serviço _cirvalt-core._tcp, porta 8088
- Com IP atual: http://<ip-atual>:8088/healthz

O CORE não depende de internet e continua iniciado quando não há Wi-Fi. Com
Wi-Fi sem internet, os dispositivos na mesma rede continuam podendo acessá-lo.
Sem nenhum enlace de rede, somente programas executados no próprio notebook
podem falar com 127.0.0.1; câmera e ESP32 precisam de Wi-Fi local, cabo ou
outro enlace para trocar dados.

## Instalação no SliTaz

As dependências iniciais são Python 3, SQLite, D-Bus e Avahi:

    doas /usr/sbin/spk-up --list
    doas /usr/sbin/spk-add python3 sqlite avahi nss-mdns
    doas sh install-slitaz.sh

O instalador cria tokens aleatórios em /etc/cirvalt-core.conf (permissão
0640, nunca versionado), a base em /var/lib/cirvalt-core/core.sqlite3 e
inicia o serviço cirvalt-core. Também registra dbus, avahi-daemon e o
CORE para iniciarem no boot. Comandos:

    doas /etc/init.d/cirvalt-core status
    doas /etc/init.d/cirvalt-core restart
    doas tail -n 80 /var/log/cirvalt-core.log

## API local v1

- GET /healthz: estado do serviço; não revela tokens ou dados.
- GET /: painel da estação; gera e exibe um código temporário de uso único e o ranking.
- GET /participar: interface para a pessoa digitar o código; mostra o ranking ao lado.
- GET /v1/ranking: estado da fonte de pontuação; vazio até a integração oficial.
- POST /v1/station/display-code: gera um código temporário para o painel local.
- POST /v1/station/display-status: informa se o código exibido foi usado.
- GET /v1/station/status: estado mais recente reportado pelo dispositivo.
- PUT /v1/station/status: guarda estado JSON enviado pelo dispositivo.
- GET /v1/admin/status: estado do notebook, ponte MQTT, ESP32, sensores e atuadores (token admin).
- GET/PUT /v1/admin/mqtt: ler perfil sem senha / salvar perfil MQTT no SQLite local (token admin).
- POST /v1/admin/mqtt/test: valida CONNECT/CONNACK com o broker configurado (token admin).
- POST /v1/admin/components/test: diagnóstico somente leitura de sensor e teste de resposta dos LEDs (token admin).
- POST /v1/admin/servo: aceita posição apenas se firmware anunciar controle e limites físicos verificados; a posição enviada não é tratada como confirmada.
- POST /v1/admin/access-codes: cria um código offline de uso único.
- POST /v1/sessions/claim: valida código de uso único e reserva a sessão atomicamente.
- GET /v1/sessions/{session_id} e POST /v1/sessions/{session_id}/transition:
  consulta e transições autorizadas da sessão.
- POST /v1/evaluations: guarda sugestão, versão, confiança e decisão reportada.
- POST /v1/events: grava eventos com deduplicação por event_id; uma colisão
  de sequência ou conteúdo é recusada.
- GET /v1/events/pending: lista eventos ainda não sincronizados.
- POST /v1/device-messages: registra mensagens de câmera, ESP32 ou plataforma.

Chamadas protegidas usam Authorization: Bearer <token>. O token do dispositivo
e o token administrativo são separados e ficam no arquivo de configuração local.
Não copie esses valores para o Git, para mensagens ou para URLs. O endpoint HTTP
é destinado apenas à rede local protegida; não encaminhe a porta 8088 no roteador
nem envie dados de participantes por redes Wi-Fi públicas. TLS ainda não foi
configurado.

A interface do participante usa o código de uso único como credencial para
`/v1/sessions/claim`; ela não recebe tokens do dispositivo ou do administrador.
O código exibido contém seis algarismos no formato `000-000` e expira após 60
segundos enquanto a estação estiver livre. Ao ser usado, a tela indica ocupação
e gera outro código quando o ciclo é liberado. O QR físico deve abrir a página
de participação; o endereço público de produção ainda não está definido. A
plataforma de contas está implementada para desenvolvimento no repositório
CIRVALT-One, mas escuta apenas em `127.0.0.1` no computador em que é iniciada.
Por isso, esta estação não alcança essa API pela rede. O ranking permanece vazio
sem pesagem validada e ledger de pontos. A página não inventa participantes nem
pontuações.

## Sincronização da plataforma publicada

O site está em `https://cirvalt.pages.dev`. Quando os três valores abaixo estão
no arquivo `/etc/cirvalt-core.conf`, o processo de sincronização em segundo plano
envia heartbeat a cada 10 segundos, busca a configuração MQTT global, publica o
código de seis dígitos de cada ciclo e recebe reivindicações assinadas. O CORE
cria a sessão local e só então confirma a participação ao site:

- `CIRVALT_CORE_PLATFORM_URL=https://cirvalt.pages.dev`
- `CIRVALT_CORE_PLATFORM_TOKEN` (segredo Cloudflare `P01_CORE_DEVICE_TOKEN`)
- `CIRVALT_CORE_PLATFORM_CLAIM_KEY` (segredo Cloudflare `P01_CORE_PLATFORM_CLAIM_KEY`)

O arquivo de provisionamento local fica em
`/home/tork/.config/cirvalt/core-platform.conf`, com permissão `0600`. Copie os
valores para o arquivo protegido do notebook e reinicie `cirvalt-core`; nunca
coloque segredos no repositório, no site ou na URL. Sem esses valores ou sem
internet, o CORE continua local, mas o site público informa que a estação está
indisponível. O painel só marca a estação online enquanto recebe heartbeat
recente.

Na reserva, a transação `BEGIN IMMEDIATE` cria primeiro a sessão e depois associa
o código consumido, preservando a chave estrangeira e a atomicidade. A integração
de desenvolvimento entre PostgreSQL Platform e este Core pode ser verificada com
`PASS/modules/platform/k6/core_integration.py`; o script usa SQLite temporário e não
consome código no notebook P01.

DNS-SD e cirvalt-p01.local ajudam clientes na mesma rede, mas redes convidadas,
isolamento entre clientes ou roteadores que bloqueiam multicast podem impedir
essa descoberta. O app ainda precisa implementar a descoberta _cirvalt-core._tcp.

Um código de contingência pode ser provisionado no notebook sem internet:

    doas /usr/bin/python3 /opt/cirvalt-core/corectl.py issue-code \
      --user-ref <id-opaco-da-conta> --minutes 15

O valor claro é exibido uma vez; a base guarda somente seu hash. Use identificador
opaco, nunca e-mail, CPF ou outro identificador pessoal nesse fluxo local.

## Limites atuais

O notebook `Mr` ainda não foi validado conectado. A ponte MQTT, ESP32, sensores,
servos e eventos físicos precisam de ensaio no equipamento. A API de eventos
não aciona servomotores. Nenhuma avaliação de modelo concede pontos; isso exige
integração, política de pontuação aprovada, massa calibrada e evidência física
validada.
