import paramiko, socket, sys

sys.stdout.reconfigure(encoding='utf-8')

def rpi_exec(cmd, timeout=60):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(('192.168.0.17', 0))
    sock.connect(('192.168.0.14', 22))
    t = paramiko.Transport(sock)
    t.connect(username='pi', password='pi')
    session = t.open_session()
    session.settimeout(timeout)
    session.exec_command(cmd)
    stdout = session.makefile('r', -1).read().decode('utf-8', errors='ignore')
    stderr = session.makefile_stderr('r', -1).read().decode('utf-8', errors='ignore')
    t.close()
    return stdout, stderr

# Install tinytuya with --break-system-packages
print("=== Installing tinytuya ===")
out, err = rpi_exec('sudo pip3 install tinytuya --break-system-packages', timeout=120)
print(f"OUT: {out[-500:]}")
print(f"ERR: {err[-500:]}")

# Run test
print("\n=== Running tinytuya test ===")
out, err = rpi_exec('python3 /tmp/tinytuya_test.py', timeout=45)
print("=== STDOUT ===")
print(out)
print("=== STDERR ===")
print(err)
