#include <ESP8266WiFi.h>
#include <MFRC522.h>
#include <SPI.h>


const char* ssid = "V-WAVE";
const char* password = "12345678";
WiFiServer server(80);

#define rstpin   D1
#define sspin   D2

#define blueled D0
#define redled D3
#define greenled D4
#define buzz D8

int leds[] = {blueled,redled,greenled,buzz};

MFRC522 rfid(sspin,rstpin);

void setup() {
  Serial.begin(115200);
  WiFi.mode(WIFI_AP);
  WiFi.softAP(ssid, password);

  IPAddress IP = WiFi.softAPIP();
  Serial.print("ESP AP IP: ");
  Serial.println(IP);
  
  initleds(leds);
  SPI.begin();
  rfid.PCD_Init();
  Serial.println("RFID READY");

  server.begin();
}

void loop() {
  ledanimi_when_notconnected();
  WiFiClient client = server.available();
  if (client) {
    Serial.println("Client connected");
    while (client.connected()) {

       stopCurrentFunction(leds);

      if (client.available()) {
        String cmd = client.readStringUntil('\n');
        cmd.trim();
        Serial.println("Received: " + cmd);

        if (cmd == "TRUE") {
          inditleds();
          client.println("👍🏻👍🏻👍🏻👍🏻");
        } else if (cmd == "FALSE") {
          inditleds1();
          client.println("👎🏿👎🏿👎🏿👎🏿");
        } 
        }
      if (rfid.PICC_IsNewCardPresent() && rfid.PICC_ReadCardSerial()) {
        Serial.println("RFID initialized");

        Serial.print("CARD UID: ");
        for (byte i = 0; i < rfid.uid.size; i++){
          Serial.print(rfid.uid.uidByte[i]);
          Serial.print(i < rfid.uid.size - 1 ? " " : "\n");
        }
        client.print("CARD UID: ");
        for (byte i = 0; i < rfid.uid.size; i++){
          client.print(String(rfid.uid.uidByte[i]));
          client.print(i < rfid.uid.size - 1 ? " " : "\n");
        }
        

        rfid.PICC_HaltA();
        rfid.PCD_StopCrypto1();
        
      }
      }
    }

    client.stop();
    Serial.println("Client disconnected");
  

}

void initleds(int leds[]){
  for (int i=0; i<4; i++){
    pinMode(leds[i], OUTPUT);
  }
}


void inditleds(){
  digitalWrite(greenled, HIGH);
  digitalWrite(buzz, HIGH);
  delay(1500);
  digitalWrite(greenled, LOW);
  digitalWrite(buzz, LOW);
}

void inditleds1(){
  digitalWrite(redled, HIGH);
  digitalWrite(buzz, HIGH);
  delay(200);
  digitalWrite(redled, LOW);
  digitalWrite(buzz, LOW);
  delay(200);
  digitalWrite(redled, HIGH);
  digitalWrite(buzz, HIGH);
  delay(200);
  digitalWrite(redled, LOW);
  digitalWrite(buzz, LOW);
}


void ledanimi_when_notconnected(){
  for (int i=0; i<3; i++){
    digitalWrite(leds[i],HIGH);
    delay(500);
    digitalWrite(leds[i],LOW);
    delay(500);
  }
}


void stopCurrentFunction(int leds[]) {
  for(int i=0; i<4; i++){
    digitalWrite(leds[i], LOW);
  }
}


