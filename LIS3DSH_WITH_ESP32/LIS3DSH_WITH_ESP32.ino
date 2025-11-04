#include <Wire.h>
#include <math.h>

// ESP32-C3 SuperMini I2C пины / ESP32-C3 SuperMini I2C pins
#define SDA_PIN 4  // GPIO4
#define SCL_PIN 5  // GPIO5
//#define SDA_PIN 8  // GPIO8 - SDA
//#define SCL_PIN 9  // GPIO9 - SCL

// LIS3DSH I2C адрес (будет определен автоматически) / LIS3DSH I2C address (will be determined automatically)
uint8_t LIS3DSH_ADDR = 0x19;  // По умолчанию 0x19, если SDO/SA0 к VCC / Default 0x19 if SDO/SA0 to VCC

// LIS3DSH регистры / LIS3DSH registers
#define LIS3DSH_WHO_AM_I    0x0F
#define LIS3DSH_CTRL_REG1   0x20
#define LIS3DSH_CTRL_REG4   0x23
#define LIS3DSH_OUT_X_L     0x28
#define LIS3DSH_OUT_X_H     0x29
#define LIS3DSH_OUT_Y_L     0x2A
#define LIS3DSH_OUT_Y_H     0x2B
#define LIS3DSH_OUT_Z_L     0x2C
#define LIS3DSH_OUT_Z_H     0x2D

// Чувствительность для ±2g (младший разряд в мg) / Sensitivity for ±2g (LSB in mg)
#define LIS3DSH_SENSITIVITY_2G 0.061f  // мg/LSB

int16_t accel_x, accel_y, accel_z;
float accel_x_g, accel_y_g, accel_z_g;
float pitch, roll;  // Углы наклона / Tilt angles

// Функция записи в регистр / Write register function
bool lis3dsh_write(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(LIS3DSH_ADDR);
  Wire.write(reg);
  Wire.write(value);
  return (Wire.endTransmission() == 0);
}

