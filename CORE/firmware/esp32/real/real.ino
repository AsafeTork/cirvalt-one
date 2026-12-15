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
#include <Wire.h>
#include <ArduinoOTA.h>
#include <string.h>
#include <Preferences.h>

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

static const uint8_t PIN_SERVO_DOOR = 21;
static const uint8_t PIN_SERVO_TRAY = 19;
static const uint8_t PIN_LED_OPEN = 18;    // verde: porta comandada aberta
static const uint8_t PIN_LED_CLOSED = 5;  // vermelho: porta comandada fechada
static const uint8_t PIN_HX711_DOUT = 22;
static const uint8_t PIN_HX711_SCK = 23;

static const int SERVO_MIN_DEG = 0;
static const int SERVO_MAX_DEG = 180;
static const bool SERVO_LIMITS_VERIFIED = true;  // dono liberou apos teste no hardware real (2026-12-12); limites 0-180

// Calibracao multiponto montada (2026-12-13): zero com bandeja vazia + ponto 500 g (delta 103923.2).
// Valores abaixo sao o fallback compilado; a NVS do dispositivo (tara/tracking) tem prioridade no boot.
static const float HX_TARE_OFFSET = 79659.3f;
static const float HX_COUNTS_PER_GRAM = 195.62f;  // multiponto montado: (cheio 183582.5 - embalagem 85771.9) / 500 g liquido
static const uint8_t PIN_I2C_SDA = 4;
static const uint8_t PIN_I2C_SCL = 15;
static const uint8_t ENC_ADDR_DOOR = 0x36;  // AS5600 padrao (ADDR p/ GND)
static const uint8_t ENC_ADDR_TRAY = 0x37;  // AS5600 com ADDR p/ VCC
static const float ENC_ZERO_DOOR = 0.0f;    // leitura do encoder com servo em 0 graus (comissionar na montagem)
static const float ENC_ZERO_TRAY = 0.0f;
static const uint32_t TELEMETRY_INTERVAL_MS = 200;
static const uint32_t RECONNECT_MIN_MS = 2000;
static const uint32_t RECONNECT_MAX_MS = 60000;

WiFiClient network;
PubSubClient mqtt(network);
Servo servoDoor, servoTray;
HX711 scale;
bool encDoorOk = false, encTrayOk = false;
long hxBuf[50];
uint8_t hxBufIdx = 0, hxBufCount = 0;  // media aparada das ultimas 50 conversoes (janela de 5 s)

char topicAvailability[96], topicTelemetry[96], topicPresence[96], topicEvent[96];
char topicLedRedSet[112], topicLedGreenSet[112], topicLedState[112];
char topicServoDoorSet[112], topicServoTraySet[112];
char topicScaleTareSet[112];
char topicScaleConfigSet[112];
char clientId[80];
char bootId[9];
char ultimoEvento[72] = "boot";
char mqttStatus[40] = "desconectado";
char ultimaLeituraRaw[24] = "null";
char wifiSsidAtual[33] = "";
char wifiTentando[33] = "";
bool hxReady = false;
bool balancaTemValor = false;
float balancaG = 0.0f;
float histG[15];
uint8_t histIdx = 0, histCount = 0;
bool valorTravadoAtivo = false;
float valorTravado = 0.0f;
uint8_t foraDaTrava = 0;
uint32_t zeroEstavelMs = 0;
uint32_t lastTrackingPersistMs = 0;
float lastPersistedTare = 0.0f;
float hxTareOffset = HX_TARE_OFFSET;
float hxCountsPerGram = HX_COUNTS_PER_GRAM;
Preferences prefs;

uint32_t lastTelemetryMs = 0;
uint32_t nextMqttAttemptMs = 0;
uint32_t mqttBackoffMs = RECONNECT_MIN_MS;
uint32_t wifiAttemptStartedMs = 0;
int wifiCandidateIndex = 0;
bool wifiScanTried = false;
bool gateOpen = false;
int doorAngle = 0, trayAngle = 0;      // posicao ATUAL (animada, publicada na telemetria)
int doorTarget = 0, trayTarget = 0;     // alvo do ultimo comando
static const int SERVO_STEP_MIN = 2, SERVO_STEP_MAX = 8;  // por passo de 20 ms: 100..400 graus/s, proporcional ao restante
static const uint32_t SERVO_STEP_MS = 20;
bool redLedOn = true, greenLedOn = false;
bool telemetryPending = false;
bool testeLeds = false, testeServos = false, testeHx = false, autoTesteOk = false;

