# ESP32-LIS3DSH / ESP32-LIS3DSH

Проект для чтения данных с акселерометра LIS3DSH через ESP32 с визуализацией в реальном времени.

Project for reading data from LIS3DSH accelerometer via ESP32 with real-time visualization.

---

## 📋 Описание / Description

### Русский

Проект состоит из двух частей:
- **Arduino скетч** для ESP32, который читает данные с акселерометра LIS3DSH через I2C
- **Python скрипт** для визуализации данных в реальном времени с помощью PyQtGraph

Акселерометр LIS3DSH измеряет ускорения по осям X, Y, Z и вычисляет углы наклона (Pitch и Roll). Данные передаются через Serial порт и отображаются на 5 графиках в реальном времени.

### English

The project consists of two parts:
- **Arduino sketch** for ESP32 that reads data from LIS3DSH accelerometer via I2C
- **Python script** for real-time data visualization using PyQtGraph

The LIS3DSH accelerometer measures accelerations along X, Y, Z axes and calculates tilt angles (Pitch and Roll). Data is transmitted via Serial port and displayed on 5 real-time graphs.

---

## 🔧 Требования / Requirements

### Для ESP32 (Arduino) / For ESP32 (Arduino)

- ESP32 плата (протестировано на ESP32-C3 SuperMini)
- Датчик LIS3DSH
- Arduino IDE с поддержкой ESP32
- Библиотеки: `Wire.h` (встроена)

### Для Python скрипта / For Python Script

- Python 3.7+
- Зависимости:
  - `pyserial`
  - `pyqtgraph`
  - `PyQt6`

---

## 📦 Установка / Installation

### 1. Установка зависимостей Python / Installing Python Dependencies

```bash
pip install pyserial pyqtgraph PyQt6
```

### 2. Загрузка скетча на ESP32 / Uploading Sketch to ESP32

1. Откройте `LIS3DSH_WITH_ESP32/LIS3DSH_WITH_ESP32.ino` в Arduino IDE
2. Выберите правильную плату ESP32 в меню "Инструменты" → "Плата"
3. Выберите правильный COM порт
4. Загрузите скетч на ESP32

1. Open `LIS3DSH_WITH_ESP32/LIS3DSH_WITH_ESP32.ino` in Arduino IDE
2. Select correct ESP32 board in "Tools" → "Board"
3. Select correct COM port
4. Upload sketch to ESP32

---

## 🔌 Подключение / Wiring

### ESP32-C3 SuperMini (по умолчанию) / ESP32-C3 SuperMini (default)

```
LIS3DSH    →    ESP32
VCC        →    3.3V
GND        →    GND
SDA        →    GPIO4
SCL        →    GPIO5
SDO/SA0    →    GND или VCC (3.3V)
```

**⚠️ ВАЖНО / IMPORTANT:** 
- **Нога SDO/SA0 ДОЛЖНА быть подключена к GND или VCC (3.3V)!** Без этого подключения датчик может не определяться и не работать.
- Нога SDO/SA0 определяет I2C адрес датчика:
  - **SDO/SA0 → GND**: адрес 0x18
  - **SDO/SA0 → VCC (3.3V)**: адрес 0x19
- Если SDO/SA0 не подключена, датчик может быть недоступен по I2C шине.

**⚠️ IMPORTANT:**
- **SDO/SA0 pin MUST be connected to GND or VCC (3.3V)!** Without this connection, the sensor may not be detected and may not work.
- SDO/SA0 pin determines the I2C address of the sensor:
  - **SDO/SA0 → GND**: address 0x18
  - **SDO/SA0 → VCC (3.3V)**: address 0x19
- If SDO/SA0 is not connected, the sensor may be unavailable on the I2C bus.

**Примечание:** Для других плат ESP32 измените `SDA_PIN` и `SCL_PIN` в скетче.

**Note:** For other ESP32 boards, change `SDA_PIN` and `SCL_PIN` in the sketch.

---

## 🚀 Использование / Usage

### 1. Запуск Python скрипта / Running Python Script

Автоматический поиск порта / Automatic port detection:
```bash
python3 lis3dsh_realtime_plotter.py
```

Указание порта вручную / Manual port specification:
```bash
# Linux/Mac
python3 lis3dsh_realtime_plotter.py /dev/ttyUSB0

# Windows
python3 lis3dsh_realtime_plotter.py COM3
```

### 2. Что отображается / What is Displayed

Скрипт показывает 5 графиков в реальном времени / Script displays 5 real-time graphs:

1. **Pitch (тангаж)** - наклон вперёд/назад (от -90° до +90°)
2. **Roll (крен)** - наклон влево/вправо (от -90° до +90°)
3. **X (ускорение)** - ускорение по оси X (в единицах g)
4. **Y (ускорение)** - ускорение по оси Y (в единицах g)
5. **Z (ускорение)** - ускорение по оси Z (в единицах g)

1. **Pitch** - forward/backward tilt (from -90° to +90°)
2. **Roll** - left/right tilt (from -90° to +90°)
3. **X (acceleration)** - acceleration along X axis (in g units)
4. **Y (acceleration)** - acceleration along Y axis (in g units)
5. **Z (acceleration)** - acceleration along Z axis (in g units)

