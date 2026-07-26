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

print("=== EXACT ROBOT JSON PAYLOADS ===")

with open(pcap_path, 'rb') as f:
    pcap = dpkt.pcap.Reader(f)
    for ts, buf in pcap:
        eth = dpkt.ethernet.Ethernet(buf)
        if not isinstance(eth.data, dpkt.ip.IP): continue
        ip = eth.data
        if not isinstance(ip.data, dpkt.tcp.TCP): continue
        tcp = ip.data
        
        src_ip = socket.inet_ntoa(ip.src)
        if src_ip == "192.168.50.100" and tcp.sport == 6668 and len(tcp.data) > 0:
            payload = tcp.data
            if b'\x00\x00\x55\xaa' in payload:
                idx = payload.find(b'\x00\x00\x55\xaa')
                pkt = payload[idx:]
                if len(pkt) >= 16:
                    seq_num, cmd_id, plen = struct.unpack(">III", pkt[4:16])
                    data = pkt[16:16+plen]
                    
                    if cmd_id in [8, 10]:
                        for offset in range(0, 32):
                            test_enc = data[offset:]
                            if len(test_enc) % 16 != 0:
                                rem = len(test_enc) % 16
                                test_enc = test_enc[:-rem]
                            if len(test_enc) == 0: continue
                            dec = aes_decrypt(test_enc)
                            if dec and b'{"' in dec:
                                print(f"[{ts:.2f}s] Cmd 0x{cmd_id:02x} (Seq {seq_num}): {repr(dec)}")
                                break
