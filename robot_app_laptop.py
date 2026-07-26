#!/usr/bin/env python3
import sys
import json
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import tinytuya
import pygame

DEVICE_ID = "bfe1859c097535d453ylvw"
LOCAL_KEY = "8)/;M4R[u0Ch'/@7"
ROBOT_IP = "192.168.0.14" # Transparent gateway bridge to robot on port 6668
ROBOT_PORT = 6668
PORT = 8888

last_status = "Ready"
drive_active = False
drive_direction = "stop"
drive_thread = None
device_lock = threading.Lock()
device = None

def get_device():
    global device, last_status
    if device is None:
        try:
            d = tinytuya.Device(DEVICE_ID, ROBOT_IP, LOCAL_KEY)
            d.set_version(3.3)
            d.set_port(ROBOT_PORT)
            d.set_socketPersistent(True)
            d.set_socketNODELAY(True)
            d.set_socketTimeout(3)
            device = d
            last_status = "Connected to Robot"
            print("[+] Connected to Robot Vacuum directly!")
        except Exception as e:
            last_status = f"Conn error: {e}"
    return device

def continuous_drive_loop():
    global drive_active, drive_direction
    with device_lock:
        try:
            d = get_device()
            d.set_value(26, 0, nowait=True)
        except Exception:
            pass
    time.sleep(0.05)
    
    while drive_active and drive_direction != "stop":
        with device_lock:
            try:
                d = get_device()
                d.set_value(12, drive_direction, nowait=True)
            except Exception:
                pass
        time.sleep(0.1)
    
    with device_lock:
        try:
            d = get_device()
            d.set_value(12, "stop", nowait=True)
        except Exception:
            pass

def start_driving(direction):
    global drive_active, drive_direction, drive_thread
    if direction == "stop":
        drive_active = False
        drive_direction = "stop"
        with device_lock:
            try:
                d = get_device()
                d.set_value(12, "stop", nowait=True)
            except Exception:
                pass
    else:
        if drive_active and drive_direction == direction:
            return
        drive_direction = direction
        if not drive_active:
            drive_active = True
            drive_thread = threading.Thread(target=continuous_drive_loop, daemon=True)
            drive_thread.start()

