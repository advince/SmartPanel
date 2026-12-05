#!/bin/bash
set -euo pipefail
[[ $EUID != 0 ]] || { echo 'Eseguire come utente normale'; exit 1; }
ROOT="$HOME/smartpanel"; SRC=$(cd "$(dirname "$0")" && pwd); U=$(id -un)
[[ $ROOT =~ ^/[a-zA-Z0-9_./-]+$ && $U =~ ^[a-zA-Z0-9_-]+$ ]] || exit 1
sudo apt-get update
sudo apt-get install -y python3-pygame python3-yaml python3-paho-mqtt fonts-dejavu-core libegl-mesa0 libgl1-mesa-dri rsync sudo
sudo systemctl stop smartpanel.service 2>/dev/null || true
if [[ "$SRC" != "$ROOT" ]]; then
 mkdir -p "$ROOT"
 rsync -a --exclude=config.yaml --exclude=layout.yaml --exclude=devices.yaml --exclude=data/ --exclude=accounts/ --exclude=credentials.json "$SRC/" "$ROOT/"
 for f in config.yaml layout.yaml devices.yaml; do [[ -e "$ROOT/$f" ]] || cp "$SRC/$f" "$ROOT/$f"; done
fi
sudo usermod -aG video,render,input,tty "$U"
sed -e "s|@USER@|$U|g" -e "s|@ROOT@|$ROOT|g" "$ROOT/smartpanel.service" | sudo tee /etc/systemd/system/smartpanel.service >/dev/null
T=$(mktemp); trap 'rm -f "$T"' EXIT
printf '%s ALL=(root) NOPASSWD: /usr/bin/systemctl poweroff, /usr/bin/systemctl reboot\n' "$U" > "$T"
sudo visudo -cf "$T"
sudo install -m 0440 "$T" /etc/sudoers.d/smartpanel-power
sudo systemctl daemon-reload
sudo systemctl enable smartpanel.service
 echo 'Installato. Avviare con sudo systemctl start smartpanel (liberare tty1 prima).'
