# ESP32 P01 — referência isolada Wokwi

**Referência acadêmica:** [CIRVALT ONE no Wokwi](https://wokwi.com/projects/482506912506317825) · simulador, não firmware de campo.

Este circuito registra uma representação simples da atuação e da telemetria que o ESP32 poderá ter no sistema. Deve ser lido como um ensaio lógico isolado: não significa que o CORE, o app, os sensores físicos ou a máquina estejam integrados.

## Comportamento que o projeto demonstra

- Dois servos (GPIO 21 e 22) recebem juntos uma posição comandada: 0° para fechado e 90° para aberto. `O` e `C` no Serial Monitor são os comandos manuais de demonstração.
- LEDs nos GPIOs 4 e 5 indicam o estado **comandado** da porta.
- Dois sensores PIR (GPIO 27 e 26) publicam transições de movimento. O próprio código declara que movimento não comprova material/depósito e não aciona os servos.
- HX711 usa DOUT 19 e SCK 23. Pode publicar leitura bruta; `scale_g` permanece `null` e a calibração é `false`.
- A conectividade de simulação usa `Wokwi-GUEST` e broker Mosquitto público em MQTT sem TLS, porta 1883, prefixo `cirvalt/v1/wokwi-demo`; publica disponibilidade, telemetria, eventos e estado comandado. A telemetria ocorre a cada cinco segundos. Não há comando MQTT para os servos.
- Na inicialização, executa uma sequência visual de teste dos dois servos. Isso só é aceitável dentro da simulação isolada; não deve ser copiado para firmware ligado a uma máquina real.

## Limites para interpretar a demonstração

O Wokwi não confirma curso mecânico, posição física, força, intertravamento, precisão da balança, entrega MQTT, segurança elétrica, nem comportamento sob falha. Os ângulos e pinos são didáticos. Não reutilizar o broker público ou credenciais de teste com dados reais. O estado publicado explicitamente usa `position_confirmed:false`; portanto LED/servo comandado não deve ser apresentado como confirmação da porta.

## Relação com o firmware do repositório

O firmware versionado em `CORE/firmware/esp32/esp32.ino` é outra etapa: conectividade/telemetria e LEDs; ainda não implementa os dois servos, o HX711 nem a lógica mecânica do Wokwi. A simulação será a referência conceitual para a próxima revisão isolada do firmware. Antes de ligar servos reais, remover movimento automático de boot, adicionar limites/intertravamentos e confirmação física de posição, definir alimentação e calibração e ensaiar com responsável de laboratório. O CORE só poderá solicitar uma intenção permitida; os intertravamentos locais do ESP32 continuam soberanos.
