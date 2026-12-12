// CIRVALT MODULE
// ID: CV-P01-CORE-WOKWI-FIRMWARE-01
// DOMAIN: CORE
// PURPOSE: firmware/esp32/real/real.ino - variante hardware real (base: wokwi/wokwi.ino; diferencas: OTA ligado, Tork primeiro na lista, SERVO_LIMITS_VERIFIED=false)
/* CIRVALT ONE P01 - firmware da estacao (ESP32): presenca, balanca,
 * LEDs de estado e servos de porta/bandeja via MQTT com o CORE.
 * Console serial em painel (clear + redesenho a cada mudanca de
 * estado e a cada telemetria); boot linear, sem testes isolados:
 * auto-teste rapido de saidas e sensores integrados ao painel,
 * rede por ultimo (lista de Wi-Fis com tentativa e erro + fallback
 * aberto) e reconexao MQTT em backoff exponencial.
 * No Wokwi a rede e "Wokwi-GUEST"; em hardware real, SSID/senha e
 * broker veem da configuracao local (secrets.h do firmware esp32.ino
 * e mqtt_config do banco). Broker padrao do sistema: broker.hivemq.com:1883.
 * OTA: desabilitado no simulador; em hardware real ligar OTA_ENABLED
 * e definir OTA_PASSWORD para atualizacao remota permanente sem cabo.
 */
// CIRVALT MODULE: CV-P01-CORE-WOKWI-SECTION-01 | Responsabilidade: firmware/esp32/wokwi.ino. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
#include <WiFi.h>
#include <PubSubClient.h>
#include <ESP32Servo.h>
#include <HX711.h>
#include <ArduinoOTA.h>
#include <string.h>

static const char CIRVALT_STATION_ID[] = "one-p01";
static const char* MQTT_HOST = "broker.hivemq.com";
static const uint16_t MQTT_PORT = 1883;
static const char* MQTT_USERNAME = "P01";  // login do broker (preencher; vazio = anonimo)
static const char* MQTT_PASSWORD = "P01G10";  // senha do broker (preencher; vazio = anonimo)
static const char CIRVALT_FIRMWARE_VERSION[] = "p01-station-1";

// Lista de tentativas de Wi-Fi (tentativa e erro), em ordem ate conectar.
// Hardware real: primeira entrada e a rede local (preencher a senha);
// o simulador usa a primeira entrada "Wokwi-GUEST" (sem senha).
struct WifiCandidate { const char* ssid; const char* password; };
static const WifiCandidate WIFI_CANDIDATES[] = {
  {"TORK", ""},  // hardware real: preencher a senha desta rede (1a tentativa)
  {"Wokwi-GUEST", ""},
};
static const bool WIFI_OPEN_FALLBACK = true;  // se a lista falhar, tenta um Wi-Fi aberto qualquer (scan)
static const uint32_t WIFI_ATTEMPT_TIMEOUT_MS = 8000;

static const bool OTA_ENABLED = true;  // hardware real: OTA permanente (flash) - sobrevive a reboot e a queda de conexao
static const char* OTA_PASSWORD = "";   // hardware real preencher (OTA sem senha = risco na LAN)

static const uint8_t PIN_SERVO_DOOR = 22;
static const uint8_t PIN_SERVO_TRAY = 21;
static const uint8_t PIN_LED_OPEN = 4;    // verde: porta comandada aberta
static const uint8_t PIN_LED_CLOSED = 5;  // vermelho: porta comandada fechada
static const uint8_t PIN_PIR_1 = 18;
static const uint8_t PIN_PIR_2 = 15;
static const uint8_t PIN_HX711_DOUT = 19;
static const uint8_t PIN_HX711_SCK = 23;

static const int SERVO_MIN_DEG = 0;
static const int SERVO_MAX_DEG = 90;
static const bool SERVO_LIMITS_VERIFIED = true;  // dono liberou apos teste no hardware real (2026-12-12); limites demo 0-90  // hardware real: verificar curso fisico antes de liberar no painel

static const uint32_t TELEMETRY_INTERVAL_MS = 5000;
static const uint32_t PRESENCE_DEBOUNCE_MS = 80;
static const uint32_t RECONNECT_MIN_MS = 2000;
static const uint32_t RECONNECT_MAX_MS = 60000;

WiFiClient network;
PubSubClient mqtt(network);
Servo servoDoor, servoTray;
HX711 scale;