// Функция чтения регистра / Read register function
uint8_t lis3dsh_read(uint8_t reg) {
  Wire.beginTransmission(LIS3DSH_ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return 0; // repeated start
  if (Wire.requestFrom(LIS3DSH_ADDR, 1) != 1) return 0;
  return Wire.read();
}

// Функция чтения 16-битного значения (младший и старший байт) / Read 16-bit value function (low and high byte)
int16_t lis3dsh_read16(uint8_t reg_low) {
  uint8_t low = lis3dsh_read(reg_low);
  uint8_t high = lis3dsh_read(reg_low + 1);
  return (int16_t)((high << 8) | low);
}

// Проверка идентификации датчика / Sensor identification check
bool lis3dsh_check() {
  uint8_t who_am_i = lis3dsh_read(LIS3DSH_WHO_AM_I);
  if (who_am_i == 0x33) {
    Serial.print("[OK] LIS3DSH найден на адресе 0x");
    Serial.print(LIS3DSH_ADDR, HEX);
    Serial.print("! WHO_AM_I=0x");
    Serial.println(who_am_i, HEX);
    return true;
  } else {
    Serial.print("[WARNING] WHO_AM_I=0x");
    Serial.print(who_am_i, HEX);
    Serial.print(" на адресе 0x");
    Serial.print(LIS3DSH_ADDR, HEX);
    Serial.println(" (ожидается 0x33)");
    return false;
  }
}

// Автоматическое определение адреса LIS3DSH / Automatic LIS3DSH address detection
bool lis3dsh_detect_address() {
  // Пробуем адрес 0x19 / Try address 0x19
  LIS3DSH_ADDR = 0x19;
  if (lis3dsh_check()) {
    return true;
  }

  // Пробуем адрес 0x18 / Try address 0x18
  LIS3DSH_ADDR = 0x18;
  if (lis3dsh_check()) {
    return true;
  }

  Serial.println("[ERROR] LIS3DSH не найден ни на адресе 0x18, ни на 0x19");
  return false;
}

// Инициализация LIS3DSH / LIS3DSH initialization
bool lis3dsh_init() {
  // Автоматически определяем адрес / Automatically detect address
  if (!lis3dsh_detect_address()) {
    Serial.println("[ERROR] LIS3DSH не найден");
    return false;
  }

  delay(10);

  // Настройка CTRL_REG1: включение всех осей, частота 100Hz / Configure CTRL_REG1: enable all axes, 100Hz frequency
  // 0x67 = 0110 0111 (XEN=1, YEN=1, ZEN=1, DR=100Hz)
  if (!lis3dsh_write(LIS3DSH_CTRL_REG1, 0x67)) {
    Serial.println("[ERROR] Не удалось записать CTRL_REG1");
    return false;
  }

  delay(10);

  // Настройка CTRL_REG4: ±2g, высокое разрешение / Configure CTRL_REG4: ±2g, high resolution
  // 0x20 = 0010 0000 (FS=00 для ±2g, HR=1)
  if (!lis3dsh_write(LIS3DSH_CTRL_REG4, 0x20)) {
    Serial.println("[ERROR] Не удалось записать CTRL_REG4");
    return false;
  }

  delay(10);

  Serial.println("[OK] LIS3DSH инициализирован");
  Serial.println("[INFO] Диапазон: ±2g, Частота: 100Hz");
  return true;
}

// Чтение данных акселерометра / Read accelerometer data
void lis3dsh_read_accel() {
  accel_x = lis3dsh_read16(LIS3DSH_OUT_X_L);
  accel_y = lis3dsh_read16(LIS3DSH_OUT_Y_L);
  accel_z = lis3dsh_read16(LIS3DSH_OUT_Z_L);

  // Преобразование в g (гравитации) / Convert to g (gravity)
  accel_x_g = accel_x * LIS3DSH_SENSITIVITY_2G / 1000.0f;
  accel_y_g = accel_y * LIS3DSH_SENSITIVITY_2G / 1000.0f;
  accel_z_g = accel_z * LIS3DSH_SENSITIVITY_2G / 1000.0f;
}

// Вычисление углов наклона в градусах / Calculate tilt angles in degrees
void calculate_angles() {
  // Pitch (тангаж) - наклон вперёд/назад (ось X) / Pitch - forward/backward tilt (X axis)
  pitch = atan2(-accel_x_g, sqrt(accel_y_g * accel_y_g + accel_z_g * accel_z_g)) * 180.0 / PI;

  // Roll (крен) - наклон влево/вправо (ось Y) / Roll - left/right tilt (Y axis)
  roll = atan2(accel_y_g, accel_z_g) * 180.0 / PI;
}

void setup() {
  Serial.begin(115200);
  while (!Serial); // Ждём подключения Serial Monitor / Wait for Serial Monitor connection

  Serial.println("\n=== LIS3DSH - Чтение углов наклона ===");
  Serial.print("SDA=GPIO"); Serial.print(SDA_PIN);
  Serial.print(", SCL=GPIO"); Serial.println(SCL_PIN);
  Serial.println("Поиск LIS3DSH на адресах 0x18 и 0x19...\n");

  // Инициализация I2C / I2C initialization
  Wire.begin(SDA_PIN, SCL_PIN);
  Wire.setClock(100000); // 100 кГц / 100 kHz

  delay(100);

  // Инициализация LIS3DSH (автоматически определяет адрес) / LIS3DSH initialization (automatically detects address)
  if (!lis3dsh_init()) {
    Serial.println("\n[ERROR] Не удалось инициализировать LIS3DSH");
    Serial.println("Проверьте подключение:");
    Serial.println("• VCC → 3.3V");
    Serial.println("• GND → GND");
    Serial.println("• SDA → GPIO4");
    Serial.println("• SCL → GPIO5");
    Serial.println("• SDO/SA0 → GND или VCC (3.3V) - ОБЯЗАТЕЛЬНО!");
    Serial.println("  (SDO/SA0 определяет I2C адрес: GND=0x18, VCC=0x19)");
    Serial.println("\n[ERROR] Failed to initialize LIS3DSH");
    Serial.println("Check connections:");
    Serial.println("• VCC → 3.3V");
    Serial.println("• GND → GND");
    Serial.println("• SDA → GPIO4");
    Serial.println("• SCL → GPIO5");
    Serial.println("• SDO/SA0 → GND or VCC (3.3V) - REQUIRED!");
    Serial.println("  (SDO/SA0 determines I2C address: GND=0x18, VCC=0x19)");
    while (true) { delay(1000); }
  }

  Serial.println("\n=== Начало чтения данных ===");
  Serial.println("Формат: Pitch (тангаж) | Roll (крен) | X | Y | Z");
  Serial.println();
}

void loop() {
  // Читаем данные акселерометра / Read accelerometer data
  lis3dsh_read_accel();

  // Вычисляем углы / Calculate angles
  calculate_angles();

  // Выводим результаты / Output results
  Serial.print("Pitch: ");
  Serial.print(pitch, 2);
  Serial.print("° | Roll: ");
  Serial.print(roll, 2);
  Serial.print("° | ");

  Serial.print("X=");
  Serial.print(accel_x_g, 3);
  Serial.print("g Y=");
  Serial.print(accel_y_g, 3);
  Serial.print("g Z=");
  Serial.print(accel_z_g, 3);
  Serial.println("g");

  delay(100); // Обновление каждые 100 мс (10 раз в секунду) / Update every 100 ms (10 times per second)
}
