import dpkt, socket, struct, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

sys.stdout.reconfigure(encoding='utf-8')

localkey = b"8)/;M4R[u0Ch'/@7"
pcap_path = r"C:\Users\semin\.gemini\antigravity\brain\1af49f42-57b1-4e93-aeef-347488767ffa\scratch\robot_traffic.pcap"

def aes_decrypt(data):
    try:
        cipher = Cipher(algorithms.AES(localkey), modes.ECB(), backend=default_backend())
        decryptor = cipher.decryptor()
        dec = decryptor.update(data) + decryptor.finalize()
        pad = dec[-1]
        if 1 <= pad <= 16:
            dec = dec[:-pad]
        return dec
    except Exception:
        return None

print("=== FULL TRAFFIC ANALYSIS (PHONE <-> ROBOT) ===")

with open(pcap_path, 'rb') as f:
    pcap = dpkt.pcap.Reader(f)
    for ts, buf in pcap:
        eth = dpkt.ethernet.Ethernet(buf)
        if not isinstance(eth.data, dpkt.ip.IP): continue
        ip = eth.data
        if not isinstance(ip.data, dpkt.tcp.TCP): continue
        tcp = ip.data
        
        src_ip = socket.inet_ntoa(ip.src)
        dst_ip = socket.inet_ntoa(ip.dst)
        
        if tcp.dport == 6668 or tcp.sport == 6668:
            payload = tcp.data
            if b'\x00\x00\x55\xaa' in payload:
                idx = payload.find(b'\x00\x00\x55\xaa')
                pkt = payload[idx:]
                if len(pkt) >= 16:
                    seq_num, cmd_id, plen = struct.unpack(">III", pkt[4:16])
                    data = pkt[16:16+plen]
                    
                    enc_bytes = data
                    if data.startswith(b'3.3'):
                        enc_bytes = data[15:]
                    if len(enc_bytes) % 16 != 0:
                        rem = len(enc_bytes) % 16
                        enc_bytes = enc_bytes[:-rem]
                        
                    dec_txt = ""
                    if len(enc_bytes) >= 16:
                        dec_raw = aes_decrypt(enc_bytes)
                        if dec_raw:
                            dec_txt = dec_raw.decode('utf-8', errors='ignore')
                    
                    direction = "Phone -> Robot" if src_ip == "192.168.50.11" else "Robot -> Phone"
                    print(f"[{ts:.2f}s] {direction} | Cmd: 0x{cmd_id:02x} (Seq {seq_num}) | Len: {plen}")
                    if dec_txt:
                        print(f"   🔓 JSON: {dec_txt}")
                    elif len(data) > 0 and len(data) < 100:
                        print(f"   RAW Data: {data.hex()}")
