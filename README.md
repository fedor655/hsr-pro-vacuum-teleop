# 🧹 HSR Pro+ Vacuum Tuya Local Control & Teleoperation 🎮

> К сожалению, этого описания пока нет на русском. Его можно перевести самостоятельно, например встроенным переводчиком браузера.

Reverse-engineered local control software for the **HSR Pro+** Tuya-based robot vacuum cleaner. Operates completely in local Wi-Fi networks without Tuya cloud dependency.

---

## 🌟 Key Features

- **Local Control via Tuya v3.3 Protocol**: AES-128-ECB encrypted communication over TCP port 6668.
- **Physical Gamepad Controller (`Start_Joystick.bat`)**: Native Pygame driver for Xbox, PlayStation (DualShock/DualSense), and generic USB joysticks.
- **Native Keyboard Controller (`Start_Keyboard.bat`)**: Standalone Pygame WASD window controller (no browser needed).
- **Non-blocking Pulse Streaming (`nowait=True`)**: High-rate continuous 100ms pulse streaming for smooth motor movement.
- **Persistent Socket Management**: Built-in heartbeat daemon (Cmd 0x09) every 7 seconds to keep Tuya TCP session alive.

---

## 📁 Project Structure

```
├── Start_Joystick.bat        # 1-Click launcher for Gamepad / Joystick control
├── Start_Keyboard.bat        # 1-Click launcher for WASD Keyboard control
├── tuya_client.py            # Core Tuya v3.3 driver module
├── keyboard_ctrl.py          # Pygame WASD Keyboard controller
├── joystick_ctrl.py          # Pygame Gamepad controller
├── rpi/                      # Raspberry Pi deployment & NAT bridge scripts
└── reverse_tools/            # Reverse engineering & traffic analysis
```

---

## 🚀 Quick Start (Windows)

Double-click any of the 1-click launchers in the project root:
- **`Start_Joystick.bat`**: Drive using physical Gamepad / Joystick.
- **`Start_Keyboard.bat`**: Drive using WASD / Arrow keys in a native window.

---

## ⚖️ License
MIT License
