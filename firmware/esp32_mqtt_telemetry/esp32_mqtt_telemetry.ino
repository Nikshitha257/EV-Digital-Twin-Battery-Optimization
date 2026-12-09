/*
 * ESP32 telemetry starter: ACS712 current + MPU6050 acceleration -> MQTT.
 * Install libraries: PubSubClient, Adafruit MPU6050, Adafruit Unified Sensor.
 *
 * Safety:
 * - Never connect a 5 V sensor output directly to an ESP32 ADC.
 * - Confirm your ACS712 board variant, voltage range and sensitivity.
 * - Calibrate zeroCurrentV and voltsPerAmp using a known reference.
 * - Do not use this sketch as a battery protection system or traction controller.
 * - Set credentials locally; do not commit real Wi-Fi/MQTT secrets.
 */
#include <WiFi.h>
#include <PubSubClient.h>
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
const char* MQTT_HOST = "192.168.1.10";
const uint16_t MQTT_PORT = 1883;
const int ACS712_PIN = 34;

// Calibration placeholders: calibrate for the specific module and ADC setup.
float zeroCurrentV = 1.65f;
float voltsPerAmp = 0.100f;

WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);
Adafruit_MPU6050 mpu;
bool mpuReady = false;

void connectWiFi() {
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) delay(500);
}
void connectMQTT() {
  while (!mqtt.connected()) {
    if (!mqtt.connect("ev-twin-esp32")) delay(1500);
  }
}
void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  Wire.begin(21, 22);
  connectWiFi();
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mpuReady = mpu.begin();
  if (!mpuReady) Serial.println("MPU6050 not detected; check wiring.");
}
void loop() {
  if (WiFi.status() != WL_CONNECTED) connectWiFi();
  if (!mqtt.connected()) connectMQTT();
  mqtt.loop();

  const int raw = analogRead(ACS712_PIN);
  const float adcV = raw * (3.3f / 4095.0f);
  const float currentA = (adcV - zeroCurrentV) / voltsPerAmp;

  float ax=0, ay=0, az=0;
  sensors_event_t accel, gyro, temp;
  if (mpuReady) {
    mpu.getEvent(&accel, &gyro, &temp);
    ax = accel.acceleration.x;
    ay = accel.acceleration.y;
    az = accel.acceleration.z;
  }

  char payload[256];
  snprintf(payload, sizeof(payload),
    "{\"current_a\":%.3f,\"accel_x\":%.3f,\"accel_y\":%.3f,\"accel_z\":%.3f,\"uptime_ms\":%lu}",
    currentA, ax, ay, az, (unsigned long)millis());
  mqtt.publish("ev-twin/telemetry", payload);
  Serial.println(payload);
  delay(1000);
}