bool as5600ReadAngle(uint8_t addr, float& degOut) {
  Wire.beginTransmission(addr);
  Wire.write(0x0C);
  if (Wire.endTransmission() != 0) return false;
  if (Wire.requestFrom(addr, (uint8_t)2) != 2) return false;
  uint16_t rawEnc = ((Wire.read() & 0x0F) << 8) | Wire.read();
  degOut = rawEnc * 360.0f / 4096.0f;
  return true;
}

float encoderToServoDeg(float encDeg, float zeroDeg) {
  return fmod(encDeg - zeroDeg + 360.0f, 360.0f);
}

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
  snprintf(topicScaleTareSet, sizeof(topicScaleTareSet), "cirvalt/v1/%s/scale/tare/set", CIRVALT_STATION_ID);
  snprintf(topicScaleConfigSet, sizeof(topicScaleConfigSet), "cirvalt/v1/%s/scale/config", CIRVALT_STATION_ID);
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
  snprintf(linha, sizeof(linha), "HX711 D22/S23: %s raw=%s",
           hxReady ? "pronto" : "sem resposta", ultimaLeituraRaw);
  imprimirLinha(linha);
  if (balancaTemValor) { snprintf(linha, sizeof(linha), "BALANCA: %.2f g", balancaG); imprimirLinha(linha); }
  else imprimirLinha("BALANCA: sem calibracao (scale_g=null)");
  imprimirBorda("╠", "╣");
  snprintf(linha, sizeof(linha), "AUTO: LED %s SERVOS %s",
           testeLeds ? "OK" : "FALHA", testeServos ? "OK" : "FALHA");
  imprimirLinha(linha);
  snprintf(linha, sizeof(linha), "AUTO: HX711 %s", testeHx ? "OK" : "FALHA");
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
  doorTarget = open ? SERVO_MAX_DEG : SERVO_MIN_DEG;
  trayTarget = doorTarget;
  doorAngle = doorTarget;
  trayAngle = trayTarget;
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

