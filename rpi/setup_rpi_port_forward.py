import paramiko, socket, sys

sys.stdout.reconfigure(encoding='utf-8')

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.bind(('192.168.0.17', 0))
sock.connect(('192.168.0.14', 22))
t = paramiko.Transport(sock)
t.connect(username='pi', password='pi')
session = t.open_session()

cmd = '''
sudo iptables -t nat -F PREROUTING
sudo iptables -t nat -A PREROUTING -p tcp --dport 6668 -j DNAT --to-destination 192.168.50.100:6668
sudo iptables -t nat -A POSTROUTING -p tcp -d 192.168.50.100 --dport 6668 -j MASQUERADE
'''

session.exec_command(cmd)
stdout = session.makefile('r', -1).read().decode('utf-8', errors='ignore')
t.close()

print("=== RPI PORT FORWARD (6668 -> 192.168.50.100:6668) ENABLED ===")
