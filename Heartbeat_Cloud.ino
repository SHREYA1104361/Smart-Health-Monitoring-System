#define BLYNK_TEMPLATE_ID "TMPL3VnRle0Rd"         // <-- YOUR ID HERE
#define BLYNK_TEMPLATE_NAME "Temperature"         // <-- YOUR TEMPLATE NAME
#include <ESP8266WiFi.h>
#include <WiFiClientSecure.h>
#include <ESP8266HTTPClient.h>
#include <ThingSpeak.h>
#include <BlynkSimpleEsp8266.h>

#define BLYNK_TEMPLATE_ID "TMPL3VnRle0Rd"
#define BLYNK_TEMPLATE_NAME "Temperature"
char auth[] = "M1NptitDC3qN4hptbO3fxEdGJirmgViM"; // Replace with your Blynk token

const char* ssid = "Realme C33";
const char* password = "1234567890";

WiFiClient client;
WiFiClientSecure secureClient;

unsigned long myChannelNumber = 2318658;
const char* myWriteAPIKey = "O08A19OW9XX98TD7";

const int PULSE_SENSOR_PIN = A0;
const int LED_PIN_1 = D1;
const int LED_PIN_2 = D2;
const int LED_PIN_3 = D3;

const int HIGH_THRESHOLD = 125;
const int LOW_THRESHOLD = 60;

int heartRate = 0;
bool highLEDState = LOW;
bool normalLEDState = LOW;
bool lowLEDState = LOW;

BlynkTimer timer;

const char* googleScriptURL = "https://script.google.com/macros/s/AKfycby_4S8-gxN5gqRg5kMA5zc8F4YwlQrSlTDJw3nqJz1yrT8TAZbdSBKBjNvh0PFX_WbA/exec";

void setup() {
  Serial.begin(115200);
  Blynk.begin(auth, ssid, password);

  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println(" connected");
  Serial.println(WiFi.localIP());

  ThingSpeak.begin(client);

  pinMode(PULSE_SENSOR_PIN, INPUT);
  pinMode(LED_PIN_1, OUTPUT);
  pinMode(LED_PIN_2, OUTPUT);
  pinMode(LED_PIN_3, OUTPUT);

  secureClient.setInsecure();  // For HTTPS without certificate verification

  timer.setInterval(2000L, readSensorData); // Every 2 seconds
}

void loop() {
  Blynk.run();
  timer.run();
}

void readSensorData() {
  static bool data_state = false;

  int sensorValue = analogRead(PULSE_SENSOR_PIN);
  heartRate = map(sensorValue, 0, 1023, 50, 120); // Simulated mapping

  Serial.print("Heart Rate: ");
  Serial.println(heartRate);

  // LED & Blynk Status
  if (heartRate > HIGH_THRESHOLD) {
    highLEDState = HIGH;
    normalLEDState = LOW;
    lowLEDState = LOW;
    Blynk.virtualWrite(V0, 1);  // High
  } else if (heartRate < LOW_THRESHOLD) {
    highLEDState = LOW;
    normalLEDState = LOW;
    lowLEDState = HIGH;
    Blynk.virtualWrite(V0, 2);  // Low
  } else {
    highLEDState = LOW;
    normalLEDState = HIGH;
    lowLEDState = LOW;
    Blynk.virtualWrite(V0, 0);  // Normal
  }

  digitalWrite(LED_PIN_1, highLEDState);
  digitalWrite(LED_PIN_2, normalLEDState);
  digitalWrite(LED_PIN_3, lowLEDState);

  // Alternate write to ThingSpeak
  if (data_state) {
    ThingSpeak.writeField(myChannelNumber, 1, heartRate, myWriteAPIKey);
    data_state = false;
  } else {
    data_state = true;
  }

  Blynk.virtualWrite(V5, heartRate);  // Send to Blynk

  if (heartRate > 20) {
    Blynk.logEvent("temp_alert", "Heart Rate Alert: " + String(heartRate));
  }

  // Send to Google Sheets via Web App
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient https;
    String fullURL = String(googleScriptURL) + "?heartbeat=" + String(heartRate);
    if (https.begin(secureClient, fullURL)) {
      int httpCode = https.GET();
      if (httpCode > 0) {
        Serial.println("Google Sheet Response: " + https.getString());
      } else {
        Serial.print("HTTP Error: ");
        Serial.println(https.errorToString(httpCode));
      }
      https.end();
    } else {
      Serial.println("HTTPS begin failed");
    }
  }
}
