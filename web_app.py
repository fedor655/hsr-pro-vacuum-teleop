#!/usr/bin/env python3
import sys
import json
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import tinytuya

DEVICE_ID = "bfe1859c097535d453ylvw"
LOCAL_KEY = "8)/;M4R[u0Ch'/@7"
ROBOT_IP = "192.168.50.100"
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
        d = tinytuya.Device(DEVICE_ID, ROBOT_IP, LOCAL_KEY)
        d.set_version(3.3)
        d.set_socketPersistent(True)
        d.set_socketNODELAY(True)
        d.set_socketTimeout(3)
        device = d
        last_status = "Connected"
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
    <title>HSR Pro+ Steering & Gamepad</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; }
        body {
            font-family: 'Outfit', sans-serif;
            background: #090d16;
            color: #f1f5f9;
            display: flex; flex-direction: column; align-items: center; justify-content: center;
            min-height: 100vh; padding: 20px;
        }
        .card {
            width: 100%; max-width: 380px;
            background: rgba(15, 23, 42, 0.85); backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 32px;
            padding: 26px 22px; box-shadow: 0 25px 60px rgba(0,0,0,0.6);
            text-align: center;
        }
        .header { margin-bottom: 20px; }
        .title {
            font-size: 24px; font-weight: 700;
            background: linear-gradient(135deg, #38bdf8, #818cf8);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        }
        .status {
            display: inline-flex; align-items: center; gap: 8px;
            padding: 5px 12px; background: rgba(56, 189, 248, 0.1);
            border: 1px solid rgba(56, 189, 248, 0.2); border-radius: 20px;
            font-size: 11px; color: #38bdf8; margin-top: 6px; font-weight: 600;
        }
        .gp-status {
            display: inline-block;
            padding: 8px 12px; background: rgba(168, 85, 247, 0.12);
            border: 1px solid rgba(168, 85, 247, 0.25); border-radius: 16px;
            font-size: 11px; color: #c084fc; margin-top: 10px; font-weight: 600;
            line-height: 1.4;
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

        .debug-box {
            margin-top: 14px; background: #060911;
            border: 1px solid rgba(255,255,255,0.05); border-radius: 12px;
            padding: 10px; font-family: monospace; font-size: 10px;
            color: #38bdf8; text-align: left; word-break: break-all;
        }
    </style>
</head>
<body>
    <div class="card">
        <div class="header">
            <div class="title">HSR Pro+ Steering</div>
            <div class="status"><div class="dot"></div><span id="st">Подключение...</span></div>
            <br>
            <div class="gp-status" id="gp-stat">
                🎮 Геймпад не нажат!<br><span style="font-size:10px; color:#cbd5e1;">Нажмите любую кнопку на джойстике</span>
            </div>
        </div>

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

        <div class="debug-box" id="dbg">
            [Геймпад инфо]: Ожидание нажатия кнопки на джойстике...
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
    if (d === 'stop') {
        resetAllKeysAndStop();
    } else {
        sendDrive(d);
    }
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

// ================= ROBUST GAMEPAD ENGINE =================
let lastGpDir = 'stop';

function pollGamepad() {
    const gamepads = navigator.getGamepads ? navigator.getGamepads() : [];
    let activeGp = None = null;
    
    for (let i = 0; i < gamepads.length; i++) {
        if (gamepads[i] && gamepads[i].connected) {
            activeGp = gamepads[i];
            break;
        }
    }

    const statBox = document.getElementById('gp-stat');
    const dbgBox = document.getElementById('dbg');

    if (!activeGp) {
        statBox.innerHTML = `🎮 Нажмите <b>любую кнопку</b> на джойстике!`;
        statBox.style.color = '#c084fc';
        return;
    }

    statBox.innerHTML = `🎮 Подключен: <b>${activeGp.id.slice(0, 22)}</b>`;
    statBox.style.color = '#34d399';

    let dir = 'stop';

    // 1. Check all standard D-Pad buttons
    const btnUp = activeGp.buttons[12] && activeGp.buttons[12].pressed;
    const btnDown = activeGp.buttons[13] && activeGp.buttons[13].pressed;
    const btnLeft = activeGp.buttons[14] && activeGp.buttons[14].pressed;
    const btnRight = activeGp.buttons[15] && activeGp.buttons[15].pressed;

    // 2. Check Action buttons (X/Y/A/B or 0..3) if non-standard D-Pad
    const b0 = activeGp.buttons[0] && activeGp.buttons[0].pressed;
    const b1 = activeGp.buttons[1] && activeGp.buttons[1].pressed;
    const b2 = activeGp.buttons[2] && activeGp.buttons[2].pressed;
    const b3 = activeGp.buttons[3] && activeGp.buttons[3].pressed;

    // 3. Check axes 0, 1 (Left Stick), axes 2, 3, 4, 5 (Right Stick / D-Pad axes)
    const ax0 = activeGp.axes[0] || 0;
    const ax1 = activeGp.axes[1] || 0;
    const ax2 = activeGp.axes[2] || 0;
    const ax3 = activeGp.axes[3] || 0;
    const ax4 = activeGp.axes[4] || 0;
    const ax5 = activeGp.axes[5] || 0;

    // Determine direction from axes or buttons
    if (btnLeft || ax0 < -0.35 || ax2 < -0.35 || ax4 < -0.35) {
        dir = 'turn_left';
    } else if (btnRight || ax0 > 0.35 || ax2 > 0.35 || ax4 > 0.35) {
        dir = 'turn_right';
    } else if (btnUp || ax1 < -0.35 || ax3 < -0.35 || ax5 < -0.35) {
        dir = 'forward';
    } else if (btnDown || ax1 > 0.35 || ax3 > 0.35 || ax5 > 0.35) {
        dir = 'backward';
    }

    // Display debug info
    let pressedBtns = [];
    activeGp.buttons.forEach((b, idx) => {
        if (b.pressed) pressedBtns.push(idx);
    });

    dbgBox.innerHTML = `[Оси]: X:${ax0.toFixed(2)} Y:${ax1.toFixed(2)}<br>[Кнопки]: ${pressedBtns.length ? pressedBtns.join(', ') : 'нет'}<br>[Команда]: <b>${dir}</b>`;

    // Highlight visual buttons on screen
    document.getElementById('bw').classList.toggle('active', dir === 'forward');
    document.getElementById('bb').classList.toggle('active', dir === 'backward');
    document.getElementById('ba').classList.toggle('active', dir === 'turn_left');
    document.getElementById('bd').classList.toggle('active', dir === 'turn_right');

    if (dir !== lastGpDir) {
        lastGpDir = dir;
        sendDrive(dir);
    }
}

setInterval(pollGamepad, 50);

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

def main():
    get_device()
    print(f"=== HSR Pro+ Steering & Gamepad Debugger on port {PORT} ===")
    HTTPServer(('0.0.0.0', PORT), Handler).serve_forever()

if __name__ == '__main__':
    main()