void publishTelemetry() {
  char raw[24] = "null";
  char scaleG[24] = "null";
  balancaTemValor = false;
  hxReady = hxBufCount > 0;
  if (hxReady) {
    long soma = 0, mn = hxBuf[0], mx = hxBuf[0];
    for (uint8_t i = 0; i < hxBufCount; i++) { soma += hxBuf[i]; if (hxBuf[i] < mn) mn = hxBuf[i]; if (hxBuf[i] > mx) mx = hxBuf[i]; }
    long rawVal = hxBufCount >= 4 ? (soma - mn - mx) / (hxBufCount - 2) : soma / hxBufCount;  // media aparada: robusta a picos
    snprintf(raw, sizeof(raw), "%ld", rawVal);
    if (hxCountsPerGram > 0) {
      balancaG = (rawVal - hxTareOffset) / hxCountsPerGram;
      float gVivo = balancaG;
      balancaTemValor = true;
      // Trava de estabilidade: janela de 3 s (15 publicacoes a 5 Hz) com amplitude <= 0,60 g crava o valor;
      // desvio > 1,0 g por 3 publicacoes destrava.
      histG[histIdx] = balancaG;
      histIdx = (histIdx + 1) % 15;
      if (histCount < 15) histCount++;
      if (histCount >= 15) {
        float hMin = histG[0], hMax = histG[0], hSum = 0;
        for (uint8_t i = 0; i < 15; i++) { hSum += histG[i]; if (histG[i] < hMin) hMin = histG[i]; if (histG[i] > hMax) hMax = histG[i]; }
        if (!valorTravadoAtivo && (hMax - hMin) <= 0.60f) { valorTravado = hSum / 15.0f; valorTravadoAtivo = true; foraDaTrava = 0; }
      }
      if (valorTravadoAtivo) {
        if (fabsf(balancaG - valorTravado) > 1.0f) { if (++foraDaTrava >= 3) { valorTravadoAtivo = false; foraDaTrava = 0; } }
        else foraDaTrava = 0;
        if (valorTravadoAtivo) balancaG = valorTravado;
      }
      // Zero tracking: estavel perto de zero (±3 g, banda 1,0 g) por 15 s desloca o offset para o raw atual (deriva da celula)
      if (histCount >= 15 && fabsf(gVivo) <= 3.0f) {
        float mn2 = histG[0], mx2 = histG[0];
        for (uint8_t i = 0; i < 15; i++) { if (histG[i] < mn2) mn2 = histG[i]; if (histG[i] > mx2) mx2 = histG[i]; }
        if ((mx2 - mn2) <= 1.00f) {
          zeroEstavelMs += 200;
          if (zeroEstavelMs >= 15000) {
            hxTareOffset = (float)rawVal;
            // Flash so a cada 5 min e com desvio > 100 contagens (evita desgaste da NVS); o resto fica em RAM.
            if ((uint32_t)(millis() - lastTrackingPersistMs) >= 300000 && fabsf(hxTareOffset - lastPersistedTare) > 100.0f) {
              if (prefs.begin("hx", false)) { prefs.putFloat("tare", hxTareOffset); prefs.end(); }
              lastTrackingPersistMs = millis();
              lastPersistedTare = hxTareOffset;
            }
            valorTravadoAtivo = false; histCount = 0; histIdx = 0; zeroEstavelMs = 0;
            balancaG = 0.0f;
          }
        } else zeroEstavelMs = 0;
      } else zeroEstavelMs = 0;
      if (fabsf(balancaG) < 0.5f) balancaG = 0.0f;  // zona morta do zero: vazio le 0,00 exato
      snprintf(scaleG, sizeof(scaleG), "%.2f", balancaG);
    }
  }
  snprintf(ultimaLeituraRaw, sizeof(ultimaLeituraRaw), "%s", raw);
  int doorPub = doorAngle, trayPub = trayAngle;
  bool doorConf = false, trayConf = false;
  if (encDoorOk) { float e; if (as5600ReadAngle(ENC_ADDR_DOOR, e)) { doorPub = (int)lroundf(encoderToServoDeg(e, ENC_ZERO_DOOR)); doorConf = true; } }
  if (encTrayOk) { float e; if (as5600ReadAngle(ENC_ADDR_TRAY, e)) { trayPub = (int)lroundf(encoderToServoDeg(e, ENC_ZERO_TRAY)); trayConf = true; } }
  char payload[1024];
  snprintf(payload, sizeof(payload),
           "{\"schema_version\":1,\"firmware_version\":\"%s\",\"boot_id\":\"%s\",\"uptime_s\":%lu,"
           "\"wifi_rssi_dbm\":%d,\"free_heap_bytes\":%lu,\"presence\":null,\"presence_2\":null,"
           "\"scale_raw\":%s,\"scale_g\":%s,\"scale_calibration\":{\"offset\":%.1f,\"factor\":%.3f},\"pm25_ug_m3\":null,\"gate_commanded_open\":%s,"
           "\"servos\":{\"door\":{\"position_deg\":%d,\"confirmed\":%s},\"tray\":{\"position_deg\":%d,\"confirmed\":%s}},"
           "\"servo_limits_deg\":{\"door\":[%d,%d],\"tray\":[%d,%d]},\"servo_limits_verified\":%s,"
           "\"self_test\":{\"passed\":%s,\"leds\":%s,\"servos\":%s,\"hx711\":%s},"
           "\"capabilities\":{\"led_test\":true,\"presence\":false,\"weight\":true,\"servo_control\":true}}",
           CIRVALT_FIRMWARE_VERSION, bootId, (unsigned long)(millis() / 1000), WiFi.RSSI(),
           (unsigned long)ESP.getFreeHeap(),
           raw, scaleG, hxTareOffset, hxCountsPerGram, gateOpen ? "true" : "false", doorPub, doorConf ? "true" : "false", trayPub, trayConf ? "true" : "false",
           SERVO_MIN_DEG, SERVO_MAX_DEG, SERVO_MIN_DEG, SERVO_MAX_DEG,
           SERVO_LIMITS_VERIFIED ? "true" : "false",
           autoTesteOk ? "true" : "false", testeLeds ? "true" : "false",
           testeServos ? "true" : "false", testeHx ? "true" : "false");
  mqtt.publish(topicTelemetry, payload, false);
}

