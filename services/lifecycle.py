import os, socket, subprocess

def notify(message):
    """Invia una notifica sd_notify (es. READY=1, WATCHDOG=1) a systemd tramite NOTIFY_SOCKET."""
    address=os.environ.get('NOTIFY_SOCKET')
    if address:
        try:
            with socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM) as s:
                s.sendto(message.encode(), '\0'+address[1:] if address.startswith('@') else address)
        except OSError: pass

def system_action(action):
    """Esegue spegnimento o riavvio del sistema tramite sudo systemctl non interattivo."""
    if action not in ('poweroff','reboot'): raise ValueError('Azione non valida')
    subprocess.run(['/usr/bin/sudo','-n','/usr/bin/systemctl',action],check=True,timeout=10)
