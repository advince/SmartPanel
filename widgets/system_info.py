import socket
from pathlib import Path

def read_system():
    """Legge IP locale (via socket UDP), temperatura CPU (/sys) e % RAM usata (/proc/meminfo)."""
    ip = 'Offline'
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
            s.connect(('1.1.1.1',80))
            ip = s.getsockname()[0]
    except OSError:
        pass
    try:
        temp = f'{int(Path("/sys/class/thermal/thermal_zone0/temp").read_text())/1000:.1f} °C'
    except (OSError,ValueError):
        temp = 'N/D'
    try:
        mem = {line.split(':')[0]: int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines() if len(line.split())>=2}
        ram = f'{(1-mem["MemAvailable"]/mem["MemTotal"])*100:.0f}%'
    except (OSError,ValueError,KeyError):
        ram = 'N/D'
    return ip,temp,ram
