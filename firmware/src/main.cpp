#include <Arduino.h>

// Pin definitions (aligned with config/pins_esp32.yaml)
constexpr int PIN_X_STEP = 18;
constexpr int PIN_X_DIR  = 19;
constexpr int PIN_Y_STEP = 21;
constexpr int PIN_Y_DIR  = 22;
constexpr int PIN_Z_STEP = 23;
constexpr int PIN_Z_DIR  = 25;
constexpr int PIN_EN     = 26;

constexpr int PIN_LIM_X_MIN = 32;
constexpr int PIN_LIM_Y_MIN = 33;
constexpr int PIN_LIM_Z_TOP = 34;
constexpr int PIN_ESTOP     = 4;

constexpr uint32_t HEARTBEAT_TIMEOUT_MS = 500;
constexpr int PROTOCOL_VERSION = 1;

bool homed = false;
bool estopActive = false;
bool zAtTop = true;
uint32_t lastHeartbeatMs = 0;

void emergencyStop(const char* reason) {
  estopActive = true;
  digitalWrite(PIN_EN, HIGH); // Disable steppers (active LOW)
  Serial.print("V1|0|ERR|ESTOP:");
  Serial.println(reason);
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_EN, OUTPUT);
  digitalWrite(PIN_EN, HIGH);

  pinMode(PIN_X_STEP, OUTPUT);
  pinMode(PIN_X_DIR, OUTPUT);
  pinMode(PIN_Y_STEP, OUTPUT);
  pinMode(PIN_Y_DIR, OUTPUT);
  pinMode(PIN_Z_STEP, OUTPUT);
  pinMode(PIN_Z_DIR, OUTPUT);

  pinMode(PIN_LIM_X_MIN, INPUT_PULLUP);
  pinMode(PIN_LIM_Y_MIN, INPUT_PULLUP);
  pinMode(PIN_LIM_Z_TOP, INPUT);
  pinMode(PIN_ESTOP, INPUT);

  lastHeartbeatMs = millis();
}

void loop() {
  // Hardware E-stop sense
  if (digitalRead(PIN_ESTOP) == LOW) {
    if (!estopActive) emergencyStop("HW_ESTOP");
    return;
  }

  // Host heartbeat watchdog
  if (millis() - lastHeartbeatMs > HEARTBEAT_TIMEOUT_MS) {
    if (!estopActive) emergencyStop("WATCHDOG_TIMEOUT");
  }

  if (Serial.available()) {
    String line = Serial.readStringUntil('\n');
    line.trim();
    if (line.length() == 0) return;

    // Expected: V1|<seq>|<CMD>|<args>|<crc>
    if (!line.startsWith("V1|")) {
      Serial.println("V1|0|ERR|BAD_VERSION");
      return;
    }
    lastHeartbeatMs = millis();

    int firstSep = line.indexOf('|');
    int secondSep = line.indexOf('|', firstSep + 1);
    int thirdSep = line.indexOf('|', secondSep + 1);
    if (secondSep < 0 || thirdSep < 0) {
      Serial.println("V1|0|ERR|MALFORMED");
      return;
    }
    String seq = line.substring(firstSep + 1, secondSep);
    String cmd = line.substring(secondSep + 1, thirdSep);

    if (cmd == "HB") {
      Serial.println("V1|" + seq + "|ACK|HB");
    } else if (cmd == "HOME") {
      digitalWrite(PIN_EN, LOW);
      zAtTop = true;
      homed = true;
      Serial.println("V1|" + seq + "|ACK|HOME");
    } else if (cmd == "XY") {
      if (!homed || !zAtTop || estopActive) {
        Serial.println("V1|" + seq + "|ERR|INTERLOCK");
      } else {
        Serial.println("V1|" + seq + "|ACK|XY");
      }
    } else if (cmd == "Z") {
      if (!homed || estopActive) {
        Serial.println("V1|" + seq + "|ERR|INTERLOCK");
      } else {
        Serial.println("V1|" + seq + "|ACK|Z");
      }
    } else {
      Serial.println("V1|" + seq + "|ERR|UNKNOWN_CMD");
    }
  }
}
