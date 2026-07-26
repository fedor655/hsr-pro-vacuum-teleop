import paramiko, socket, sys

sys.stdout.reconfigure(encoding='utf-8')

local_file = r"C:\Users\semin\.gemini\antigravity\brain\1af49f42-57b1-4e93-aeef-347488767ffa\scratch\web_joystick.py"

sftp_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sftp_sock.bind(('192.168.0.17', 0))
sftp_sock.connect(('192.168.0.14', 22))
t = paramiko.Transport(sftp_sock)
t.connect(username='pi', password='pi')
sftp = paramiko.SFTPClient.from_transport(t)

sftp.put(local_file, '/tmp/web_joystick.py')
t.close()

def rpi_exec(cmd):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(('192.168.0.17', 0))
    sock.connect(('192.168.0.14', 22))
    t = paramiko.Transport(sock)
    t.connect(username='pi', password='pi')
    session = t.open_session()
    session.exec_command(cmd)
    stdout = session.makefile('r', -1).read().decode('utf-8', errors='ignore')
    stderr = session.makefile_stderr('r', -1).read().decode('utf-8', errors='ignore')
    t.close()
    return stdout, stderr

cmds = [
    'sudo cp /tmp/web_joystick.py /usr/local/bin/web_joystick.py',
    'sudo chmod +x /usr/local/bin/web_joystick.py',
    'sudo pkill -f web_joystick 2>/dev/null || true',
    'sudo nohup python3 /usr/local/bin/web_joystick.py >/var/log/web_joystick.log 2>&1 &'
]

for cmd in cmds:
    print(f'=== CMD: {cmd} ===')
    out, err = rpi_exec(cmd)
    print(out)
