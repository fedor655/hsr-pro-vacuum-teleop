#!/usr/bin/env python3
import pygame
import urllib.request
import json
import sys
import time

API_URL = "http://192.168.0.14:8888/api/drive"
STICK_DEADZONE = 0.20

pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:
    print("❌ Геймпад / Джойстик не найден!")
    print("Подключите геймпад к ноутбуку и перезапустите скрипт.")
    time.sleep(3)
    sys.exit(1)

joystick = pygame.joystick.Joystick(0)
joystick.init()

print(f"==================================================")
print(f"🎮 ПОДКЛЮЧЕН ГЕЙМПАД: {joystick.get_name()}")
print(f"📊 Осей: {joystick.get_numaxes()} | Кнопок: {joystick.get_numbuttons()} | Хэтов: {joystick.get_numhats()}")
print(f"==================================================")
print("🚗 УПРАВЛЕНИЕ РОБОТОМ:")
print("   - R2 (Триггер) или СТИК ВВЕРХ или D-PAD ▲ -> Вперёд")
print("   - L2 (Триггер) или СТИК НАЗАД или D-PAD ▼ -> Назад")
print("   - СТИК ВЛЕВО или D-PAD ◄ -> Поворот влево")
print("   - СТИК ВПРАВО или D-PAD ► -> Поворот вправо")
print("   - Нажмите Ctrl+C для выхода\n")

last_direction = "stop"

def send_drive(direction):
    global last_direction
    if direction == last_direction:
        return
    last_direction = direction
    try:
        data = json.dumps({"dir": direction}).encode('utf-8')
        req = urllib.request.Request(API_URL, data=data, headers={'Content-Type': 'application/json'})
        urllib.request.urlopen(req, timeout=0.5)
        print(f"\r[►] Команда: {direction.upper():<12}", end='', flush=True)
    except Exception as e:
        print(f"\r[!] Ошибка отправки: {e:<20}", end='', flush=True)

clock = pygame.time.Clock()

try:
    while True:
        pygame.event.pump()
        
        dir_cmd = "stop"
        
        # 1. Чтение осей стиков
        num_axes = joystick.get_numaxes()
        axis_x = joystick.get_axis(0) if num_axes > 0 else 0
        axis_y = joystick.get_axis(1) if num_axes > 1 else 0
        axis_rx = joystick.get_axis(2) if num_axes > 2 else 0
        
        # Триггеры L2 (4) / R2 (5)
        l2_raw = joystick.get_axis(4) if num_axes > 4 else -1.0
        r2_raw = joystick.get_axis(5) if num_axes > 5 else -1.0
        r2_pressed = (r2_raw > -0.5)
        l2_pressed = (l2_raw > -0.5)

        # 2. Чтение D-Pad (Hat)
        hat_x, hat_y = (0, 0)
        if joystick.get_numhats() > 0:
            hat_x, hat_y = joystick.get_hat(0)

        # 3. Логика определения направления (Приоритет: Повороты -> Движение)
        if hat_x == -1 or axis_x < -STICK_DEADZONE or axis_rx < -STICK_DEADZONE:
            dir_cmd = "turn_left"
        elif hat_x == 1 or axis_x > STICK_DEADZONE or axis_rx > STICK_DEADZONE:
            dir_cmd = "turn_right"
        elif r2_pressed or hat_y == 1 or axis_y < -STICK_DEADZONE:
            dir_cmd = "forward"
        elif l2_pressed or hat_y == -1 or axis_y > STICK_DEADZONE:
            dir_cmd = "backward"

        send_drive(dir_cmd)
        clock.tick(30) # 30 Гц чтение джойстика

except KeyboardInterrupt:
    print("\n🛑 Выход...")
    send_drive("stop")

finally:
    pygame.quit()