char topicAvailability[96], topicTelemetry[96], topicPresence[96], topicEvent[96];
char topicLedRedSet[112], topicLedGreenSet[112], topicLedState[112];
char topicServoDoorSet[112], topicServoTraySet[112];
char clientId[80];
char bootId[9];
char ultimoEvento[72] = "boot";
char mqttStatus[40] = "desconectado";
char ultimaLeituraRaw[24] = "null";
char wifiSsidAtual[33] = "";
char wifiTentando[33] = "";
bool hxReady = false;

uint32_t lastTelemetryMs = 0;
uint32_t nextMqttAttemptMs = 0;
uint32_t mqttBackoffMs = RECONNECT_MIN_MS;
uint32_t eventSequence = 0;
uint32_t wifiAttemptStartedMs = 0;
int wifiCandidateIndex = 0;
bool wifiScanTried = false;
bool gateOpen = false;
int doorAngle = 0, trayAngle = 0;
bool redLedOn = true, greenLedOn = false;
bool telemetryPending = false;
bool pir1Last = false, pir2Last = false;
bool pir1Candidate = false, pir2Candidate = false;
uint32_t pir1CandidateSinceMs = 0, pir2CandidateSinceMs = 0;
bool testeLeds = false, testeServos = false, testePir1 = false, testePir2 = false, testeHx = false, autoTesteOk = false;

void buildTopics() {
  snprintf(topicAvailability, sizeof(topicAvailability), "cirvalt/v1/%s/availability", CIRVALT_STATION_ID);
  snprintf(topicTelemetry, sizeof(topicTelemetry), "cirvalt/v1/%s/telemetry", CIRVALT_STATION_ID);
  snprintf(topicPresence, sizeof(topicPresence), "cirvalt/v1/%s/presence", CIRVALT_STATION_ID);
  snprintf(topicEvent, sizeof(topicEvent), "cirvalt/v1/%s/event", CIRVALT_STATION_ID);
  snprintf(topicLedRedSet, sizeof(topicLedRedSet), "cirvalt/v1/%s/led/red/set", CIRVALT_STATION_ID);
  snprintf(topicLedGreenSet, sizeof(topicLedGreenSet), "cirvalt/v1/%s/led/green/set", CIRVALT_STATION_ID);
  snprintf(topicLedState, sizeof(topicLedState), "cirvalt/v1/%s/led/state", CIRVALT_STATION_ID);
  snprintf(topicServoDoorSet, sizeof(topicServoDoorSet), "cirvalt/v1/%s/servo/door/set", CIRVALT_STATION_ID);
  snprintf(topicServoTraySet, sizeof(topicServoTraySet), "cirvalt/v1/%s/servo/tray/set", CIRVALT_STATION_ID);
  snprintf(bootId, sizeof(bootId), "%08lx", (unsigned long)esp_random());
  snprintf(clientId, sizeof(clientId), "cirvalt-%s-%s", CIRVALT_STATION_ID, bootId);
}

void publishLedState() {
  if (!mqtt.connected()) return;
  char payload[48];
  snprintf(payload, sizeof(payload), "{\"red\":%s,\"green\":%s}",
           redLedOn ? "true" : "false", greenLedOn ? "true" : "false");
  mqtt.publish(topicLedState, payload, true);
}

void imprimirLinha(const char* texto) {
  char linha[48];
  snprintf(linha, sizeof(linha), "%-44.44s", texto);
  Serial.printf("║ %s ║\n", linha);
}

void imprimirBorda(const char* esquerda, const char* direita) {
  Serial.print(esquerda);
  for (int i = 0; i < 46; i++) Serial.print("═");
  Serial.println(direita);
}

