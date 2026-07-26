#!/usr/bin/env python3
import sys, socket, struct, json, hashlib, time
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

LOCAL_KEY = b"8)/;M4R[u0Ch'/@7"
ROBOT_IP = "192.168.50.100"
ROBOT_PORT = 6668
seq_cnt = 2000

def encrypt_tuya_payload(data_str):
    raw = data_str.encode('utf-8')
    pad_len = 16 - (len(raw) % 16)
    raw += bytes([pad_len] * pad_len)
    
    cipher = Cipher(algorithms.AES(LOCAL_KEY), modes.ECB(), backend=default_backend())
    encryptor = cipher.encryptor()
    return encryptor.update(raw) + encryptor.finalize()

def pack_tuya_cmd(cmd_id, payload_json_str, seq):
    enc_payload = encrypt_tuya_payload(payload_json_str)
    ver_header = b"3.3" + b"\x00" * 12
    full_payload = ver_header + enc_payload
    
    m = hashlib.md5()
    m.update(full_payload)
    m.update(LOCAL_KEY)
    sign = m.digest()
    
    body = full_payload + sign
    plen = len(body) + 4
    header = struct.pack(">IIII", 0x000055AA, seq, cmd_id, plen)
    suffix = struct.pack(">I", 0x0000AA55)
    return header + body + suffix

def pack_heartbeat(seq):
    # Cmd 0x09: length 8, body is just suffix or 00s
    # In pcap, cmd 0x09 payload len is 8: header(16) + empty body(0) + suffix(4)? Wait plen=8 means 4 bytes body + 4 bytes suffix.
    # Let's check header + \x00\x00\x00\x00 + 0x0000AA55
    header = struct.pack(">IIII", 0x000055AA, seq, 0x09, 8)
    return header + b"\x00\x00\x00\x00" + struct.pack(">I", 0x0000AA55)

def send_payload(sock, cmd_id, payload_json_str):
    global seq_cnt
    seq_cnt += 1
    pkt = pack_tuya_cmd(cmd_id, payload_json_str, seq_cnt)
    print(f"[>] Sending Cmd 0x{cmd_id:02x} (Seq {seq_cnt}): {payload_json_str}")
    sock.sendall(pkt)
    try:
        sock.settimeout(0.5)
        resp = sock.recv(512)
        print(f"[<] Resp len: {len(resp)}")
    except socket.timeout:
        print("[<] No response (timeout)")

def main():
    global seq_cnt
    print("[*] Connecting to Robot at 192.168.50.100:6668...")
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((ROBOT_IP, ROBOT_PORT))
    print("[+] Connected! Keeping socket open...")

    # 1. Send Heartbeat
    hb = pack_heartbeat(0)
    s.sendall(hb)
    try:
        s.settimeout(0.5)
        r = s.recv(256)
        print(f"[+] Heartbeat ACK len: {len(r)}")
    except Exception as e:
        print(f"[-] Heartbeat err: {e}")

    # 2. Beep/Find robot test (DP 11)
    print("\n--- Test 1: Beep (DP 11) ---")
    send_payload(s, 0x0D, '{"dps":{"11":true}}')
    time.sleep(2)

    # 3. Mode switch to manual (DP 26)
    print("\n--- Test 2: Enable Manual Mode (DP 26: 0) ---")
    send_payload(s, 0x0D, '{"dps":{"26":0}}')
    time.sleep(1)

    # 4. Drive Forward continuously for 3 seconds
    print("\n--- Test 3: Driving FORWARD for 3 seconds ---")
    start_t = time.time()
    while time.time() - start_t < 3.0:
        send_payload(s, 0x0D, '{"dps":{"12":"forward"}}')
        time.sleep(0.15)

    # Stop
    print("\n--- Stopping ---")
    send_payload(s, 0x0D, '{"dps":{"12":"stop"}}')
    
    s.close()
    print("[*] Done direct drive test.")

if __name__ == '__main__':
    main()
