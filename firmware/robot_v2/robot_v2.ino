// Kids Robot Tank v2 - drive firmware (Xbox controller -> 4 motors)
// Board: DFRobot Romeo ESP32-S3 (DFR0994), 4 x TT gear motor, 2S LiPo (7.4 V)
//
// STATUS: written before the parts arrived. Not yet tested on the real board.
//         Check the pin table against your board before the first drive.
//
// Arduino IDE:
//   1. Settings -> Additional boards manager URLs, add:
//      https://raw.githubusercontent.com/ricardoquesada/esp32-arduino-lib-builder/master/bluepad32_files/package_esp32_bluepad32_index.json
//   2. Boards Manager -> install "esp32_bluepad32"
//   3. Tools -> Board -> esp32_bluepad32 -> "ESP32S3 Dev Module"
//      USB CDC On Boot = Enabled, Flash Size = 16MB, PSRAM = OPI PSRAM
//
// Romeo jumper: set PMODE to "PH/EN" (one pin = direction, one pin = speed).
//
// Controller: Xbox Wireless Controller. Hold the pairing button on top until the
// Xbox logo blinks fast. The robot connects on its own.
//
//   Left stick  = drive (up/down = forward/back, left/right = turn)
//   RB held     = turbo
//   B           = stop immediately
//   A           = horn (only if a buzzer is connected, see BUZZER_PIN)
//
// Safety built in:
//   - Motors stop when the controller disconnects or sends nothing for 0.5 s.
//   - Motor voltage is limited to about 6 V (TT motors are 3-6 V motors,
//     the battery gives up to 8.4 V when full).
//   - Optional: distance sensor stops forward driving in front of walls,
//     edge sensor stops forward driving at table edges and stairs.
//   - The board cannot measure the battery voltage. Use the LiPo alarm on the
//     balance plug, set to 3.5 V per cell.

#include <Bluepad32.h>

// ---------- motor pins (Romeo ESP32-S3, PH/EN mode) ----------
//               EN (speed)  PH (direction)
const int M_EN[4] = {12, 14,  9, 47};   // M1, M2, M3, M4
const int M_PH[4] = {13, 21, 10, 11};

// Which motor sits where. Default: M1 + M2 = left track, M3 + M4 = right track.
const bool IS_LEFT[4] = {true, true, false, false};
// Set to true for every motor that turns the wrong way on the first test.
bool INVERT[4] = {false, false, true, true};   // right side is mirrored

// ---------- optional parts (-1 = not connected) ----------
const int BUZZER_PIN = -1;   // active buzzer module, signal pin (e.g. a free IO on the 3-pin headers)
const int EDGE_PIN   = -1;   // TCRT5000 module, DO pin. LOW = floor seen, HIGH = no floor (edge)
#define USE_DISTANCE_SENSOR 0 // 1 = VL53L0X on I2C (needs library "VL53L0X" by Pololu)
const int I2C_SDA = -1;       // fill in from the Romeo pinout when you use the sensor
const int I2C_SCL = -1;

// ---------- tuning ----------
const float BATTERY_FULL_V = 8.4;    // 2S LiPo, full
const float MOTOR_MAX_V    = 6.0;    // TT motor limit
const int   MAX_DUTY       = int(255 * MOTOR_MAX_V / BATTERY_FULL_V);  // about 182
const int   KID_SPEED      = int(MAX_DUTY * 0.65);                     // normal top speed
const int   TURBO_SPEED    = MAX_DUTY;                                 // with RB held
const int   DEADZONE       = 60;     // stick range is about -512..511
const int   RAMP_STEP      = 8;      // smooth acceleration per 10 ms (protects the gears)
const int   STOP_DIST_MM   = 120;    // distance sensor: no forward driving closer than this
const uint32_t PAD_TIMEOUT_MS = 500;

const int PWM_FREQ = 20000;          // 20 kHz: quiet motors
const int PWM_BITS = 8;

#if USE_DISTANCE_SENSOR
#include <Wire.h>
#include <VL53L0X.h>
VL53L0X tof;
bool tofOk = false;
#endif

ControllerPtr pad = nullptr;
uint32_t lastPadData = 0;
int curL = 0, curR = 0;              // current speeds -255..255

// ---------- PWM helpers (arduino-esp32 2.x and 3.x) ----------
void pwmSetup(int pin, int ch) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttach(pin, PWM_FREQ, PWM_BITS);
#else
  ledcSetup(ch, PWM_FREQ, PWM_BITS);
  ledcAttachPin(pin, ch);
#endif
}
void pwmWrite(int pin, int ch, int duty) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(pin, duty);
#else
  ledcWrite(ch, duty);
#endif
}

void setMotor(int i, int speed) {
  if (INVERT[i]) speed = -speed;
  digitalWrite(M_PH[i], speed >= 0 ? HIGH : LOW);
  pwmWrite(M_EN[i], i, constrain(abs(speed), 0, MAX_DUTY));
}

