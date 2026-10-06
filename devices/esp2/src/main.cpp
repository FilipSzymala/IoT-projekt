#include <WiFi.h>
#include <Wire.h>
#include <DHTesp.h>
#include <Adafruit_BMP085.h>
#include <PubSubClient.h>

#define DHT_PIN 15

const char* DEVICE_ID = "esp2";

const char* WIFI_SSID = "Wokwi-GUEST";
const char* WIFI_PASSWORD = "";

const char* MQTT_BROKER = "test.mosquitto.org";
const int MQTT_PORT = 1883;
const char* MQTT_CLIENT_ID_PREFIX = "fszymala";

const char* MQTT_TOPIC = "iot/fszymala/weather/esp2/telemetry";

DHTesp dht;
Adafruit_BMP085 bmp;

WiFiClient wifiClient;
PubSubClient mqttClient(wifiClient);

void connectWiFi() {
  Serial.println();
  Serial.println("WiFi setup run...");
  Serial.print("Connecting to: ");
  Serial.println(WIFI_SSID);

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD, 6);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println();
  Serial.println("WiFi connected!");
  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());
  Serial.println("WiFi setup done.");
}

void connectMQTT() {
  Serial.println();
  Serial.println("MQTT setup run...");

  while (!mqttClient.connected()) {
    String clientId = MQTT_CLIENT_ID_PREFIX + String(DEVICE_ID);

    Serial.print("Connecting to MQTT broker... ");

    if (mqttClient.connect(clientId.c_str())) {
      Serial.println("connected!");
    } else {
      Serial.print("failed, rc=");
      Serial.println(mqttClient.state());
      delay(2000);
    }
  }

  Serial.println("MQTT setup done.");
}

void setup() {
  Serial.begin(115200);

  Serial.println();
  Serial.println("=== Weather Node ===");
  Serial.println("Sensors setup run...");
  Serial.print("Device: ");
  Serial.println(DEVICE_ID);

  // DHT22
  dht.setup(DHT_PIN, DHTesp::DHT22);

  // I2C: SDA=21, SCL=22
  Wire.begin(21, 22);

  // BMP180
  if (!bmp.begin()) {
    Serial.println("ERROR: BMP180 not found!");
    while (true) {
      delay(1000);
    }
  }

  Serial.println("Sensors setup done.");

  connectWiFi();

  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);
  connectMQTT();
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    connectWiFi();
  }

  if (!mqttClient.connected()) {
    connectMQTT();
  }

  mqttClient.loop();

  TempAndHumidity dhtData = dht.getTempAndHumidity();

  float temperature = dhtData.temperature;
  float humidity = dhtData.humidity;

  // BMP180 Pa -> hPa
  float pressure = bmp.readPressure() / 100.0;

  Serial.println();
  Serial.println("------------------------");

  Serial.print("Device:      ");
  Serial.println(DEVICE_ID);

  Serial.print("Temperature: ");
  Serial.print(temperature, 2);
  Serial.println(" C");

  Serial.print("Humidity:    ");
  Serial.print(humidity, 2);
  Serial.println(" %");

  Serial.print("Pressure:    ");
  Serial.print(pressure, 2);
  Serial.println(" hPa");

  char payload[256];

  snprintf(
    payload,
    sizeof(payload),
    "{\"device_id\":\"%s\",\"temperature\":%.2f,\"humidity\":%.2f,\"pressure\":%.2f}",
    DEVICE_ID,
    temperature,
    humidity,
    pressure
  );

  bool published = mqttClient.publish(MQTT_TOPIC, payload);

  Serial.print("MQTT topic:  ");
  Serial.println(MQTT_TOPIC);

  Serial.print("MQTT payload: ");
  Serial.println(payload);

  Serial.print("Published:   ");
  Serial.println(published ? "YES" : "NO");

  delay(5000);
}