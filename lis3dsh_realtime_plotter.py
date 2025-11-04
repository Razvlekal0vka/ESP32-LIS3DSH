#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Программа для чтения данных LIS3DSH и отображения графиков в реальном времени
Использует pyqtgraph для быстрых real-time графиков

LIS3DSH data reading and real-time plotting program
Uses pyqtgraph for fast real-time graphs
"""

import serial
import serial.tools.list_ports
import sys
import time
import re
from collections import deque
from threading import Thread, Lock
import pyqtgraph as pg
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
import pyqtgraph.exporters

BAUDRATE = 115200
SERIAL_TIMEOUT = 1.0
MAX_POINTS = 300  # Количество точек для отображения (~30 секунд при 10 обновлений/сек) / Number of points to display (~30 seconds at 10 updates/sec)
WINDOW_SIZE = 30  # секунд / seconds

class SerialReader:
    def __init__(self, port=None):
        self.port = port
        self.serial_conn = None
        self.running = False
        self.lock = Lock()
        self.data_queue = deque(maxlen=MAX_POINTS)
        self.time_queue = deque(maxlen=MAX_POINTS)
        self.count = 0

    def find_port(self):
        """Автоматически находит COM порт с ESP32 / Automatically finds COM port with ESP32"""
        ports = serial.tools.list_ports.comports()
        esp32_ports = []

        for port in ports:
            if 'ESP32' in port.description or 'CH340' in port.description or \
                    'CP210' in port.description or 'USB Serial' in port.description or \
                    'USB JTAG' in port.description:
                esp32_ports.append(port.device)

        if esp32_ports:
            return esp32_ports[0]
        elif ports:
            return ports[0].device
        return None

    def parse_line(self, line):
        """Парсинг строки данных из Serial / Parsing data string from Serial"""
        # Формат: "Pitch: -13.38° | Roll: -2.73° | X=0.059g Y=-0.012g Z=0.246g"
        # Format: "Pitch: -13.38° | Roll: -2.73° | X=0.059g Y=-0.012g Z=0.246g"
        pattern = r'Pitch:\s*([-\d.]+)[°\s]*\|\s*Roll:\s*([-\d.]+)[°\s]*\|\s*X=([-\d.]+)g\s*Y=([-\d.]+)g\s*Z=([-\d.]+)g'
        match = re.search(pattern, line)

        if match:
            try:
                pitch = float(match.group(1))
                roll = float(match.group(2))
                x = float(match.group(3))
                y = float(match.group(4))
                z = float(match.group(5))
                return {'pitch': pitch, 'roll': roll, 'x': x, 'y': y, 'z': z}
            except (ValueError, IndexError):
                return None
        return None

    def connect(self):
        """Подключение к Serial порту / Connecting to Serial port"""
        if not self.port:
            self.port = self.find_port()

        if not self.port:
            print("Ошибка: COM порт не найден!")
            return False

        try:
            self.serial_conn = serial.Serial(
                self.port,
                BAUDRATE,
                timeout=SERIAL_TIMEOUT,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                bytesize=serial.EIGHTBITS
            )
            print(f"Подключено к {self.port} на скорости {BAUDRATE}")
            time.sleep(2)  # Даём время на инициализацию / Give time for initialization
            return True
        except Exception as e:
            print(f"Ошибка подключения к {self.port}: {e}")
            return False

    def read_serial(self):
        """Чтение данных из Serial порта (в отдельном потоке) / Reading data from Serial port (in separate thread)"""
        buffer = ""
        while self.running:
            if self.serial_conn and self.serial_conn.in_waiting > 0:
                try:
                    bytes_read = self.serial_conn.read(self.serial_conn.in_waiting)
                    buffer += bytes_read.decode('utf-8', errors='ignore')

                    # Обрабатываем все полные строки в буфере / Process all complete lines in buffer
                    while '\n' in buffer:
                        line, buffer = buffer.split('\n', 1)
                        line = line.strip()

                        if line:
                            self.count += 1
                            if self.count <= 10 or self.count % 50 == 0:
                                print(f"[{self.count}] {line}")

                            data = self.parse_line(line)
                            if data:
                                with self.lock:
                                    current_time = time.time()
                                    self.time_queue.append(current_time)
                                    self.data_queue.append(data)
                except Exception as e:
                    print(f"Ошибка чтения: {e}")
            time.sleep(0.01)

    def start(self):
        """Запуск чтения Serial / Start Serial reading"""
        if not self.connect():
            return False

        self.running = True
        thread = Thread(target=self.read_serial, daemon=True)
        thread.start()
        return True

    def stop(self):
        """Остановка чтения / Stop reading"""
        self.running = False
        if self.serial_conn:
            self.serial_conn.close()

    def get_data(self, param='pitch'):
        """Получение данных для указанного параметра (потокобезопасно) / Get data for specified parameter (thread-safe)"""
        with self.lock:
            times = list(self.time_queue)
            data = list(self.data_queue)

        if times and data:
            current_time = time.time()
            filtered_times = []
            filtered_values = []

            for t, d in zip(times, data):
                if current_time - t <= WINDOW_SIZE:
                    # Относительное время в секундах / Relative time in seconds
                    relative_time = t - times[0]
                    filtered_times.append(relative_time)
                    filtered_values.append(d.get(param, 0))

            return filtered_times, filtered_values
        return [], []


class MainWindow(pg.GraphicsLayoutWidget):
    def __init__(self, serial_reader):
        super().__init__()
        self.setWindowTitle('LIS3DSH Real-time Plotter - 5 графиков')
        self.serial_reader = serial_reader

        # Настройки графиков / Graph settings
        self.graphs_config = [
            {'param': 'pitch', 'title': 'Pitch (тангаж)', 'unit': '°', 'color': 'b', 'range': (-90, 90)},
            {'param': 'roll', 'title': 'Roll (крен)', 'unit': '°', 'color': 'r', 'range': (-90, 90)},
            {'param': 'x', 'title': 'X (ускорение)', 'unit': 'g', 'color': 'g', 'range': (-2, 2)},
            {'param': 'y', 'title': 'Y (ускорение)', 'unit': 'g', 'color': 'orange', 'range': (-2, 2)},
            {'param': 'z', 'title': 'Z (ускорение)', 'unit': 'g', 'color': 'purple', 'range': (-2, 2)},
        ]

        # Создаём графики / Create graphs
        self.plots = []
        self.curves = []

        for i, config in enumerate(self.graphs_config):
            # Создаём график / Create plot
            plot = self.addPlot(row=i, col=0, title=config['title'])
            plot.setLabel('left', config['title'], units=config['unit'])
            plot.setLabel('bottom', 'Время', units='сек')
            plot.showGrid(x=True, y=True, alpha=0.3)
            plot.setYRange(config['range'][0], config['range'][1])

            # Линия графика / Plot curve
            curve = plot.plot(pen=config['color'], width=2)

            self.plots.append(plot)
            self.curves.append(curve)

        # Таймер для обновления графиков / Timer for updating graphs
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_plots)
        self.timer.start(50)  # Обновление каждые 50 мс (~20 fps) / Update every 50 ms (~20 fps)

    def update_plots(self):
        """Обновление всех графиков / Update all graphs"""
        for i, config in enumerate(self.graphs_config):
            times, values = self.serial_reader.get_data(config['param'])

            if times and values:
                self.curves[i].setData(times, values)

                # Обновляем масштаб по X для скользящего окна / Update X scale for sliding window
                if times:
                    current_time = times[-1]
                    self.plots[i].setXRange(max(0, current_time - WINDOW_SIZE), current_time + 1)
            else:
                # Если нет данных, показываем пустой график / If no data, show empty graph
                self.curves[i].setData([], [])


def main():
    """Главная функция / Main function"""
    print("Поиск COM порта...")

    # Проверяем, указан ли порт в аргументах / Check if port is specified in arguments
    if len(sys.argv) > 1:
        port = sys.argv[1]
        print(f"Используется указанный порт: {port}")
    else:
        port = None
        print("Автоматический поиск порта...")

    # Создаём читатель Serial / Create Serial reader
    serial_reader = SerialReader(port=port)

    # Подключаемся к Serial / Connect to Serial
    if not serial_reader.start():
        print("\nОшибка: не удалось подключиться к Serial порту")
        print("\nВозможные причины:")
        print("• ESP32 не подключен")
        print("• Неправильный COM порт")
        print("• Порт занят другой программой (например, Serial Monitor)")
        print("\nПопробуйте указать порт вручную:")
        print(f"  python3 {sys.argv[0]} /dev/cu.usbmodem1101")
        sys.exit(1)

    # Создаём приложение Qt / Create Qt application
    app = QApplication(sys.argv)

    # Создаём главное окно с графиками / Create main window with graphs
    window = MainWindow(serial_reader)
    window.resize(1000, 900)  # Больше размер для 5 графиков / Larger size for 5 graphs
    window.show()

    print("\n=== LIS3DSH Real-time Plotter ===")
    print("5 графиков обновляются в реальном времени:")
    print("  • Pitch (тангаж) - наклон вперёд/назад")
    print("  • Roll (крен) - наклон влево/вправо")
    print("  • X, Y, Z - ускорения по осям")
    print("Закройте окно для выхода\n")

    try:
        # Запускаем цикл событий Qt / Start Qt event loop
        sys.exit(app.exec())
    except KeyboardInterrupt:
        print("\n\nОстановка...")
    finally:
        serial_reader.stop()
        stats = serial_reader.count
        print(f"\nСоединение закрыто")
        print(f"Всего прочитано строк: {stats}")


if __name__ == '__main__':
    main()