import paramiko, socket, sys

sys.stdout.reconfigure(encoding='utf-8')

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.bind(('192.168.0.17', 0))
sock.connect(('192.168.0.14', 22))
t = paramiko.Transport(sock)
t.connect(username='pi', password='pi')
session = t.open_session()

cmd = '''
sudo sysctl -w net.ipv4.ip_forward=1
sudo iptables -t nat -A POSTROUTING -o wlan0 -j MASQUERADE
sudo iptables -A FORWARD -i eth0 -o wlan0 -j ACCEPT
sudo iptables -A FORWARD -i wlan0 -o eth0 -m state --state RELATED,ESTABLISHED -j ACCEPT
'''

session.exec_command(cmd)
stdout = session.makefile('r', -1).read().decode('utf-8', errors='ignore')
t.close()

print("=== RPI NAT & ROUTING ENABLED ===")
print(stdout)
