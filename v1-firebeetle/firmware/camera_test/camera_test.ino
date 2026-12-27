// Camera test for the FireBeetle 2 ESP32-S3 (DFR0975-U) - no soldering, USB-C only.
// The board opens its own Wi-Fi "Panzer-Cam" (password: panzer123).
// Connect a phone and open http://192.168.4.1 (still image) or http://192.168.4.1/stream (live).
//
// Arduino IDE: board "ESP32S3 Dev Module", USB CDC On Boot = Enabled,
//              PSRAM = OPI PSRAM, Flash Size = 16MB, Partition Scheme = Huge APP.
// Library:     DFRobot_AXP313A (Library Manager, or https://github.com/DFRobot/DFRobot_AXP313A)

#include "esp_camera.h"
#include <WiFi.h>
#include <WebServer.h>
#include "DFRobot_AXP313A.h"

// FireBeetle 2 ESP32-S3 camera pins (DFRobot wiki)
#define PWDN_GPIO_NUM  -1
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM  45
#define SIOD_GPIO_NUM   1
#define SIOC_GPIO_NUM   2
#define Y9_GPIO_NUM    48
#define Y8_GPIO_NUM    46
#define Y7_GPIO_NUM     8
#define Y6_GPIO_NUM     7
#define Y5_GPIO_NUM     4
#define Y4_GPIO_NUM    41
#define Y3_GPIO_NUM    40
#define Y2_GPIO_NUM    39
#define VSYNC_GPIO_NUM  6
#define HREF_GPIO_NUM  42
#define PCLK_GPIO_NUM   5

const char* AP_NAME = "Panzer-Cam";
const char* AP_PASS = "panzer123";

DFRobot_AXP313A axp;
WebServer server(80);

void handleRoot() {
  server.send(200, "text/html",
    "<html><head><meta name='viewport' content='width=device-width'></head>"
    "<body style='margin:0;background:#111;text-align:center'>"
    "<img src='/stream' style='width:100%;max-width:640px'></body></html>");
}

void handleStream() {
  WiFiClient client = server.client();
  client.print("HTTP/1.1 200 OK\r\nContent-Type: multipart/x-mixed-replace; boundary=frame\r\n\r\n");
  while (client.connected()) {
    camera_fb_t* fb = esp_camera_fb_get();
    if (!fb) { delay(10); continue; }
    client.printf("--frame\r\nContent-Type: image/jpeg\r\nContent-Length: %u\r\n\r\n", fb->len);
    client.write(fb->buf, fb->len);
    client.print("\r\n");
    esp_camera_fb_return(fb);
    delay(30);
  }
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.println("\n=== Camera test starting ===");

  while (axp.begin() != 0) { Serial.println("Camera power chip (AXP313A) not found..."); delay(1000); }
  axp.enableCameraPower(axp.eOV2640);
  Serial.println("Camera power on.");

  camera_config_t c = {};
  c.ledc_channel = LEDC_CHANNEL_0;  c.ledc_timer = LEDC_TIMER_0;
  c.pin_d0 = Y2_GPIO_NUM; c.pin_d1 = Y3_GPIO_NUM; c.pin_d2 = Y4_GPIO_NUM; c.pin_d3 = Y5_GPIO_NUM;
  c.pin_d4 = Y6_GPIO_NUM; c.pin_d5 = Y7_GPIO_NUM; c.pin_d6 = Y8_GPIO_NUM; c.pin_d7 = Y9_GPIO_NUM;
  c.pin_xclk = XCLK_GPIO_NUM; c.pin_pclk = PCLK_GPIO_NUM; c.pin_vsync = VSYNC_GPIO_NUM; c.pin_href = HREF_GPIO_NUM;
  c.pin_sccb_sda = SIOD_GPIO_NUM; c.pin_sccb_scl = SIOC_GPIO_NUM;
  c.pin_pwdn = PWDN_GPIO_NUM; c.pin_reset = RESET_GPIO_NUM;
  c.xclk_freq_hz = 20000000;
  c.pixel_format = PIXFORMAT_JPEG;
  c.frame_size = FRAMESIZE_VGA;
  c.jpeg_quality = 12;
  c.fb_count = 2;
  c.fb_location = CAMERA_FB_IN_PSRAM;
  c.grab_mode = CAMERA_GRAB_LATEST;

  esp_err_t err = esp_camera_init(&c);
  if (err != ESP_OK) {
    Serial.printf("ERROR: camera did not start (0x%x). Check the ribbon: fully inserted, gold contacts facing UP (away from the board), latch closed.\n", err);
    return;
  }
  Serial.println("Camera OK.");

  WiFi.softAP(AP_NAME, AP_PASS);
  Serial.print("Wi-Fi: "); Serial.print(AP_NAME); Serial.print("  password: "); Serial.println(AP_PASS);
  Serial.print("Open in a browser: http://"); Serial.println(WiFi.softAPIP());

  server.on("/", handleRoot);
  server.on("/stream", handleStream);
  server.begin();
}

void loop() {
  server.handleClient();
}