void drive(int left, int right) {
  for (int i = 0; i < 4; i++) setMotor(i, IS_LEFT[i] ? left : right);
}

int ramp(int cur, int target) {
  if (target == 0 && abs(cur) <= RAMP_STEP * 2) return 0;   // stop quickly at the end
  if (target > cur) return min(cur + RAMP_STEP, target);
  if (target < cur) return max(cur - RAMP_STEP, target);
  return cur;
}

void horn(bool on) {
  if (BUZZER_PIN >= 0) digitalWrite(BUZZER_PIN, on ? HIGH : LOW);
}

// true if driving forward is not safe right now
bool frontBlocked() {
  if (EDGE_PIN >= 0 && digitalRead(EDGE_PIN) == HIGH) return true;
#if USE_DISTANCE_SENSOR
  if (tofOk) {
    uint16_t mm = tof.readRangeContinuousMillimeters();
    if (!tof.timeoutOccurred() && mm > 0 && mm < STOP_DIST_MM) return true;
  }
#endif
  return false;
}

// ---------- controller callbacks ----------
void onConnected(ControllerPtr ctl) {
  if (pad == nullptr) {
    pad = ctl;
    lastPadData = millis();
    Serial.println("Controller verbunden!");
    ctl->playDualRumble(0, 250, 0x80, 0x40);   // short buzz so the kid knows it worked
  }
}
void onDisconnected(ControllerPtr ctl) {
  if (pad == ctl) {
    pad = nullptr;
    Serial.println("Controller getrennt - Motoren aus");
  }
}

void setup() {
  Serial.begin(115200);
  delay(300);
  Serial.println("\n=== Kids Robot Tank v2: Fahr-Firmware (Romeo ESP32-S3) ===");

  for (int i = 0; i < 4; i++) {
    pinMode(M_PH[i], OUTPUT);
    pwmSetup(M_EN[i], i);
  }
  drive(0, 0);

  if (BUZZER_PIN >= 0) { pinMode(BUZZER_PIN, OUTPUT); horn(false); }
  if (EDGE_PIN >= 0) pinMode(EDGE_PIN, INPUT_PULLUP);

#if USE_DISTANCE_SENSOR
  if (I2C_SDA >= 0 && I2C_SCL >= 0) {
    Wire.begin(I2C_SDA, I2C_SCL);
    tof.setTimeout(50);
    tofOk = tof.init();
    if (tofOk) tof.startContinuous(30);
    Serial.println(tofOk ? "Abstandssensor ok" : "Abstandssensor nicht gefunden");
  }
#endif

  BP32.setup(&onConnected, &onDisconnected);
  BP32.enableNewBluetoothConnections(true);
  const uint8_t* a = BP32.localBdAddress();
  Serial.printf("Bluetooth-Adresse: %02X:%02X:%02X:%02X:%02X:%02X\n", a[0], a[1], a[2], a[3], a[4], a[5]);
  Serial.printf("Max. Motorleistung: %d/255 (ca. %.1f V)\n", MAX_DUTY, MOTOR_MAX_V);
  Serial.println("Warte auf Xbox-Controller (Pairing-Knopf oben gedrueckt halten)...");
}

void loop() {
  bool fresh = BP32.update();

  int targetL = 0, targetR = 0;
  bool hornOn = false;

  if (pad && pad->isConnected()) {
    if (fresh && pad->hasData()) lastPadData = millis();

    if (millis() - lastPadData < PAD_TIMEOUT_MS) {
      int y = -pad->axisY();             // up = positive
      int x =  pad->axisX();             // right = positive
      if (abs(y) < DEADZONE) y = 0;
      if (abs(x) < DEADZONE) x = 0;

      int top  = (pad->buttons() & BUTTON_SHOULDER_R) ? TURBO_SPEED : KID_SPEED;
      int fwd  = map(y, -512, 511, -top, top);
      int turn = map(x, -512, 511, -top, top);
      if (fwd > 0 && frontBlocked()) fwd = 0;   // backing up and turning stay possible
      targetL = constrain(fwd + turn, -top, top);
      targetR = constrain(fwd - turn, -top, top);

      hornOn = pad->a();
      if (pad->b()) { targetL = targetR = 0; curL = curR = 0; }
    }
  }

  curL = ramp(curL, targetL);
  curR = ramp(curR, targetR);
  drive(curL, curR);
  horn(hornOn);

  static uint32_t lastPrint = 0;
  if (millis() - lastPrint > 500) {
    lastPrint = millis();
    Serial.printf("Controller: %s  links: %4d  rechts: %4d%s\n",
                  pad ? "ja" : "nein", curL, curR, frontBlocked() ? "  [vorne blockiert]" : "");
  }
  delay(10);
}
