@echo off
chcp 65001 >nul
title Управление Пылесосом (Клавиатура WASD)
python "%~dp0keyboard_ctrl.py"
pause
