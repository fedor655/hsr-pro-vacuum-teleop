# 🧹 HSR Pro+ Vacuum Tuya Local Control & Reverse Engineering 🎮

Reverse-engineered local control and teleoperation software for the **HSR Pro+** Tuya-based robot vacuum cleaner. Operates completely in local Wi-Fi networks without Tuya cloud dependency.

---

## 🌟 Key Features

- **Local Control via Tuya v3.3 Protocol**: AES-128-ECB encrypted communication directly over TCP port 6668.
- **Physical Gamepad Teleoperation**: Native Pygame driver for Xbox, PlayStation (DualShock/DualSense), and generic USB joysticks.
- **Modern Web Control UI**: Responsive browser D-Pad controller (`http://localhost:8888`) with smooth keyboard combination stack (`W`/`A`/`S`/`D`).
- **Non-blocking Pulse Streaming (`nowait=True`)**: High-rate continuous 100ms pulse streaming for smooth motor movement.
- **Persistent Socket Management**: Built-in heartbeat daemon (Cmd 0x09) every 7 seconds to keep Tuya TCP session alive.

---

## 🏗️ Project Structure

```
├── robot_app_laptop.py       # Main local app (Web Server + Pygame Gamepad Driver + Tuya Engine)
├── joystick_robot_ctrl.py    # Standalone Pygame joystick driver for terminal
├── web_joystick.py           # Web UI server for Raspberry Pi or local deployment
├── Старт_Проекта.bat         # 1-Click Windows batch launcher
├── robot_traffic.pcap        # Captured network traffic from SmartLife phone app
├── decrypt_captured.py       # PCAP traffic decrypter tool
├── dump_robot_status.py      # Robot Data Points (DP) status parser tool
├── test_robot_direct_drive.py# Direct command testing script
└── README.md
```

---

## 🔍 Data Points (DPs) Reference

| DP | Type | Value | Function |
|---|---|---|---|
| **26** | Integer | `0` | Enable Manual Drive Mode |
| **12** | String | `"forward"`, `"backward"`, `"turn_left"`, `"turn_right"`, `"stop"` | Direction control |
| **1** | Boolean | `true` / `false` | Power / Clean mode |
| **11** | Boolean | `true` | Beep sound (Find Robot) |

---

## 🚀 Quick Start (Windows)

1. Connect laptop and robot to the local Wi-Fi network.
2. Double click **`Старт_Проекта.bat`** or run:
   ```bash
   python robot_app_laptop.py
   ```
3. Open **`http://localhost:8888`** in your browser, or plug in a USB Gamepad to start driving!

---

## ⚖️ License
MIT License
