# CIRVALT CORE local

Servidor leve para o notebook Linux: recebe frames do app Android, oferece estado autenticado ao Admin e pode assinar telemetria MQTT. Implementado com biblioteca padrão do Python e SQLite; sem Docker, banco remoto, runtime de IA ou dependências obrigatórias. Não é inferência de material: até um modelo real ser integrado, toda saída do servidor é `unknown` e `REVIEW_ONLY`.

## Preparar no notebook

Mantenha o repositório e `CORE/runtime-data/` no pendrive. Instale apenas Python 3 e o suporte a `venv` pelos meios normais da distribuição Linux. No diretório do repositório:

```sh
cd CORE
python3 -m venv .venv
```

Crie um token local forte e configure-o sem publicá-lo:

```sh
python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
cp .env.example .env
chmod 600 .env
```

Edite `PASS/legacy/.env`, substitua `COLE_AQUI_...` e mantenha o arquivo no notebook. O token deve ter pelo menos 24 caracteres e precisa ser o mesmo informado no app/Admin. Inicie com:

```sh
./run.sh
```

O servidor atende a rede local na porta 8765. O notebook e o celular precisam estar na mesma LAN; descubra o IP local do notebook (`ip -br addr`) e use `http://IP_DO_NOTEBOOK:8765` no app. `/healthz` não exige token; `/api/state` e `/ws/frame` exigem `Authorization: Bearer <token>`. Não exponha essa porta diretamente à internet nem use Wi-Fi público; HTTP na LAN não cifra token nem vídeo.

## Contratos

- `GET /healthz`: disponibilidade básica sem dados operacionais.
- `GET /api/state`: estado autenticado consumido pelo app Admin.
- `GET /ws/frame`: WebSocket autenticado. Pacote binário do app: 2 bytes big-endian com tamanho do JSON UTF-8, objeto JSON (máx. 16 KiB) e JPEG (máx. 2 MiB). Resposta textual inclui `{"ack": seq}` para o RTT do app. Pacotes inválidos/fragmentados são encerrados.
- MQTT opcional: assinatura QoS 1 de `cirvalt/v1/+/availability`, `telemetry`, `presence`, `event` e `ack`; payload até 4 KiB. O servidor não publica nada. Depósitos só são contabilizados por `ack` com `deposit_confirmed=true` e `event_id` preenchido, deduplicado por estação.

## MQTT opcional

Configure host, porta, credencial individual e TLS em `.env`. TLS fica habilitado por padrão. Para ativar o cliente, instale somente no ambiente virtual:

```sh
.venv/bin/pip install 'paho-mqtt>=2,<3'
```

Sem broker configurado ou sem esse pacote, a API e o WebSocket continuam disponíveis e o estado informa MQTT como não configurado/dependência ausente. Nunca use credenciais de produção em um broker público de teste.

## Privacidade e limites operacionais

- Frames só viram arquivos JPEG quando `consent: true` vier no pacote **e** `CIRVALT_STORE_CONSENTED_IMAGES=1`. O padrão é armazenamento de imagens desligado. A capacidade de amostras é limitada a 512 MiB; metadados de frames ficam limitados aos 20 mil mais recentes; MQTT aos 20 mil registros mais recentes.
- Os metadados armazenam a sugestão enviada pelo app como observação, nunca como verdade do modelo. `/api/state` declara versão `not-integrated`, classe padrão `unknown` e rota `REVIEW_ONLY`.
- Sem política de créditos, pagamentos ou controle de atuadores. Não há publicação MQTT, comando de rota ou acionamento de servo. ONE/ESP32 continuam responsáveis por confirmação física no sistema futuro.
- SQLite/WAL e imagens ficam em `CORE/data` por padrão, isto é, junto ao repositório no pendrive. Faça cópias de segurança com o servidor parado. Não sincronize `.env` ou a pasta `data/` para Git/nuvem.
- O servidor é compatível com desktop Linux, mas não usa interface gráfica. Deixe o desktop aberto se precisar monitorar localmente; CORE pode executar em terminal sem motor gráfico.

## Limites de desempenho

Não há números de latência, RAM ou FPS publicados: ainda dependem de medição no notebook alvo. O serviço limita cada frame, filas de conexão e retenção em disco, mas não executa a rede neural. Ao integrar o modelo, escolher runtime CPU quantizado e medir memória/latência no hardware de 3 GB antes de ativá-lo. USB 2.0 reduz a velocidade de leitura/gravação; manter imagens desligadas é recomendado para operação contínua.