HTML_PAGE = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Robot Control Center</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; }
        body {
            font-family: 'Outfit', sans-serif;
            background: #090d16; color: #f1f5f9;
            display: flex; flex-direction: column; align-items: center; justify-content: center;
            min-height: 100vh; padding: 20px;
        }
        .card {
            width: 100%; max-width: 380px;
            background: rgba(15, 23, 42, 0.85); backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 32px;
            padding: 28px 24px; box-shadow: 0 25px 60px rgba(0,0,0,0.6);
            text-align: center;
        }
        .title {
            font-size: 24px; font-weight: 700;
            background: linear-gradient(135deg, #38bdf8, #818cf8);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        }
        .status {
            display: inline-flex; align-items: center; gap: 8px;
            padding: 6px 14px; background: rgba(56, 189, 248, 0.1);
            border: 1px solid rgba(56, 189, 248, 0.2); border-radius: 20px;
            font-size: 12px; color: #38bdf8; margin-top: 8px; font-weight: 600;
        }
        .dot { width: 8px; height: 8px; background: #38bdf8; border-radius: 50%;
            box-shadow: 0 0 10px #38bdf8; animation: pulse 2s infinite; }
        @keyframes pulse { 0%,100% { opacity:1; } 50% { opacity:0.4; } }

        .dpad { display: grid; grid-template-columns: repeat(3,1fr); grid-gap: 14px;
            width: 240px; height: 240px; margin: 20px auto; }
        .btn {
            background: linear-gradient(145deg, #1e293b, #0f172a);
            border: 1px solid rgba(255,255,255,0.08); border-radius: 22px;
            color: #f8fafc; font-size: 30px;
            display: flex; align-items: center; justify-content: center;
            cursor: pointer; transition: all 0.12s ease;
            box-shadow: 0 8px 20px rgba(0,0,0,0.4); outline: none;
            touch-action: manipulation; -webkit-tap-highlight-color: transparent;
        }
        .btn:active, .btn.active {
            transform: scale(0.92);
            background: linear-gradient(135deg, #38bdf8, #818cf8);
            color: #0f172a; box-shadow: 0 0 30px rgba(56,189,248,0.6);
        }
        .btn-stop {
            background: linear-gradient(145deg, #991b1b, #450a0a);
            color: #fca5a5; font-size: 15px; font-weight: 700;
            border: 1px solid rgba(239,68,68,0.3);
        }
        .btn-stop:active, .btn-stop.active {
            background: #ef4444; color: #fff; box-shadow: 0 0 25px rgba(239,68,68,0.7);
        }

        .hint { font-size: 11px; color: #64748b; margin-top: 18px; line-height: 1.5; }
        kbd { background: #1e293b; padding: 2px 6px; border-radius: 4px; color: #94a3b8; border: 1px solid rgba(255,255,255,0.1); }
    </style>
</head>
<body>
    <div class="card">
        <div class="title">Robot Control Center</div>
        <div class="status"><div class="dot"></div><span id="st">Локальное управление</span></div>

        <div class="dpad">
            <div></div>
            <button class="btn" id="bw" onmousedown="touchDrive('forward')" onmouseup="touchDrive('stop')" ontouchstart="ev(event);touchDrive('forward')" ontouchend="ev(event);touchDrive('stop')">▲</button>
            <div></div>

            <button class="btn" id="ba" onmousedown="touchDrive('turn_left')" onmouseup="touchDrive('stop')" ontouchstart="ev(event);touchDrive('turn_left')" ontouchend="ev(event);touchDrive('stop')">◄</button>
            <button class="btn btn-stop" id="bs" onclick="resetAllKeysAndStop()">СТОП</button>
            <button class="btn" id="bd" onmousedown="touchDrive('turn_right')" onmouseup="touchDrive('stop')" ontouchstart="ev(event);touchDrive('turn_right')" ontouchend="ev(event);touchDrive('stop')">►</button>

            <div></div>
            <button class="btn" id="bb" onmousedown="touchDrive('backward')" onmouseup="touchDrive('stop')" ontouchstart="ev(event);touchDrive('backward')" ontouchend="ev(event);touchDrive('stop')">▼</button>
            <div></div>
        </div>

        <div class="hint">
            Клавиатура: <kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd><br>
            🎮 Физический геймпад: Управляйте напрямую с ноутбука!
        </div>
    </div>

<script>
function ev(e){ e.preventDefault(); }

let currentDir = 'stop';
function sendDrive(d) {
    if (d === currentDir) return;
    currentDir = d;
    fetch('/api/drive', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({dir: d})
    }).catch(() => {});
}

setInterval(() => {
    fetch('/api/status')
        .then(r => r.json())
        .then(d => { document.getElementById('st').innerText = d.status; })
        .catch(() => {});
}, 2000);

let activeKeys = new Set();
const keyMap = {
    'KeyW': { id: 'bw', dir: 'forward' },
    'KeyS': { id: 'bb', dir: 'backward' },
    'KeyA': { id: 'ba', dir: 'turn_left' },
    'KeyD': { id: 'bd', dir: 'turn_right' }
};

function updateKeyboardState() {
    Object.keys(keyMap).forEach(k => {
        const btn = document.getElementById(keyMap[k].id);
        if (activeKeys.has(k)) {
            btn.classList.add('active');
        } else {
            btn.classList.remove('active');
        }
    });

    if (activeKeys.has('KeyA')) {
        sendDrive('turn_left');
    } else if (activeKeys.has('KeyD')) {
        sendDrive('turn_right');
    } else if (activeKeys.has('KeyW')) {
        sendDrive('forward');
    } else if (activeKeys.has('KeyS')) {
        sendDrive('backward');
    } else {
        sendDrive('stop');
    }
}

function resetAllKeysAndStop() {
    activeKeys.clear();
    Object.keys(keyMap).forEach(k => {
        document.getElementById(keyMap[k].id).classList.remove('active');
    });
    sendDrive('stop');
}

function touchDrive(d) {
    if (d === 'stop') resetAllKeysAndStop();
    else sendDrive(d);
}

document.addEventListener('keydown', (e) => {
    if (keyMap[e.code]) {
        e.preventDefault();
        if (!activeKeys.has(e.code)) {
            activeKeys.add(e.code);
            updateKeyboardState();
        }
    }
});

document.addEventListener('keyup', (e) => {
    if (keyMap[e.code]) {
        e.preventDefault();
        activeKeys.delete(e.code);
        updateKeyboardState();
    }
});
</script>
</body>
</html>
"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args): pass

    def do_GET(self):
        if self.path in ('/', '/index.html'):
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode('utf-8'))
        elif self.path == '/api/status':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": last_status}).encode('utf-8'))
        else:
            self.send_error(404)

    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        body = json.loads(self.rfile.read(length).decode('utf-8'))

        if self.path == '/api/drive':
            direction = body.get('dir', 'stop')
            start_driving(direction)
            self._json_ok({"dir": direction})
        else:
            self.send_error(404)

    def _json_ok(self, data):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

def pygame_gamepad_loop():
    """ Native local Pygame Gamepad thread """
    pygame.init()
    pygame.joystick.init()
    print("[*] Pygame Gamepad thread started...")
    
    last_dir = "stop"
    DEADZONE = 0.25

    while True:
        try:
            if pygame.joystick.get_count() > 0:
                js = pygame.joystick.Joystick(0)
                if not js.get_init():
                    js.init()
                    print(f"🎮 [Геймпад обнаружен]: {js.get_name()}")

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
                    start_driving(cmd_dir)

            time.sleep(0.04)
        except Exception as e:
            time.sleep(1.0)

def main():
    get_device()
    
    # Start Pygame Gamepad thread
    gp_thread = threading.Thread(target=pygame_gamepad_loop, daemon=True)
    gp_thread.start()

    print(f"============================================================")
    print(f"🚀 ПРОЕКТ ЗАПУЩЕН ЛОКАЛЬНО НА НОУТБУКЕ!")
    print(f"🌐 Веб-интерфейс: http://localhost:8888")
    print(f"🎮 Управление геймпадом: Подключите джойстик в USB")
    print(f"============================================================")

    HTTPServer(('0.0.0.0', PORT), Handler).serve_forever()

if __name__ == '__main__':
    main()