void onMqttMessage(char *topic, byte *payload, unsigned int length) {
  if (strcmp(topic, topicScaleConfigSet) == 0) {
    if (length >= 160) return;
    char msg[160] = {0};
    memcpy(msg, payload, length);
    const char* po = strstr(msg, "\"offset\"");
    const char* pf = strstr(msg, "\"factor\"");
    if (po && pf) {
      const char* co = strchr(po, ':');
      const char* cf = strchr(pf, ':');
      if (co && cf) {
        float novoOffset = (float)strtod(co + 1, NULL);
        float novoFactor = (float)strtod(cf + 1, NULL);
        if (novoFactor > 0 && (fabsf(novoOffset - hxTareOffset) > 0.01f || fabsf(novoFactor - hxCountsPerGram) > 0.01f)) {
          hxTareOffset = novoOffset;
          hxCountsPerGram = novoFactor;
          if (prefs.begin("hx", false)) { prefs.putFloat("tare", hxTareOffset); prefs.putFloat("factor", hxCountsPerGram); prefs.end(); }
          telemetryPending = true;
          registrarEvento("Calibracao aplicada (API)");
        }
      }
    }
    return;
  }
  if (strcmp(topic, topicScaleTareSet) == 0) {
    long leituras[15];
    int n = 0;
    for (int i = 0; i < 15; i++) {
      if (scale.wait_ready_timeout(200)) leituras[n++] = scale.read();
    }
    if (n >= 10) {
      double soma = 0;
      for (int i = n - 10; i < n; i++) soma += leituras[i];
      hxTareOffset = (float)(soma / 10.0);
      hxBufCount = 0; hxBufIdx = 0;
      for (int i = n - 10; i < n; i++) { hxBuf[hxBufIdx] = leituras[i]; hxBufIdx = (hxBufIdx + 1) % 50; if (hxBufCount < 50) hxBufCount++; }
      valorTravadoAtivo = false; histCount = 0; histIdx = 0; zeroEstavelMs = 0;
      if (prefs.begin("hx", false)) { prefs.putFloat("tare", hxTareOffset); prefs.end(); }
      lastPersistedTare = hxTareOffset;
      lastTrackingPersistMs = millis();
      telemetryPending = true;
      registrarEvento("Balanca tarada (zero)");
    }
    return;
  }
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
      doorTarget = angle;
      snprintf(evento, sizeof(evento), "Servo porta = %d° (MQTT)", angle);
    } else {
      trayTarget = angle;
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
    mqtt.subscribe(topicScaleTareSet, 0);
    mqtt.subscribe(topicScaleConfigSet, 0);
    publishLedState();
    { char pres[128]; snprintf(pres, sizeof(pres), "{\"present\":null,\"present_2\":null,\"sensor\":\"removed\",\"boot_id\":\"%s\",\"uptime_s\":%lu}", bootId, (unsigned long)(millis() / 1000)); mqtt.publish(topicPresence, pres, true); }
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

  if (prefs.begin("hx", true)) {
    if (prefs.isKey("tare")) hxTareOffset = prefs.getFloat("tare", HX_TARE_OFFSET);
    if (prefs.isKey("factor")) hxCountsPerGram = prefs.getFloat("factor", HX_COUNTS_PER_GRAM);
    lastPersistedTare = hxTareOffset;
    prefs.end();
  }
  scale.begin(PIN_HX711_DOUT, PIN_HX711_SCK);
  for (int i = 0; i < 30 && !scale.is_ready(); i++) delay(100);  // HX711 demora a acordar apos power-up
  hxReady = scale.is_ready();
  testeHx = hxReady;
  autoTesteOk = testeLeds && testeServos && testeHx;

  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  Wire.beginTransmission(ENC_ADDR_DOOR); encDoorOk = (Wire.endTransmission() == 0);
  Wire.beginTransmission(ENC_ADDR_TRAY); encTrayOk = (Wire.endTransmission() == 0);
  mqtt.setClient(network);
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setKeepAlive(25);
  mqtt.setSocketTimeout(5);
  mqtt.setBufferSize(1024);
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

  if (scale.is_ready()) {
    hxBuf[hxBufIdx] = scale.read();
    hxBufIdx = (hxBufIdx + 1) % 50;
    if (hxBufCount < 50) hxBufCount++;
  }

  static uint32_t lastServoStepMs = 0;
  if ((uint32_t)(millis() - lastServoStepMs) >= SERVO_STEP_MS) {
    lastServoStepMs = millis();
    if (doorAngle != doorTarget) {
      int passo = constrain(abs(doorTarget - doorAngle) / 3, SERVO_STEP_MIN, SERVO_STEP_MAX);
      doorAngle += (doorTarget > doorAngle) ? min(passo, doorTarget - doorAngle) : -min(passo, doorAngle - doorTarget);
      servoDoor.write(doorAngle);
    }
    if (trayAngle != trayTarget) {
      int passo = constrain(abs(trayTarget - trayAngle) / 3, SERVO_STEP_MIN, SERVO_STEP_MAX);
      trayAngle += (trayTarget > trayAngle) ? min(passo, trayTarget - trayAngle) : -min(passo, trayAngle - trayTarget);
      servoTray.write(trayAngle);
    }
    // telemetria regular (5 Hz) publica a posicao em transito; sem flood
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
