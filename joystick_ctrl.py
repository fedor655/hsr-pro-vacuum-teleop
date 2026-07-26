#!/usr/bin/env python3
import pygame
import sys
import time
from tuya_client import RobotVacuumClient

print("==================================================")
print("🎮 ИНИЦИАЛИЗАЦИЯ УПРАВЛЕНИЯ ГЕЙМПАДОМ (PYGAME)")
print("==================================================")

robot = RobotVacuumClient()
robot.connect()

pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:
    print("❌ Геймпад / Джойстик не найден!")
    print("Подключите геймпад к ноутбуку и перезапустите скрипт.")
    time.sleep(3)
    sys.exit(1)

js = pygame.joystick.Joystick(0)
js.init()

print(f"🎮 Подключен геймпад: {js.get_name()}")
print(f"📊 Найдено осей: {js.get_numaxes()}, кнопок: {js.get_numbuttons()}, hat-переключателей: {js.get_numhats()}\n")

screen = pygame.display.set_mode((480, 280))
pygame.display.set_caption("HSR Pro+ Gamepad Controller")

font_title = pygame.font.SysFont("outfit", 26, bold=True)
font_sub = pygame.font.SysFont("outfit", 16)
font_status = pygame.font.SysFont("consolas", 22, bold=True)

clock = pygame.time.Clock()
last_dir = "stop"
DEADZONE = 0.25

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    pygame.event.pump()
    n_axes = js.get_numaxes()
    ax0 = js.get_axis(0) if n_axes > 0 else 0
    ax1 = js.get_axis(1) if n_axes > 1 else 0
    ax2 = js.get_axis(2) if n_axes > 2 else 0

    l2_raw = js.get_axis(4) if n_axes > 4 else -1.0
    r2_raw = js.get_axis(5) if n_axes > 5 else -1.0
    r2_pressed = (r2_raw > -0.5)
    l2_pressed = (l2_raw > -0.5)

    hat_x, hat_y = (0, 0)
    if js.get_numhats() > 0:
        hat_x, hat_y = js.get_hat(0)

    cmd_dir = "stop"
    if hat_x == -1 or ax0 < -DEADZONE or ax2 < -DEADZONE:
        cmd_dir = "turn_left"
    elif hat_x == 1 or ax0 > DEADZONE or ax2 > DEADZONE:
        cmd_dir = "turn_right"
    elif r2_pressed or hat_y == 1 or ax1 < -DEADZONE:
        cmd_dir = "forward"
    elif l2_pressed or hat_y == -1 or ax1 > DEADZONE:
        cmd_dir = "backward"

    if cmd_dir != last_dir:
        last_dir = cmd_dir
        robot.send_dir(cmd_dir)

    # Render UI
    screen.fill((11, 15, 25))
    title_text = font_title.render("HSR Pro+ Gamepad Teleop", True, (56, 189, 248))
    sub_text = font_sub.render(f"Джойстик: {js.get_name()[:26]}", True, (148, 163, 184))
    dir_text = font_status.render(f"СТАТУС: {cmd_dir.upper()}", True, (52, 211, 153) if cmd_dir != "stop" else (239, 68, 68))
    
    screen.blit(title_text, (20, 20))
    screen.blit(sub_text, (20, 55))
    screen.blit(dir_text, (20, 120))

    pygame.display.flip()
    clock.tick(30)

robot.send_dir("stop")
pygame.quit()
sys.exit()
