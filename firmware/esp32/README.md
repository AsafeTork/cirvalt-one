# Firmware ESP32 · CIRVALT ONE

Esqueleto de conectividade e telemetria para o ESP32: Wi-Fi da estação, MQTT com reconexão/backoff, LWT de disponibilidade, heartbeat, estado opcional de presença e controle de teste dos LEDs nos GPIOs 5 (vermelho) e 4 (verde). Ele **não** classifica resíduos, não aciona servo e não gera ACK de depósito. Sem balança/sensor ambiental definidos e calibrados, `scale_g` e `pm25_ug_m3` são `null`, nunca valores simulados.

## Preparar

1. Abra `esp32.ino` pela Arduino IDE com o core ESP32 instalado.
2. Instale/ative a biblioteca Arduino **PubSubClient 2.8** (há uma cópia local em `/home/tork/Arduino/libraries/PubSubClient`, mas ela não é adicionada ao repositório).
3. Copie `secrets.example.h` como `secrets.h` e preencha Wi-Fi, broker, credenciais por estação e CA raiz MQTTS. O arquivo real é ignorado pelo Git.
4. Configure `CIRVALT_NTP_SERVER` para um servidor de hora acessível. MQTTS não inicia enquanto o relógio não tiver sido sincronizado; isso preserva validação de validade do certificado.
5. Compile e grave na placa ESP32 correta. Não compilei aqui: faltam o modelo exato da placa, core instalado, broker e CA reais.

Configure no broker uma ACL para que a credencial desta estação publique apenas em `cirvalt/v1/one-p01/{availability,telemetry,presence,event}`. O servidor notebook assina `cirvalt/v1/+/...`. Prefira MQTTS (8883). MQTT sem TLS (1883) só numa LAN isolada; credenciais e tráfego ficam em texto claro.

## Sensores

Presença digital fica desligada por padrão. Depois de confirmar o sensor e nível lógico, configure `CIRVALT_ENABLE_PRESENCE=1`, pino e polaridade no `secrets.h`. O valor muda após debounce de 80 ms. Não use isso como confirmação de depósito: é apenas presença.

O modelo de balança (ex.: célula + HX711), unidade de massa e sensor de partículas ainda não foram definidos no projeto entregue. Por isso não há pinos, calibração ou leituras inventadas no código. Quando o hardware for escolhido, cada leitura deverá incluir estado de validade/calibração; só uma sequência física verificada pelo ONE poderá emitir `ack` com `deposit_confirmed=true`. Este firmware ainda não publica esse ACK.

## Tópicos e limites

| Tópico | Publicação | Retido |
| --- | --- | --- |
| `cirvalt/v1/{station}/availability` | `online` / LWT `offline` | sim |
| `cirvalt/v1/{station}/telemetry` | heartbeat a cada 5 s, RSSI/heap/sensores | não |
| `cirvalt/v1/{station}/presence` | estado digital atual | sim |
| `cirvalt/v1/{station}/event` | transição de presença sem confirmação de depósito | não |
| `cirvalt/v1/{station}/led/{red,green}/set` | comando de teste `ON` / `OFF` recebido | não |
| `cirvalt/v1/{station}/led/state` | estado JSON dos dois LEDs, publicado após conexão ou comando | sim |

O painel `/admin/leds.html` publica comandos QoS 0 via MQTT sobre WSS. A página não pré-preenche host, porta, caminho nem tópico; para a demonstração pública, configure o prefixo `cirvalt/v1/wokwi-led-demo`, host `test.mosquitto.org`, porta `8081` e caminho `/mqtt`. Esse prefixo separado evita interferir na estação real (`one-p01`). Use apenas dados de teste: broker público não oferece privacidade, isolamento de tópicos ou garantia de disponibilidade. O firmware real mantém LEDs desligados no boot; use a página somente com uma montagem segura e resistores adequados.

PubSubClient publica mensagens QoS 0; disponibilidade/presença retidas e heartbeat periódico permitem recuperar o estado mais recente, mas não garantem entrega de cada evento. Se eventos críticos precisarem de entrega garantida, migrar para um cliente que publique QoS 1 e implementar deduplicação/ACK antes de habilitar qualquer contabilidade. Payloads são pequenos e compatíveis com o limite de 4 KiB do backend; o buffer MQTT do ESP32 é 768 bytes.

## Segurança e operação

- Sem `setInsecure()`: o certificado do broker é validado pela CA configurada.
- Tokens e senhas ficam fora do código versionado. Não publique `secrets.h`, logs de credenciais ou dumps de configuração.
- Não são enviados frames nem dados pessoais. A câmera transmite diretamente ao notebook via WebSocket, nunca por MQTT.
- `delay(5)` e polling de MQTT mantêm o loop cooperativo; MQTT não fica bloqueado em ciclo de reconexão longo. A espera entre reconexões cresce até 60 s.
- A versão atual não foi compilada nem testada numa placa física e não reporta latência/FPS medidos.
