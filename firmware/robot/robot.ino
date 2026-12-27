// Kids Robot Tank - drive firmware v1 (Xbox controller -> two tracks)
// Board: DFRobot FireBeetle 2 ESP32-S3 + Fermion TB6612 (DIR + PWM per motor)
//
// Arduino IDE:
//   1. Settings -> Additional boards manager URLs, add:
//      https://raw.githubusercontent.com/ricardoquesada/esp32-arduino-lib-builder/master/bluepad32_files/package_esp32_bluepad32_index.json
//   2. Boards Manager -> install "esp32_bluepad32"
//   3. Tools -> Board -> esp32_bluepad32 -> "ESP32S3 Dev Module", USB CDC On Boot = Enabled
//
// Controller: Xbox Wireless Controller (BLE firmware). Hold the pairing button
// on top until the Xbox logo blinks fast. The robot connects on its own.
//
// Drive: left stick = drive (up/down = forward/back, left/right = turn)
//        RB held     = turbo (full speed), otherwise kid speed
//        B           = stop immediately
// If the controller disconnects, the motors stop.

#include <Bluepad32.h>

// ---------- pins (see docs/wiring.md) ----------
const int PIN_PWM1 = 17;  // SCK -> TB6612 PWM1 (motor 1 = rear / left)
const int PIN_DIR1 = 15;  // MO  -> TB6612 DIR1
const int PIN_PWM2 = 16;  // MI  -> TB6612 PWM2 (motor 2 = front / right)
const int PIN_DIR2 = 9;   // D7  -> TB6612 DIR2

// ---------- tuning ----------
bool INVERT_LEFT  = false;   // set true if the left track drives backwards
bool INVERT_RIGHT = false;   // set true if the right track drives backwards
bool SWAP_SIDES   = false;   // set true if left/right are swapped
const int KID_SPEED   = 150; // 0..255, normal top speed
const int TURBO_SPEED = 255; // with RB held
const int DEADZONE    = 60;  // stick range is about -512..511
const int RAMP_STEP   = 12;  // smooth acceleration per 10 ms

const int PWM_FREQ = 20000;  // 20 kHz: quiet motors
const int PWM_BITS = 8;

ControllerPtr pad = nullptr;
int curL = 0, curR = 0;      // current speeds -255..255

// ---------- PWM helpers (work with arduino-esp32 2.x and 3.x) ----------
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

void setMotor(int pwmPin, int ch, int dirPin, int speed, bool invert) {
  if (invert) speed = -speed;
  digitalWrite(dirPin, speed >= 0 ? HIGH : LOW);
  pwmWrite(pwmPin, ch, constrain(abs(speed), 0, 255));
}

void drive(int left, int right) {
  if (SWAP_SIDES) { int t = left; left = right; right = t; }
  setMotor(PIN_PWM1, 0, PIN_DIR1, left,  INVERT_LEFT);
  setMotor(PIN_PWM2, 1, PIN_DIR2, right, INVERT_RIGHT);
}

int ramp(int cur, int target) {
  if (target > cur) return min(cur + RAMP_STEP, target);
  if (target < cur) return max(cur - RAMP_STEP, target);
  return cur;
}

// ---------- controller callbacks ----------
void onConnected(ControllerPtr ctl) {
  if (pad == nullptr) {
    pad = ctl;
    Serial.println("Controller verbunden!");
    ctl->playDualRumble(0, 250, 0x80, 0x40);  // short buzz so the kid knows it worked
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
  Serial.println("\n=== Kids Robot Tank: Fahr-Firmware v1 ===");

  pinMode(PIN_DIR1, OUTPUT);
  pinMode(PIN_DIR2, OUTPUT);
  pwmSetup(PIN_PWM1, 0);
  pwmSetup(PIN_PWM2, 1);
  drive(0, 0);

  BP32.setup(&onConnected, &onDisconnected);
  BP32.enableNewBluetoothConnections(true);
  Serial.print("Bluetooth-Adresse: ");
  const uint8_t* a = BP32.localBdAddress();
  Serial.printf("%02X:%02X:%02X:%02X:%02X:%02X\n", a[0], a[1], a[2], a[3], a[4], a[5]);
  Serial.println("Warte auf Xbox-Controller (Pairing-Knopf oben gedrueckt halten)...");
}

void loop() {
  BP32.update();

  int targetL = 0, targetR = 0;
  if (pad && pad->isConnected() && pad->hasData()) {
    int y = -pad->axisY();             // up = positive
    int x =  pad->axisX();             // right = positive
    if (abs(y) < DEADZONE) y = 0;
    if (abs(x) < DEADZONE) x = 0;

    int top = (pad->buttons() & BUTTON_SHOULDER_R) ? TURBO_SPEED : KID_SPEED;
    int fwd  = map(y, -512, 511, -top, top);
    int turn = map(x, -512, 511, -top, top);
    targetL = constrain(fwd + turn, -top, top);
    targetR = constrain(fwd - turn, -top, top);

    if (pad->b()) { targetL = targetR = 0; curL = curR = 0; }
  }

  curL = ramp(curL, targetL);
  curR = ramp(curR, targetR);
  drive(curL, curR);

  static uint32_t lastPrint = 0;
  if (millis() - lastPrint > 500) {
    lastPrint = millis();
    Serial.printf("Controller: %s  links: %4d  rechts: %4d\n", pad ? "ja" : "nein", curL, curR);
  }
  delay(10);
}
