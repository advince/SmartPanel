#!/bin/bash
set -euo pipefail
ROOT="$HOME/smartpanel"; SRC=$(cd "$(dirname "$0")" && pwd)
[[ "$SRC" != "$ROOT" && -f "$ROOT/main.py" ]] || { echo 'Estrarre release in directory separata'; exit 1; }
sudo systemctl stop smartpanel
BACKUP="$HOME/smartpanel-backup-$(date +%Y%m%d-%H%M%S)"
cp -a "$ROOT" "$BACKUP"
ln -sfn "$BACKUP" "$HOME/smartpanel-last-backup"
bash "$SRC/install.sh"
sudo systemctl start smartpanel
 echo "Backup: $BACKUP"
