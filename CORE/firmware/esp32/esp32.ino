// CIRVALT MODULE
// ID: CV-P01-CORE-bf577a10-c794-4f46-bbc6-414fb2f4cad0
// DOMAIN: CORE
// PURPOSE: firmware/esp32/esp32.ino
/* CIRVALT ONE / P01 — conectividade, telemetria e controle de LEDs de teste.
 * Sem comandos de servo, decisões de rota ou créditos.
 * Configure firmware/secrets.h antes de compilar.
 */
// CIRVALT MODULE: CV-CORE-SECTION-94bc4c63-5677-41be-8f66-ecd3b4edf757 | Responsabilidade: firmware/esp32/esp32.ino. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
#include <WiFi.h>
#include <WiFiClient.h>
#include <WiFiClientSecure.h>
#include <PubSubClient.h>
#include <string.h>
#include <time.h>
#include "secrets.h"

#ifndef CIRVALT_ENABLE_PRESENCE
#define CIRVALT_ENABLE_PRESENCE 0
#endif
#ifndef CIRVALT_PRESENCE_PIN
#define CIRVALT_PRESENCE_PIN 27
#endif
#ifndef CIRVALT_PRESENCE_ACTIVE_LEVEL
#define CIRVALT_PRESENCE_ACTIVE_LEVEL HIGH
#endif

static const uint32_t TELEMETRY_INTERVAL_MS = 5000;
static const uint32_t PRESENCE_DEBOUNCE_MS = 80;
static const uint32_t RECONNECT_MIN_MS = 2000;
static const uint32_t RECONNECT_MAX_MS = 60000;

WiFiClient plainTransport;
WiFiClientSecure tlsTransport;
PubSubClient mqtt;

char topicAvailability[96];
char topicTelemetry[96];
char topicPresence[96];
char topicEvent[96];
char topicLedRedSet[112];
char topicLedGreenSet[112];
char topicLedState[112];
char clientId[80];
char bootId[9];

uint32_t lastTelemetryMs = 0;
uint32_t nextMqttAttemptMs = 0;
uint32_t mqttBackoffMs = RECONNECT_MIN_MS;
uint32_t eventSequence = 0;
bool lastPresence = false;
bool presenceInitialized = false;
bool candidatePresence = false;
uint32_t candidateSinceMs = 0;
bool redLedOn = false;
bool greenLedOn = false;

static const uint8_t CIRVALT_RED_LED_PIN = 5;
static const uint8_t CIRVALT_GREEN_LED_PIN = 4;
static const char CIRVALT_FIRMWARE_VERSION[] = "p01-telemetry-1";

bool readPresence() {
#if CIRVALT_ENABLE_PRESENCE
  return digitalRead(CIRVALT_PRESENCE_PIN) == CIRVALT_PRESENCE_ACTIVE_LEVEL;
#else
  return false;
#endif
}

