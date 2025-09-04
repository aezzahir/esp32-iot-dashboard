#include <Arduino.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include "secret.h"   // <- include your credentials


const int POT_PIN = 34;


int readPotAveraged(uint8_t n=16){
  long a=0; for(uint8_t i=0;i<n;i++){ a+=analogRead(POT_PIN); delayMicroseconds(250);} return (int)(a/n);
}
void connectWiFi(){
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("WiFi connecting");
  for (int i=0;i<60 && WiFi.status()!=WL_CONNECTED;i++){ delay(500); Serial.print("."); }
  Serial.println(); if (WiFi.status()==WL_CONNECTED){ Serial.println(WiFi.localIP()); } else { Serial.println("WiFi failed"); }
}

void setup(){
  Serial.begin(115200);
  delay(200);
  analogReadResolution(12);
  analogSetPinAttenuation(POT_PIN, ADC_11db);
  pinMode(POT_PIN, INPUT);
  connectWiFi();
}

uint32_t tick = 0;

void loop() {
  if (WiFi.status() != WL_CONNECTED) { connectWiFi(); delay(1000); return; }

  WiFiClient client;
  HTTPClient http;
  http.setTimeout(5000);
  http.setReuse(false);

  // Health check every 30 seconds (not every loop)
  if (tick % 30 == 0) {
    if (http.begin(client, String(BACKEND) + "/healthz")) {
      int code = http.GET();
      Serial.printf("GET /healthz -> %d\n", code);
      http.end();
      if (code != 200) { delay(1000); tick++; return; }
    } else {
      Serial.println("healthz begin() failed");
      delay(1000); tick++; return;
    }
  }

  // Read + POST
  int raw = readPotAveraged(16);
  float norm = raw / 4095.0f;

  if (http.begin(client, String(BACKEND) + "/ingest")) {
    http.addHeader("Content-Type", "application/json");
    http.addHeader("X-API-Key", API_KEY);

    String body = String("{\"device_id\":\"") + DEVICE_ID +
                  "\",\"metric\":\"pot\",\"value\":" + raw +
                  ",\"norm\":" + String(norm,4) + "}";
    int code = http.POST(body);
    Serial.printf("POST /ingest -> %d\n", code);
    http.end();
  } else {
    Serial.println("ingest begin() failed");
  }

  tick++;
  delay(1000);
}
