// CIRVALT MODULE
// ID: CV-P01-CORE-2c0bc5c0-59c7-47b2-9135-48d45e080537
// DOMAIN: CORE
// PURPOSE: firmware/esp32/secrets.example.h
#pragma once

// Copie para secrets.h e preencha localmente. secrets.h está no .gitignore.
#define CIRVALT_WIFI_SSID "NOME_DA_REDE_LOCAL"
// CIRVALT MODULE: CV-CORE-SECTION-86da379c-a3bc-49b8-8f4c-823c64e953b9 | Responsabilidade: firmware/esp32/secrets.example.h. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
#define CIRVALT_WIFI_PASSWORD ""

#define CIRVALT_STATION_ID "one-p01"
#define CIRVALT_MQTT_HOST "broker.local"
#define CIRVALT_MQTT_PORT 8883
#define CIRVALT_MQTT_USERNAME ""
#define CIRVALT_MQTT_PASSWORD ""

// Use 1 com MQTTS e CA correta; TLS sem CA válida não conecta.
// Use 0/porta 1883 somente em uma LAN isolada e controlada.
#define CIRVALT_MQTT_TLS 1
#define CIRVALT_NTP_SERVER "pool.ntp.org"
static const char CIRVALT_MQTT_ROOT_CA[] PROGMEM = R"EOF(
-----BEGIN CERTIFICATE-----
COLE_AQUI_A_CA_RAIZ_DO_BROKER
-----END CERTIFICATE-----
)EOF";

// Presença: configure 1 somente depois de escolher sensor e validar o nível lógico.
#define CIRVALT_ENABLE_PRESENCE 0
#define CIRVALT_PRESENCE_PIN 27
#define CIRVALT_PRESENCE_ACTIVE_LEVEL HIGH
