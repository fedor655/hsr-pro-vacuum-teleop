#!/usr/bin/env python3
import tinytuya
import time
import threading

class RobotVacuumClient:
    def __init__(self, device_id="bfe1859c097535d453ylvw", local_key="8)/;M4R[u0Ch'/@7", ip="192.168.0.14", port=6668):
        self.device_id = device_id
        self.local_key = local_key
        self.ip = ip
        self.port = port
        self.device = None
        self.lock = threading.Lock()
        self.drive_active = False
        self.drive_direction = "stop"
        self.drive_thread = None

    def connect(self):
        if self.device is None:
            d = tinytuya.Device(self.device_id, self.ip, self.local_key)
            d.set_version(3.3)
            d.set_port(self.port)
            d.set_socketPersistent(True)
            d.set_socketNODELAY(True)
            d.set_socketTimeout(3)
            self.device = d
        return self.device

    def send_dir(self, direction):
        if direction == "stop":
            self.drive_active = False
            self.drive_direction = "stop"
            with self.lock:
                try:
                    self.connect().set_value(12, "stop", nowait=True)
                except Exception:
                    pass
        else:
            if self.drive_active and self.drive_direction == direction:
                return
            self.drive_direction = direction
            if not self.drive_active:
                self.drive_active = True
                self.drive_thread = threading.Thread(target=self._loop, daemon=True)
                self.drive_thread.start()

    def _loop(self):
        with self.lock:
            try:
                self.connect().set_value(26, 0, nowait=True)
            except Exception:
                pass
        time.sleep(0.05)
        
        while self.drive_active and self.drive_direction != "stop":
            with self.lock:
                try:
                    self.connect().set_value(12, self.drive_direction, nowait=True)
                except Exception:
                    pass
            time.sleep(0.1)
            
        with self.lock:
            try:
                self.connect().set_value(12, "stop", nowait=True)
            except Exception:
                pass
