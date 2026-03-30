#include <WiFi.h>
#include <WiFiUdp.h>
#include <LiquidCrystal.h>

// LCD pins: RS, E, D4, D5, D6, D7
LiquidCrystal lcd(2, 15, 19, 18, 5, 4);

// GPIO pins
#define FAN_PIN   26
#define LIGHT_PIN 27

// WiFi credentials
const char* ssid = "projectiot";
const char* password = "projectiot";

// UDP settings
WiFiUDP udp;
unsigned int localUdpPort = 4210;  // UDP port to listen on
char incomingPacket[255];           // buffer for incoming packets

void setup() {
  Serial.begin(115200);

  pinMode(FAN_PIN, OUTPUT);
  pinMode(LIGHT_PIN, OUTPUT);
  digitalWrite(FAN_PIN, LOW);
  digitalWrite(LIGHT_PIN, LOW);

  lcd.begin(16, 2);
  lcd.setCursor(0, 0);
  lcd.print("   Home Auto  ");
  lcd.setCursor(0, 1);
  lcd.print("System Starting");
  delay(2000);
  lcd.clear();

  // Connect to WiFi
  WiFi.begin(ssid, password);
  lcd.setCursor(0, 0);
  lcd.print("Connecting WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("WiFi Connected");
  lcd.setCursor(0, 1);
  lcd.print(WiFi.localIP());
  delay(2000);
  lcd.clear();

  // Start UDP
  udp.begin(localUdpPort);
  Serial.printf("UDP listening on port %d\n", localUdpPort);
}

void loop() {
  int packetSize = udp.parsePacket();
  if (packetSize) {
    int len = udp.read(incomingPacket, 255);
    if (len > 0) incomingPacket[len] = 0;

    String command = String(incomingPacket);
    Serial.println("Received: " + command);

    // Control devices
    if (command == "A") {           // Fan ON
      digitalWrite(FAN_PIN, HIGH);
      lcd.setCursor(0, 0);
      lcd.print("Fan ON  ");
    } else if (command == "a") {    // Fan OFF
      digitalWrite(FAN_PIN, LOW);
      lcd.setCursor(0, 0);
      lcd.print("Fan OFF ");
    } else if (command == "B") {    // Light ON
      digitalWrite(LIGHT_PIN, HIGH);
      lcd.setCursor(0, 1);
      lcd.print("Light ON  ");
    } else if (command == "b") {    // Light OFF
      digitalWrite(LIGHT_PIN, LOW);
      lcd.setCursor(0, 1);
      lcd.print("Light OFF ");
    }
  }
}
