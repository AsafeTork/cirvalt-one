# ESP32 P01 — referência isolada Wokwi

**Referência acadêmica:** [CIRVALT ONE no Wokwi](https://wokwi.com/projects/482506912506317825) · simulador, não firmware de campo.

Este circuito registra uma representação simples da atuação e da telemetria que o ESP32 poderá ter no sistema. Deve ser lido como um ensaio lógico isolado: não significa que o CORE, o app, os sensores físicos ou a máquina estejam integrados.

## Comportamento que o projeto demonstra

- Dois servos (GPIO 21 e 22) recebem juntos uma posição comandada: 0° para fechado e 90° para aberto. `O` e `C` no Serial Monitor são os comandos manuais de demonstração.
- LEDs nos GPIOs 4 (aberta) e 5 (fechada) indicam o estado **comandado** da porta.
- Dois sensores PIR (GPIO 18 e 15) publicam transições de movimento. O próprio código declara que movimento não comprova material/depósito e não aciona os servos.
- HX711 usa DOUT 19 e SCK 23. Pode publicar leitura bruta; `scale_g` permanece `null` e a calibração é `false`.
- A conectividade de simulação usa `Wokwi-GUEST` e broker HiveMQ público em MQTT sem TLS, porta 1883, prefixo `cirvalt/v1/one-p01`; publica disponibilidade, telemetria (schema_version 1), presença, eventos e estado dos LEDs, e assina comandos `led/{red,green}/set` (ON/OFF) e `servo/{door,tray}/set` ({angle_deg}) do CORE/painel. A telemetria ocorre a cada cinco segundos.
- Na inicialização, executa uma sequência visual de teste dos dois servos. Isso só é aceitável dentro da simulação isolada; não deve ser copiado para firmware ligado a uma máquina real.

## Montagem física — protoboard e fonte externa (registrado em 2026-12-10)

O circuito do Wokwi foi religado para representar a bancada física:

- ESP32 espetado em protoboard (metade): **15 pinos por lado**; o lado direito começa (topo) pelo pino **3V3**.
- **Fonte externa de 5 V (carregador de celular)** alimenta os trilhos da protoboard: `bp` = +5 V, `bn` = GND. No Wokwi, a fonte é representada por `wokwi-vcc`/`wokwi-gnd` com a nota "FONTE EXT 5V (carregador) -> trilho bp".
- Distribuição de energia **só no lado inferior** da protoboard (`bp` = 5 V externo, `bn` = GND); o lado superior (`tp`/`tn`) fica **sem nenhum fio** — nada tampando as vias dos trilhos de cima. Todas as cargas de potência usam furos da extrema direita dos trilhos inferiores (`bp`/`bn` 20–25), alimentados direto pela fonte externa (`wokwi-vcc`/`wokwi-gnd` no Wokwi, nota "FONTE EXT 5V (carregador) -> trilhos bp/bn"); sem jumpers longos de continuidade de trilho.
- No trilho `bp` (5 V): `V+` dos dois servos, `VCC` do HX711 e `VCC` dos dois PIRs (HC-SR501 aceita 4,5–12 V; a saída continua 3,3 V). GNDs de servo/HX711/PIR/LEDs e o `GND.1` do ESP no trilho `bn` (GND comum). O pino 3V3 do ESP não distribui mais energia.
- Sinais por linha da protoboard (jumper ESP → coluna `a`, componente → coluna `e`, mesma linha = mesmo nó), na ordem dos pinos do header do 3V3: PIR2 OUT linha 3, LED aberta linha 5, LED fechada linha 8, PIR1 OUT linha 10, HX711 DOUT linha 12, servo PWM linhas 14/16, HX711 SCK linha 18 (GND dos LEDs pelo trilho `bn`, via resistores).
- Verificado rodando a simulação após a religação: servos moveram, HX711 respondeu (leitura bruta, sem calibração) e o LED verde acendeu; sequências `[02/06]`–`[05/06]` do Serial Monitor sem erro.
- Atualização (uma protoboard half/média, só um lado do ESP32, distribuição só no lado inferior): uma única `wokwi-breadboard-half`; lado do 3V3 da placa física de 30 pinos (15/lado) — que no modelo DevKitC V4 do Wokwi é o header J3 (visual direito): LEDs 4/5, PIRs 15/18, HX711 DOUT=19/SCK=23, servos PWM 21/22; sinais nas linhas 3/5/8/10/12/14/16/18. 16/17 removidos na revisão: não existem na placa física dele (par TX2/RX2 só em módulos WROOM; reservados em WROVER) — GPIO5 (LED fechada) tem pull-up no reset e GPIO15 (PIR2) só silencia o log de boot se baixo. Revisão de pinos (2026-12-10): a distribuição anterior (32/33/25/26/27/34/14/13) usava o header J2 do V4, que na placa de 30 pinos é o header **oposto** ao do 3V3 — por isso o GPIO14 foi apontado como lado errado; todos remapeados. Nenhum pino novo é strapping (2/5/12/15 evitados) nem input-only. Fios roteados manualmente no diagrama (canais escalonados, sem jumpers sobre os trilhos superiores). Código do Wokwi reescrito como firmware oficial (`p01-station-1`, espelhando `CORE/firmware/esp32/esp32.ino`; espelho em `CORE/firmware/esp32/wokwi.ino`): campos `MQTT_USERNAME`/`MQTT_PASSWORD` no código (no Wokwi preenchidos com `P01`/`P01G10` e aceitos pelo broker; vazios = anônimo — no painel do admin os campos de usuário/senha MQTT já existem na estação para gravar no banco), availability com LWT, telemetria com servos/limites/capabilities e `servo_limits_verified=false` até verificar o curso real. Broker atual `broker.hivemq.com:1883` (`mqtt_config` com tls=0; o egress do Wokwi não alcança test.mosquitto.org). Testado ao vivo via MQTT (LED verde ON, porta 45°, bandeja 30°) e sensores aprovados (PIR1 exigiu correção de linha na protoboard). Console serial em painel com clear (ANSI) redesenhado a cada evento/telemetria; boot linear sem testes bloqueantes isolados (HX711 sem loop de espera; PIRs/HX711/servos integrados ao estado/telemetria).

## Limites para interpretar a demonstração

O Wokwi não confirma curso mecânico, posição física, força, intertravamento, precisão da balança, entrega MQTT, segurança elétrica, nem comportamento sob falha. Os ângulos e pinos são didáticos. Não reutilizar o broker público ou credenciais de teste com dados reais. O estado publicado explicitamente usa `position_confirmed:false`; portanto LED/servo comandado não deve ser apresentado como confirmação da porta.

## Relação com o firmware do repositório

O firmware versionado em `CORE/firmware/esp32/esp32.ino` é outra etapa: conectividade/telemetria e LEDs; ainda não implementa os dois servos, o HX711 nem a lógica mecânica do Wokwi. A simulação será a referência conceitual para a próxima revisão isolada do firmware. Antes de ligar servos reais, remover movimento automático de boot, adicionar limites/intertravamentos e confirmação física de posição, definir alimentação e calibração e ensaiar com responsável de laboratório. O CORE só poderá solicitar uma intenção permitida; os intertravamentos locais do ESP32 continuam soberanos.
