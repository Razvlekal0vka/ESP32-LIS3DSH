# Changelog / История изменений

All notable changes to this project will be documented in this file.

Все значительные изменения в этом проекте будут задокументированы в этом файле.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Формат основан на [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
и этот проект следует [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] - 2024-11-04

### Added / Добавлено
- Initial release / Первый релиз
- Arduino sketch for ESP32 with LIS3DSH sensor / Arduino скетч для ESP32 с датчиком LIS3DSH
- Python real-time plotting script using PyQtGraph / Python скрипт для визуализации в реальном времени с PyQtGraph
- Automatic port detection / Автоматическое определение порта
- 5 real-time graphs: Pitch, Roll, X, Y, Z accelerations / 5 графиков в реальном времени: Pitch, Roll, X, Y, Z ускорения
- Bilingual comments (Russian/English) / Двуязычные комментарии (русский/английский)
- Comprehensive README / Подробный README
- .gitignore for Python and Arduino / .gitignore для Python и Arduino
- requirements.txt for Python dependencies / requirements.txt для Python зависимостей

### Features / Функции
- I2C communication with LIS3DSH accelerometer / I2C связь с акселерометром LIS3DSH
- Real-time data visualization / Визуализация данных в реальном времени
- Automatic sensor address detection (0x18/0x19) / Автоматическое определение адреса датчика (0x18/0x19)
- Tilt angle calculation (Pitch and Roll) / Вычисление углов наклона (Pitch и Roll)
- Configurable update rates / Настраиваемые частоты обновления

---

[1.0.0]: https://github.com/yourusername/ESP32-LIS3DSH/releases/tag/v1.0.0