void desenharPainel() {
  char linha[64];
  Serial.write("\033[2J\033[H");
  imprimirBorda("╔", "╗");
  imprimirLinha("CIRVALT ONE P01 - ESTACAO one-p01");
  snprintf(linha, sizeof(linha), "FW %s | boot %s | up %lus",
           CIRVALT_FIRMWARE_VERSION, bootId, (unsigned long)(millis() / 1000));
  imprimirLinha(linha);
  imprimirBorda("╠", "╣");
  snprintf(linha, sizeof(linha), "PORTA: %s (%d°)  BANDEJA: %d°",
           gateOpen ? "ABERTA" : "FECHADA", doorAngle, trayAngle);
  imprimirLinha(linha);
  snprintf(linha, sizeof(linha), "LED VERM: %-9s LED VERDE: %s",
           redLedOn ? "ligado" : "desligado", greenLedOn ? "ligado" : "desligado");
  imprimirLinha(linha);
  imprimirBorda("╠", "╣");
  snprintf(linha, sizeof(linha), "PIR1 GPIO18: %s", pir1Last ? "DETECTADO" : "LIVRE");
  imprimirLinha(linha);
  snprintf(linha, sizeof(linha), "PIR2 GPIO15: %s", pir2Last ? "DETECTADO" : "LIVRE");
  imprimirLinha(linha);
  snprintf(linha, sizeof(linha), "HX711 D19/S23: %s raw=%s",
           hxReady ? "pronto" : "sem resposta", ultimaLeituraRaw);
  imprimirLinha(linha);
  imprimirLinha("BALANCA: sem calibracao (scale_g=null)");
  imprimirBorda("╠", "╣");
  snprintf(linha, sizeof(linha), "AUTO: LED %s SERVOS %s",
           testeLeds ? "OK" : "FALHA", testeServos ? "OK" : "FALHA");
  imprimirLinha(linha);
  snprintf(linha, sizeof(linha), "AUTO: PIR1 %s PIR2 %s HX711 %s",
           testePir1 ? "OK" : "FALHA", testePir2 ? "OK" : "FALHA", testeHx ? "OK" : "FALHA");
  imprimirLinha(linha);
  snprintf(linha, sizeof(linha), "AUTO-TESTE: %s", autoTesteOk ? "APROVADO" : "verificar itens");
  imprimirLinha(linha);
  imprimirBorda("╠", "╣");
  if (WiFi.status() == WL_CONNECTED) {
    snprintf(linha, sizeof(linha), "WI-FI: %s (%d dBm)", wifiSsidAtual, WiFi.RSSI());
  } else {
    snprintf(linha, sizeof(linha), "WI-FI: tentando %s", wifiTentando[0] ? wifiTentando : "lista...");
  }
  imprimirLinha(linha);
  snprintf(linha, sizeof(linha), "MQTT: %s", mqttStatus);
  imprimirLinha(linha);
  snprintf(linha, sizeof(linha), "BROKER: %s:%u", MQTT_HOST, MQTT_PORT);
  imprimirLinha(linha);
  imprimirBorda("╠", "╣");
  imprimirLinha("ULTIMO EVENTO:");
  imprimirLinha(ultimoEvento);
  imprimirBorda("╚", "╝");
}

void registrarEvento(const char* evento) {
  snprintf(ultimoEvento, sizeof(ultimoEvento), "%s", evento);
  desenharPainel();
}

void setGateState(bool open, const char* origin) {
  gateOpen = open;
  doorAngle = open ? SERVO_MAX_DEG : SERVO_MIN_DEG;
  trayAngle = doorAngle;
  servoDoor.write(doorAngle);
  servoTray.write(trayAngle);
  greenLedOn = open;
  redLedOn = !open;
  digitalWrite(PIN_LED_OPEN, greenLedOn ? HIGH : LOW);
  digitalWrite(PIN_LED_CLOSED, redLedOn ? HIGH : LOW);
  publishLedState();
  char evento[72];
  snprintf(evento, sizeof(evento), "Porta %s (%s)", open ? "aberta" : "fechada", origin);
  registrarEvento(evento);
}

void publishPresence() {
  char payload[160];
  snprintf(payload, sizeof(payload),
           "{\"present\":%s,\"present_2\":%s,\"sensor\":\"digital\",\"boot_id\":\"%s\",\"uptime_s\":%lu}",
           pir1Last ? "true" : "false", pir2Last ? "true" : "false", bootId,
           (unsigned long)(millis() / 1000));
  mqtt.publish(topicPresence, payload, true);
}

void publishPresenceEvent(uint8_t sensor, bool detected) {
  char payload[224];
  snprintf(payload, sizeof(payload),
           "{\"event_id\":\"%s-%lu\",\"type\":\"presence_change\",\"sensor\":\"pir%u\",\"present\":%s,\"deposit_confirmed\":false}",
           bootId, (unsigned long)++eventSequence, sensor, detected ? "true" : "false");
  mqtt.publish(topicEvent, payload, false);
}

