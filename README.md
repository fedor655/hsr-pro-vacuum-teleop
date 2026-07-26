# 🧹 HSR Pro+ Vacuum Tuya Local Control & Teleoperation 🎮

Reverse-engineered local control software for the **HSR Pro+** Tuya-based robot vacuum cleaner. Operates completely in local Wi-Fi networks without Tuya cloud dependency.

---

## 🌟 Key Features

- **Local Control via Tuya v3.3 Protocol**: AES-128-ECB encrypted communication over TCP port 6668.
- **Physical Gamepad Controller (`Start_Joystick.bat`)**: Native Pygame driver for Xbox, PlayStation (DualShock/DualSense), and generic USB joysticks.
- **Native Keyboard Controller (`Start_Keyboard.bat`)**: Standalone Pygame WASD window controller (no browser needed).
- **Web UI Server (`Start_Web.bat`)**: Browser D-Pad UI (`http://localhost:8888`).
- **Non-blocking Pulse Streaming (`nowait=True`)**: High-rate continuous 100ms pulse streaming for smooth motor movement.
- **Persistent Socket Management**: Built-in heartbeat daemon (Cmd 0x09) every 7 seconds to keep Tuya TCP session alive.

---

## 📁 Project Structure

```
├── Start_Joystick.bat        # 1-Click launcher for Joystick control
├── Start_Keyboard.bat        # 1-Click launcher for WASD Keyboard control
├── Start_Web.bat             # 1-Click launcher for Web UI control
├── tuya_client.py            # Core Tuya v3.3 driver module
├── keyboard_ctrl.py          # Pygame WASD Keyboard controller
├── joystick_ctrl.py          # Pygame Gamepad controller
├── web_app.py                # Web Joystick server (http://localhost:8888)
├── rpi/                      # Raspberry Pi deployment & NAT bridge scripts
│   ├── install_tinytuya.py
│   ├── setup_rpi_port_forward.py
│   └── upload_and_run_web.py
└── reverse_tools/            # Reverse engineering & traffic analysis
    ├── robot_traffic.pcap    # Captured SmartLife traffic
    ├── decrypt_captured.py   # AES decrypter
    ├── dump_robot_status.py  # Data Points parser
    └── inspect_full_traffic.py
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

Double-click any of the 1-click launchers in the project root:
- **`Start_Joystick.bat`**: Drive using physical Gamepad / Joystick.
- **`Start_Keyboard.bat`**: Drive using WASD / Arrow keys in a native window.
- **`Start_Web.bat`**: Open `http://localhost:8888` in browser.

---

## ⚖️ License
MIT License
