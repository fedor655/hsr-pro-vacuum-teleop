#!/usr/bin/env python3
import pygame
import sys
import time
from tuya_client import RobotVacuumClient

print("==================================================")
print("⌨️ ИНИЦИАЛИЗАЦИЯ КЛАВИАТУРНОГО УПРАВЛЕНИЯ (WASD)")
print("==================================================")

robot = RobotVacuumClient()
robot.connect()

pygame.init()
screen = pygame.display.set_mode((450, 300))
pygame.display.set_caption("HSR Pro+ Keyboard Controller")

font_title = pygame.font.SysFont("outfit", 28, bold=True)
font_sub = pygame.font.SysFont("outfit", 18)
font_status = pygame.font.SysFont("consolas", 22, bold=True)

clock = pygame.time.Clock()
active_keys = set()
last_dir = "stop"

def get_current_dir():
    if pygame.K_a in active_keys or pygame.K_LEFT in active_keys:
        return "turn_left"
    elif pygame.K_d in active_keys or pygame.K_RIGHT in active_keys:
        return "turn_right"
    elif pygame.K_w in active_keys or pygame.K_UP in active_keys:
        return "forward"
    elif pygame.K_s in active_keys or pygame.K_DOWN in active_keys:
        return "backward"
    return "stop"

print("\n🚗 УПРАВЛЕНИЕ:")
print("   W / ↑  — Вперёд")
print("   S / ↓  — Назад")
print("   A / ←  — Поворот влево")
print("   D / →  — Поворот вправо")
print("   Закройте окно для выхода\n")

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d, pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                active_keys.add(event.key)
        elif event.type == pygame.KEYUP:
            if event.key in (pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d, pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                active_keys.discard(event.key)

    current_dir = get_current_dir()
    if current_dir != last_dir:
        last_dir = current_dir
        robot.send_dir(current_dir)

    # Render UI
    screen.fill((11, 15, 25))
    
    title_text = font_title.render("HSR Pro+ Keyboard Teleop", True, (56, 189, 248))
    sub_text = font_sub.render("Управляйте клавишами WASD или Стрелками", True, (148, 163, 184))
    dir_text = font_status.render(f"СТАТУС: {current_dir.upper()}", True, (52, 211, 153) if current_dir != "stop" else (239, 68, 68))
    
    screen.blit(title_text, (20, 20))
    screen.blit(sub_text, (20, 60))
    screen.blit(dir_text, (20, 130))

    # Render Visual Key Indicators
    def draw_key_box(text, x, y, is_active):
        color = (56, 189, 248) if is_active else (30, 41, 59)
        txt_color = (15, 23, 42) if is_active else (226, 232, 240)
        pygame.draw.rect(screen, color, (x, y, 45, 45), border_radius=10)
        lbl = font_sub.render(text, True, txt_color)
        screen.blit(lbl, (x + 14, y + 12))

    w_act = pygame.K_w in active_keys or pygame.K_UP in active_keys
    s_act = pygame.K_s in active_keys or pygame.K_DOWN in active_keys
    a_act = pygame.K_a in active_keys or pygame.K_LEFT in active_keys
    d_act = pygame.K_d in active_keys or pygame.K_RIGHT in active_keys

    draw_key_box("W", 340, 170, w_act)
    draw_key_box("A", 290, 220, a_act)
    draw_key_box("S", 340, 220, s_act)
    draw_key_box("D", 390, 220, d_act)

    pygame.display.flip()
    clock.tick(30)

robot.send_dir("stop")
pygame.quit()
sys.exit()
