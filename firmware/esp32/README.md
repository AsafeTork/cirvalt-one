# CIRVALT ONE P01 — ESP32

O firmware que está neste diretório é a etapa de conectividade e telemetria do ESP32. Ele conecta Wi-Fi/MQTT, publica disponibilidade e telemetria, pode ler presença opcional e controla LEDs de bancada. Ainda não executa o ciclo mecânico completo da estação.

## Referência acadêmica isolada

A representação simplificada que demonstra servos, PIRs, leitura bruta HX711 e telemetria está em [CIRVALT ONE no Wokwi](https://wokwi.com/projects/482506912506317825). Consulte [`../../docs/ESP32_SIMULACAO_WOKWI.md`](../../docs/ESP32_SIMULACAO_WOKWI.md) para a interpretação correta. É uma simulação isolada, não conexão ao CORE nem validação física.

O sketch Wokwi usa comandos `O/C` no Serial Monitor, dois servos nos GPIOs 21/22, LEDs nos GPIOs 4/5, PIRs nos GPIOs 27/26 e HX711 nos GPIOs 19/23. O movimento de boot é apenas demonstração. O estado publicado distingue posição comandada de posição confirmada; os PIRs não acionam servos e movimento não comprova depósito. O HX711 não tem calibração: `scale_g` fica nulo. O broker público usado pelo simulador é inseguro para operação real.

## Estado do firmware neste repositório

- Wi-Fi/MQTT com reconexão, disponibilidade e heartbeat.
- Presença opcional desligada por padrão.
- LEDs de teste; sem comando de servos, rota ou créditos.
- Sem leitura de balança calibrada nem sensor ambiental definido.
- Nenhum ACK de depósito confirmado.
- Não compilado/validado em placa física nesta revisão.

As instruções antigas sobre o painel web público de LEDs não são vigentes: o painel foi retirado junto às páginas de demonstração. Credenciais reais nunca devem ir ao Git, broker público, logs ou simulação.

## Próxima implementação

Antes de adicionar a atuação do Wokwi ao hardware real: selecionar e ensaiar placa, pinos, driver e alimentação externa dos servos; remover o movimento automático na inicialização; validar limites/curso; adicionar intertravamento e sensor de posição; verificar porta, bandeja, retirada e falhas de rede/energia. Só uma sequência física instrumentada pode produzir confirmação de coleta. O controlador local deve manter a máquina em estado seguro mesmo sem notebook ou internet.