Графики обновляются каждые 50 мс (~20 FPS) и показывают последние 30 секунд данных.

Graphs update every 50 ms (~20 FPS) and show the last 30 seconds of data.

---

## ⚙️ Настройки / Configuration

### Arduino скетч / Arduino Sketch

- **Скорость Serial:** 115200 бод / **Serial speed:** 115200 baud
- **Частота чтения:** 10 обновлений в секунду (100 мс) / **Reading frequency:** 10 updates per second (100 ms)
- **Диапазон акселерометра:** ±2g / **Accelerometer range:** ±2g
- **Частота датчика:** 100 Hz / **Sensor frequency:** 100 Hz

### Python скрипт / Python Script

- **Размер окна:** 30 секунд / **Window size:** 30 seconds
- **Максимум точек:** 300 (≈30 секунд при 10 обновлений/сек) / **Max points:** 300 (≈30 seconds at 10 updates/sec)
- **Частота обновления графиков:** 50 мс (~20 FPS) / **Graph update frequency:** 50 ms (~20 FPS)

---

## 🐛 Устранение неполадок / Troubleshooting

### Проблема: Не удаётся подключиться к Serial порту / Issue: Cannot connect to Serial port

**Русский:**
- Убедитесь, что ESP32 подключен к компьютеру
- Проверьте, что порт не занят другой программой (например, Serial Monitor в Arduino IDE)
- Попробуйте указать порт вручную при запуске скрипта

**English:**
- Make sure ESP32 is connected to the computer
- Check that the port is not busy with another program (e.g., Serial Monitor in Arduino IDE)
- Try specifying the port manually when running the script

### Проблема: LIS3DSH не найден / Issue: LIS3DSH not found

**Русский:**
- **⚠️ КРИТИЧНО: Проверьте, что нога SDO/SA0 подключена к GND или VCC (3.3V)!** Без этого подключения датчик не будет работать и не определится по I2C.
- Проверьте подключение проводов (VCC, GND, SDA, SCL, SDO/SA0)
- Убедитесь, что используется правильное напряжение (3.3V, не 5V)
- Проверьте, что SDA и SCL подключены к правильным GPIO пинам
- Попробуйте добавить подтягивающие резисторы 4.7 кОм к SDA и SCL
- Если SDO/SA0 подключена к GND, датчик будет на адресе 0x18; если к VCC - на адресе 0x19

**English:**
- **⚠️ CRITICAL: Make sure the SDO/SA0 pin is connected to GND or VCC (3.3V)!** Without this connection, the sensor will not work and will not be detected via I2C.
- Check wire connections (VCC, GND, SDA, SCL, SDO/SA0)
- Make sure correct voltage is used (3.3V, not 5V)
- Verify that SDA and SCL are connected to correct GPIO pins
- Try adding 4.7 kΩ pull-up resistors to SDA and SCL
- If SDO/SA0 is connected to GND, the sensor will be at address 0x18; if to VCC - at address 0x19

### Проблема: Графики не обновляются / Issue: Graphs not updating

**Русский:**
- Проверьте, что Arduino скетч работает и отправляет данные в Serial
- Откройте Serial Monitor в Arduino IDE и убедитесь, что данные приходят
- Проверьте скорость передачи данных (должна быть 115200 бод)

**English:**
- Check that Arduino sketch is running and sending data to Serial
- Open Serial Monitor in Arduino IDE and verify data is coming through
- Check baud rate (should be 115200)

---

## 📁 Структура проекта / Project Structure

```
ESP32-LIS3DSH/
├── LIS3DSH_WITH_ESP32/
│   └── LIS3DSH_WITH_ESP32.ino  # Arduino sketch для ESP32
├── lis3dsh_realtime_plotter.py  # Python скрипт для визуализации
└── README.md                     # Этот файл
```

---

## 🏷️ Версионирование / Versioning

Проект использует [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`

The project uses [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`

**Текущая версия / Current version:** `1.0.0` (см. файл `VERSION` / see `VERSION` file)

### Создание тегов / Creating Tags

Для создания нового тега версии используйте:

To create a new version tag, use:

```bash
# Аннотированный тег (рекомендуется) / Annotated tag (recommended)
git tag -a v1.0.0 -m "Release version 1.0.0: Initial release"

# Или простая версия / Or simple version
git tag v1.0.0
```

### Отправка тегов в репозиторий / Pushing Tags to Repository

```bash
# Отправить один тег / Push single tag
git push origin v1.0.0

# Отправить все теги / Push all tags
git push origin --tags
```

### Просмотр тегов / Viewing Tags

```bash
# Список всех тегов / List all tags
git tag

# Просмотр информации о теге / View tag information
git show v1.0.0
```

### История версий / Version History

См. файл `CHANGELOG.md` для подробной истории изменений.

See `CHANGELOG.md` file for detailed change history.

---

## 📝 Лицензия / License

Этот проект распространяется под лицензией MIT. Подробности см. в файле [LICENSE](LICENSE).

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

## 👤 Автор / Author

Проект для работы с акселерометром LIS3DSH и ESP32.

Project for working with LIS3DSH accelerometer and ESP32.