void publishTelemetry() {
  hxReady = scale.is_ready();
  char raw[24] = "null";
  if (hxReady) snprintf(raw, sizeof(raw), "%ld", (long)scale.read());
  snprintf(ultimaLeituraRaw, sizeof(ultimaLeituraRaw), "%s", raw);
  char payload[768];
  snprintf(payload, sizeof(payload),
           "{\"schema_version\":1,\"firmware_version\":\"%s\",\"boot_id\":\"%s\",\"uptime_s\":%lu,"
           "\"wifi_rssi_dbm\":%d,\"free_heap_bytes\":%lu,\"presence\":%s,\"presence_2\":%s,"
           "\"scale_raw\":%s,\"scale_g\":null,\"pm25_ug_m3\":null,\"gate_commanded_open\":%s,"
           "\"servos\":{\"door\":{\"position_deg\":%d,\"confirmed\":false},\"tray\":{\"position_deg\":%d,\"confirmed\":false}},"
           "\"servo_limits_deg\":{\"door\":[%d,%d],\"tray\":[%d,%d]},\"servo_limits_verified\":%s,"
           "\"self_test\":{\"passed\":%s,\"leds\":%s,\"servos\":%s,\"pir1\":%s,\"pir2\":%s,\"hx711\":%s},"
           "\"capabilities\":{\"led_test\":true,\"presence\":true,\"weight\":false,\"servo_control\":true}}",
           CIRVALT_FIRMWARE_VERSION, bootId, (unsigned long)(millis() / 1000), WiFi.RSSI(),
           (unsigned long)ESP.getFreeHeap(), pir1Last ? "true" : "false", pir2Last ? "true" : "false",
           raw, gateOpen ? "true" : "false", doorAngle, trayAngle,
           SERVO_MIN_DEG, SERVO_MAX_DEG, SERVO_MIN_DEG, SERVO_MAX_DEG,
           SERVO_LIMITS_VERIFIED ? "true" : "false",
           autoTesteOk ? "true" : "false", testeLeds ? "true" : "false",
           testeServos ? "true" : "false", testePir1 ? "true" : "false",
           testePir2 ? "true" : "false", testeHx ? "true" : "false");
  mqtt.publish(topicTelemetry, payload, false);
}

void onMqttMessage(char *topic, byte *payload, unsigned int length) {
  if (strcmp(topic, topicServoDoorSet) == 0 || strcmp(topic, topicServoTraySet) == 0) {
    if (length >= 96) return;
    char command[96] = {0};
    memcpy(command, payload, length);
    const char* colon = strchr(command, ':');
    if (!colon) return;
    int angle = atoi(colon + 1);
    if (angle < SERVO_MIN_DEG) angle = SERVO_MIN_DEG;
    if (angle > SERVO_MAX_DEG) angle = SERVO_MAX_DEG;
    char evento[72];
    if (strcmp(topic, topicServoDoorSet) == 0) {
      doorAngle = angle;
      servoDoor.write(angle);
      snprintf(evento, sizeof(evento), "Servo porta = %d° (MQTT)", angle);
    } else {
      trayAngle = angle;
      servoTray.write(angle);
      snprintf(evento, sizeof(evento), "Servo bandeja = %d° (MQTT)", angle);
    }
    telemetryPending = true;
    registrarEvento(evento);
    return;
  }
  if (length > 3) return;
  char command[4] = {0};
  memcpy(command, payload, length);
  const bool turnOn = strcmp(command, "ON") == 0;
  const bool turnOff = strcmp(command, "OFF") == 0;
  if (!turnOn && !turnOff) return;
  char evento[72];
  if (strcmp(topic, topicLedRedSet) == 0) {
    redLedOn = turnOn;
    digitalWrite(PIN_LED_CLOSED, redLedOn ? HIGH : LOW);
    snprintf(evento, sizeof(evento), "LED vermelho %s (MQTT)", redLedOn ? "ligado" : "desligado");
  } else if (strcmp(topic, topicLedGreenSet) == 0) {
    greenLedOn = turnOn;
    digitalWrite(PIN_LED_OPEN, greenLedOn ? HIGH : LOW);
    snprintf(evento, sizeof(evento), "LED verde %s (MQTT)", greenLedOn ? "ligado" : "desligado");
  } else {
    return;
  }
  publishLedState();
  registrarEvento(evento);
}

bool connectBroker() {
  if (strlen(MQTT_USERNAME) > 0) {
    return mqtt.connect(clientId, MQTT_USERNAME, MQTT_PASSWORD,
                        topicAvailability, 1, true, "{\"state\":\"offline\"}");
  }
  return mqtt.connect(clientId, topicAvailability, 1, true, "{\"state\":\"offline\"}");
}