bool stationIdIsSafe() {
  const size_t length = strlen(CIRVALT_STATION_ID);
  if (length == 0 || length > 32) return false;
  for (size_t i = 0; i < length; ++i) {
    const char c = CIRVALT_STATION_ID[i];
    if (!((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
          (c >= '0' && c <= '9') || c == '-' || c == '_')) return false;
  }
  return true;
}

void buildTopics() {
  snprintf(topicAvailability, sizeof(topicAvailability), "cirvalt/v1/%s/availability", CIRVALT_STATION_ID);
  snprintf(topicTelemetry, sizeof(topicTelemetry), "cirvalt/v1/%s/telemetry", CIRVALT_STATION_ID);
  snprintf(topicPresence, sizeof(topicPresence), "cirvalt/v1/%s/presence", CIRVALT_STATION_ID);
  snprintf(topicEvent, sizeof(topicEvent), "cirvalt/v1/%s/event", CIRVALT_STATION_ID);
  snprintf(topicLedRedSet, sizeof(topicLedRedSet), "cirvalt/v1/%s/led/red/set", CIRVALT_STATION_ID);
  snprintf(topicLedGreenSet, sizeof(topicLedGreenSet), "cirvalt/v1/%s/led/green/set", CIRVALT_STATION_ID);
  snprintf(topicLedState, sizeof(topicLedState), "cirvalt/v1/%s/led/state", CIRVALT_STATION_ID);
  snprintf(bootId, sizeof(bootId), "%08lx", (unsigned long)esp_random());
  snprintf(clientId, sizeof(clientId), "cirvalt-%s-%s", CIRVALT_STATION_ID, bootId);
}

void publishLedState() {
  char payload[48];
  snprintf(payload, sizeof(payload), "{\"red\":%s,\"green\":%s}",
           redLedOn ? "true" : "false", greenLedOn ? "true" : "false");
  mqtt.publish(topicLedState, payload, true);
}

void onMqttMessage(char *topic, byte *payload, unsigned int length) {
  if (length > 3) return;
  char command[4] = {0};
  memcpy(command, payload, length);
  const bool turnOn = strcmp(command, "ON") == 0;
  const bool turnOff = strcmp(command, "OFF") == 0;
  if (!turnOn && !turnOff) return;

  if (strcmp(topic, topicLedRedSet) == 0) {
    redLedOn = turnOn;
    digitalWrite(CIRVALT_RED_LED_PIN, redLedOn ? HIGH : LOW);
    Serial.printf("LED vermelho: %s\n", redLedOn ? "ligado" : "desligado");
  } else if (strcmp(topic, topicLedGreenSet) == 0) {
    greenLedOn = turnOn;
    digitalWrite(CIRVALT_GREEN_LED_PIN, greenLedOn ? HIGH : LOW);
    Serial.printf("LED verde: %s\n", greenLedOn ? "ligado" : "desligado");
  } else {
    return;
  }
  publishLedState();
}

bool publishAvailability(const char *state) {
  char payload[128];
  snprintf(payload, sizeof(payload),
           "{\"state\":\"%s\",\"uptime_s\":%lu,\"boot_id\":\"%s\"}",
           state, (unsigned long)(millis() / 1000), bootId);
  return mqtt.publish(topicAvailability, payload, true);
}

void publishPresence(bool present) {
#if CIRVALT_ENABLE_PRESENCE
  char payload[160];
  snprintf(payload, sizeof(payload),
           "{\"present\":%s,\"sensor\":\"digital\",\"boot_id\":\"%s\",\"uptime_s\":%lu}",
           present ? "true" : "false", bootId, (unsigned long)(millis() / 1000));
  // Retained state lets a late subscriber recover the last known presence.
  mqtt.publish(topicPresence, payload, true);

  char eventPayload[224];
  snprintf(eventPayload, sizeof(eventPayload),
           "{\"event_id\":\"%s-%lu\",\"type\":\"presence_change\",\"present\":%s,\"deposit_confirmed\":false}",
           bootId, (unsigned long)++eventSequence, present ? "true" : "false");
  mqtt.publish(topicEvent, eventPayload, false);
#else
  (void)present;
#endif
}

void publishTelemetry(bool present) {
  char payload[384];
  // null indica sensor não instalado, não zero físico nem medição estimada.
  const char *presenceJson = "null";
#if CIRVALT_ENABLE_PRESENCE
  presenceJson = present ? "true" : "false";
#endif
  snprintf(payload, sizeof(payload),
           "{\"schema_version\":1,\"firmware_version\":\"%s\",\"boot_id\":\"%s\",\"uptime_s\":%lu,"
           "\"wifi_rssi_dbm\":%d,\"free_heap_bytes\":%lu,\"presence\":%s,"
           "\"scale_g\":null,\"pm25_ug_m3\":null,"
           "\"capabilities\":{\"led_test\":true,\"presence\":%s,"
           "\"weight\":false,\"servo_control\":false}}",
           CIRVALT_FIRMWARE_VERSION, bootId, (unsigned long)(millis() / 1000), WiFi.RSSI(),
           (unsigned long)ESP.getFreeHeap(), presenceJson, presenceJson);
  mqtt.publish(topicTelemetry, payload, false);
}

bool connectBroker() {
  if (strlen(CIRVALT_MQTT_USERNAME) > 0) {
    return mqtt.connect(clientId, CIRVALT_MQTT_USERNAME, CIRVALT_MQTT_PASSWORD,
                        topicAvailability, 1, true, "{\"state\":\"offline\"}");
  }
  return mqtt.connect(clientId, topicAvailability, 1, true, "{\"state\":\"offline\"}");
}

void connectWifi() {
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.persistent(false);
  WiFi.begin(CIRVALT_WIFI_SSID, CIRVALT_WIFI_PASSWORD);
  Serial.printf("Wi-Fi: conectando a SSID configurado (credencial omitida)\n");
}

void connectMqttIfDue() {
  if (WiFi.status() != WL_CONNECTED || mqtt.connected()) return;
  const uint32_t now = millis();
#if CIRVALT_MQTT_TLS
  // TLS cert validation requires a plausible clock. Use a local NTP server if available.
  if (time(nullptr) < 1700000000) return;
#endif
  if ((int32_t)(now - nextMqttAttemptMs) < 0) return;

  const bool connected = connectBroker();

  if (connected) {
    mqttBackoffMs = RECONNECT_MIN_MS;
    publishAvailability("online");
    mqtt.subscribe(topicLedRedSet, 0);
    mqtt.subscribe(topicLedGreenSet, 0);
    publishLedState();
    Serial.println("MQTT: conectado; LEDs de teste recebem comandos red/green.");
    const bool currentPresence = readPresence();
    publishPresence(currentPresence);
    publishTelemetry(currentPresence);
    lastTelemetryMs = now;
  } else {
    Serial.printf("MQTT indisponível (state=%d); nova tentativa com backoff.\n", mqtt.state());
    nextMqttAttemptMs = now + mqttBackoffMs;
    mqttBackoffMs = min(mqttBackoffMs * 2, RECONNECT_MAX_MS);
  }
}

void setup() {
  Serial.begin(115200);
  delay(100);
  if (!stationIdIsSafe()) {
    Serial.println("ERRO: CIRVALT_STATION_ID aceita somente letras, números, hífen e sublinhado (1-32 caracteres).");
    while (true) delay(1000);
  }
  buildTopics();
  pinMode(CIRVALT_RED_LED_PIN, OUTPUT);
  pinMode(CIRVALT_GREEN_LED_PIN, OUTPUT);
  digitalWrite(CIRVALT_RED_LED_PIN, LOW);
  digitalWrite(CIRVALT_GREEN_LED_PIN, LOW);
#if CIRVALT_ENABLE_PRESENCE
  pinMode(CIRVALT_PRESENCE_PIN, INPUT);
#endif
  lastPresence = readPresence();
  candidatePresence = lastPresence;
  presenceInitialized = true;

  if (CIRVALT_MQTT_TLS) {
    tlsTransport.setCACert(CIRVALT_MQTT_ROOT_CA);
    mqtt.setClient(tlsTransport);
  } else {
    mqtt.setClient(plainTransport);
  }
  mqtt.setServer(CIRVALT_MQTT_HOST, CIRVALT_MQTT_PORT);
  mqtt.setKeepAlive(25);
  mqtt.setSocketTimeout(5);
  mqtt.setBufferSize(768);
  mqtt.setCallback(onMqttMessage);
  connectWifi();
  configTime(0, 0, CIRVALT_NTP_SERVER);
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    connectMqttIfDue();
    if (mqtt.connected()) mqtt.loop();
  }

  const bool rawPresence = readPresence();
  const uint32_t now = millis();
  if (rawPresence != candidatePresence) {
    candidatePresence = rawPresence;
    candidateSinceMs = now;
  }
  if (!presenceInitialized ||
      (candidatePresence != lastPresence && (uint32_t)(now - candidateSinceMs) >= PRESENCE_DEBOUNCE_MS)) {
    lastPresence = candidatePresence;
    presenceInitialized = true;
    if (mqtt.connected()) publishPresence(lastPresence);
  }

  if (mqtt.connected() && (uint32_t)(now - lastTelemetryMs) >= TELEMETRY_INTERVAL_MS) {
    lastTelemetryMs = now;
    publishTelemetry(lastPresence);
  }
  delay(5);
}
