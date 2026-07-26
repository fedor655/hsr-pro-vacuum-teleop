import paramiko, socket, sys, struct
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

sys.stdout.reconfigure(encoding='utf-8')

localkey = b"8)/;M4R[u0Ch'/@7"

# 1. Download /tmp/robot_traffic.pcap from RPi
sftp_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sftp_sock.bind(('192.168.0.17', 0))
sftp_sock.connect(('192.168.0.14', 22))
t = paramiko.Transport(sftp_sock)
t.connect(username='pi', password='pi')
sftp = paramiko.SFTPClient.from_transport(t)
pcap_path = r"C:\Users\semin\.gemini\antigravity\brain\1af49f42-57b1-4e93-aeef-347488767ffa\scratch\robot_traffic.pcap"
sftp.get('/tmp/robot_traffic.pcap', pcap_path)
t.close()
print(f"[+] Downloaded {pcap_path}")

# 2. Parse PCAP file directly
def decrypt_payload(enc):
    for iv in [b'\x00'*16, enc[:16]]:
        try:
            c = Cipher(algorithms.AES(localkey), modes.ECB(), backend=default_backend())
            d = c.decryptor()
            res = d.update(enc) + d.finalize()
            pad = res[-1]
            if 1 <= pad <= 16:
                res = res[:-pad]
            txt = res.decode('utf-8', errors='ignore')
            if '{"' in txt or 'dps' in txt or 'devId' in txt:
                return txt
        except Exception:
            pass
        try:
            c = Cipher(algorithms.AES(localkey), modes.CBC(iv), backend=default_backend())
            d = c.decryptor()
            res = d.update(enc) + d.finalize()
            pad = res[-1]
            if 1 <= pad <= 16:
                res = res[:-pad]
            txt = res.decode('utf-8', errors='ignore')
            if '{"' in txt or 'dps' in txt or 'devId' in txt:
                return txt
        except Exception:
            pass
    return None

import dpkt

with open(pcap_path, 'rb') as f:
    pcap = dpkt.pcap.Reader(f)
    seq_cnt = 0
    for ts, buf in pcap:
        eth = dpkt.ethernet.Ethernet(buf)
        if not isinstance(eth.data, dpkt.ip.IP):
            continue
        ip = eth.data
        if not isinstance(ip.data, dpkt.tcp.TCP):
            continue
        tcp = ip.data
        
        src_ip = socket.inet_ntoa(ip.src)
        dst_ip = socket.inet_ntoa(ip.dst)
        
        if src_ip == "192.168.50.11" and tcp.dport == 6668 and len(tcp.data) > 0:
            payload = tcp.data
            if b'\x00\x00\x55\xaa' in payload:
                idx = payload.find(b'\x00\x00\x55\xaa')
                pkt = payload[idx:]
                if len(pkt) >= 16:
                    seq_num, cmd_id, plen = struct.unpack(">III", pkt[4:16])
                    data = pkt[16:16+plen]
                    
                    # Try decrypting
                    enc_bytes = data
                    if data.startswith(b'3.3'):
                        enc_bytes = data[15:]
                    elif len(data) > 12 and data[:3] == b'3.3':
                        enc_bytes = data[12:]
                        
                    dec_txt = decrypt_payload(enc_bytes)
                    if not dec_txt:
                        dec_txt = decrypt_payload(data)
                        
                    print(f"[{ts:.2f}s] Phone -> Robot (Cmd 0x{cmd_id:02x}, Seq {seq_num})")
                    print(f"   RAW Payload Hex: {data.hex()}")
                    if dec_txt:
                        print(f"   🔓 DECRYPTED: {dec_txt}")
