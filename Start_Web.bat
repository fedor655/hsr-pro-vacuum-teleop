@echo off
chcp 65001 >nul
title Управление Пылесосом (Веб-интерфейс)
python "%~dp0web_app.py"
pause