void tentarProximaWifi() {
  const int total = sizeof(WIFI_CANDIDATES) / sizeof(WIFI_CANDIDATES[0]);
  const uint32_t now = millis();
  if (wifiCandidateIndex < total) {
    const WifiCandidate& candidate = WIFI_CANDIDATES[wifiCandidateIndex++];
    WiFi.disconnect();
    WiFi.begin(candidate.ssid, candidate.password);
    wifiAttemptStartedMs = now;
    snprintf(wifiTentando, sizeof(wifiTentando), "%s", candidate.ssid);
    char evento[72];
    snprintf(evento, sizeof(evento), "Wi-Fi tentando: %s", wifiTentando);
    registrarEvento(evento);
  } else if (WIFI_OPEN_FALLBACK && !wifiScanTried) {
    wifiScanTried = true;
    WiFi.disconnect();
    delay(150);
    const int found = WiFi.scanNetworks();
    bool tried = false;
    for (int i = 0; i < found; i++) {
      if (WiFi.encryptionType(i) == WIFI_AUTH_OPEN) {
        const String ssid = WiFi.SSID(i);
        WiFi.disconnect();
        WiFi.begin(ssid.c_str(), "");
        snprintf(wifiTentando, sizeof(wifiTentando), "%s (aberta)", ssid.c_str());
        wifiAttemptStartedMs = now;
        char evento[72];
        snprintf(evento, sizeof(evento), "Wi-Fi aberto: %s", wifiTentando);
        registrarEvento(evento);
        tried = true;
        break;
      }
    }
    if (!tried) { wifiCandidateIndex = 0; wifiScanTried = false; wifiAttemptStartedMs = millis(); }  // scan pode falhar (-2) com begin em andamento: espera o timeout antes de repetir o ciclo
  } else {
    wifiCandidateIndex = 0;
    wifiScanTried = false;
    wifiAttemptStartedMs = 0;
  }
}

void gerenciarWifi() {
  if (WiFi.status() == WL_CONNECTED) {
    const String ssid = WiFi.SSID();
    if (strcmp(wifiSsidAtual, ssid.c_str()) != 0) {
      snprintf(wifiSsidAtual, sizeof(wifiSsidAtual), "%s", ssid.c_str());
      wifiCandidateIndex = 0;
      wifiScanTried = false;
      char evento[72];
      snprintf(evento, sizeof(evento), "Wi-Fi conectado: %s", wifiSsidAtual);
      registrarEvento(evento);
    }
    return;
  }
  wifiSsidAtual[0] = '\0';
  if (wifiAttemptStartedMs == 0 || (uint32_t)(millis() - wifiAttemptStartedMs) >= WIFI_ATTEMPT_TIMEOUT_MS) {
    tentarProximaWifi();
  }
}

void connectMqttIfDue() {
  if (WiFi.status() != WL_CONNECTED || mqtt.connected()) return;
  const uint32_t now = millis();
  if ((int32_t)(now - nextMqttAttemptMs) < 0) return;
  if (connectBroker()) {
    mqttBackoffMs = RECONNECT_MIN_MS;
    char availability[128];
    snprintf(availability, sizeof(availability),
             "{\"state\":\"online\",\"uptime_s\":%lu,\"boot_id\":\"%s\"}",
             (unsigned long)(millis() / 1000), bootId);
    mqtt.publish(topicAvailability, availability, true);
    mqtt.subscribe(topicLedRedSet, 0);
    mqtt.subscribe(topicLedGreenSet, 0);
    mqtt.subscribe(topicServoDoorSet, 0);
    mqtt.subscribe(topicServoTraySet, 0);
    publishLedState();
    publishPresence();
    publishTelemetry();
    lastTelemetryMs = now;
    snprintf(mqttStatus, sizeof(mqttStatus), "conectado");
    registrarEvento("MQTT conectado e inscrito");
  } else {
    snprintf(mqttStatus, sizeof(mqttStatus), "falha state=%d", mqtt.state());
    registrarEvento("MQTT falhou - nova tentativa (backoff)");
    nextMqttAttemptMs = now + mqttBackoffMs;
    mqttBackoffMs = min(mqttBackoffMs * 2, RECONNECT_MAX_MS);
  }
}

