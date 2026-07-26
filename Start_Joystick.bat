@echo off
chcp 65001 >nul
title Управление Пылесосом (Джойстик)
python "%~dp0joystick_ctrl.py"
pause
