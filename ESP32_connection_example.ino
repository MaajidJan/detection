#include <Wire.h>
#include <MPU6050.h>

MPU6050 mpu;

#define SDA_PIN 19
#define SCL_PIN 20

void setup() {
  Wire.begin(SDA_PIN, SCL_PIN);
  Serial.begin(115200);
  mpu.initialize();
  if(mpu.testConnection()){
      Serial.println("MPU6050 connected!");
  } else {
      Serial.println("MPU6050 failed!");
  }
}

void loop() {
  int16_t ax, ay, az, gx, gy, gz;
  mpu.getMotion6(&ax, &ay, &az, &gx, &gy, &gz);

  Serial.print(ax); Serial.print(",");
  Serial.print(ay); Serial.print(",");
  Serial.print(az); Serial.print(",");
  Serial.print(gx); Serial.print(",");
  Serial.print(gy); Serial.print(",");
  Serial.println(gz);

  delay(10);
}