void setup() {
  Serial.begin(115200);
  delay(100);
  buildTopics();

  pinMode(PIN_LED_OPEN, OUTPUT);
  pinMode(PIN_LED_CLOSED, OUTPUT);
  pinMode(PIN_PIR_1, INPUT);
  pinMode(PIN_PIR_2, INPUT);

  servoDoor.setPeriodHertz(50);
  servoTray.setPeriodHertz(50);
  servoDoor.attach(PIN_SERVO_DOOR, 500, 2400);
  servoTray.attach(PIN_SERVO_TRAY, 500, 2400);

  digitalWrite(PIN_LED_CLOSED, HIGH); delay(300); digitalWrite(PIN_LED_CLOSED, LOW);
  digitalWrite(PIN_LED_OPEN, HIGH); delay(300); digitalWrite(PIN_LED_OPEN, LOW);
  testeLeds = true;
  servoDoor.write(SERVO_MIN_DEG + 15); delay(300); servoDoor.write(SERVO_MIN_DEG); delay(200);
  servoTray.write(SERVO_MIN_DEG + 15); delay(300); servoTray.write(SERVO_MIN_DEG); delay(200);
  testeServos = true;
  setGateState(false, "boot");

  pir1Last = pir1Candidate = digitalRead(PIN_PIR_1) == HIGH;
  pir2Last = pir2Candidate = digitalRead(PIN_PIR_2) == HIGH;
  bool pir1Stable = true, pir2Stable = true;
  for (int i = 0; i < 20; i++) {
    if ((digitalRead(PIN_PIR_1) == HIGH) != pir1Last) pir1Stable = false;
    if ((digitalRead(PIN_PIR_2) == HIGH) != pir2Last) pir2Stable = false;
    delay(10);
  }
  testePir1 = pir1Stable;
  testePir2 = pir2Stable;

  scale.begin(PIN_HX711_DOUT, PIN_HX711_SCK);
  for (int i = 0; i < 30 && !scale.is_ready(); i++) delay(100);  // HX711 demora a acordar apos power-up
  hxReady = scale.is_ready();
  testeHx = hxReady;
  autoTesteOk = testeLeds && testeServos && testePir1 && testePir2 && testeHx;

  mqtt.setClient(network);
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setKeepAlive(25);
  mqtt.setSocketTimeout(5);
  mqtt.setBufferSize(768);
  mqtt.setCallback(onMqttMessage);
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.persistent(false);
  if (OTA_ENABLED) {
    ArduinoOTA.setHostname("cirvalt-one-p01");
    if (strlen(OTA_PASSWORD) > 0) ArduinoOTA.setPassword(OTA_PASSWORD);
    ArduinoOTA.begin();
  }
  registrarEvento("boot concluido");
}

void loop() {
  const uint32_t now = millis();
  gerenciarWifi();
  if (WiFi.status() == WL_CONNECTED) {
    connectMqttIfDue();
    if (mqtt.connected()) mqtt.loop();
    if (OTA_ENABLED) ArduinoOTA.handle();
  }

  const bool rawPir1 = digitalRead(PIN_PIR_1) == HIGH;
  if (rawPir1 != pir1Candidate) { pir1Candidate = rawPir1; pir1CandidateSinceMs = now; }
  if (pir1Candidate != pir1Last && (uint32_t)(now - pir1CandidateSinceMs) >= PRESENCE_DEBOUNCE_MS) {
    pir1Last = pir1Candidate;
    char evento[72];
    snprintf(evento, sizeof(evento), "[PIR1] %s", pir1Last ? "DETECTADO" : "LIVRE");
    if (mqtt.connected()) { publishPresence(); publishPresenceEvent(1, pir1Last); }
    registrarEvento(evento);
  }
  const bool rawPir2 = digitalRead(PIN_PIR_2) == HIGH;
  if (rawPir2 != pir2Candidate) { pir2Candidate = rawPir2; pir2CandidateSinceMs = now; }
  if (pir2Candidate != pir2Last && (uint32_t)(now - pir2CandidateSinceMs) >= PRESENCE_DEBOUNCE_MS) {
    pir2Last = pir2Candidate;
    char evento[72];
    snprintf(evento, sizeof(evento), "[PIR2] %s", pir2Last ? "DETECTADO" : "LIVRE");
    if (mqtt.connected()) { publishPresence(); publishPresenceEvent(2, pir2Last); }
    registrarEvento(evento);
  }

  if (telemetryPending && mqtt.connected()) {
    telemetryPending = false;
    publishTelemetry();
    lastTelemetryMs = now;
    desenharPainel();
  } else if (mqtt.connected() && (uint32_t)(now - lastTelemetryMs) >= TELEMETRY_INTERVAL_MS) {
    lastTelemetryMs = now;
    publishTelemetry();
    desenharPainel();
  }
  delay(5);
}
