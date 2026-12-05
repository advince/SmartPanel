#!/bin/bash
set -euo pipefail
ROOT="$HOME/smartpanel"; BACKUP=$(readlink -f "$HOME/smartpanel-last-backup")
[[ -f "$BACKUP/main.py" && "$BACKUP" == "$HOME/smartpanel-backup-"* ]] || exit 1
sudo systemctl stop smartpanel
mv "$ROOT" "$HOME/smartpanel-failed-$(date +%Y%m%d-%H%M%S)"
cp -a "$BACKUP" "$ROOT"
if ! grep -q 'notify("READY=1")' "$ROOT/main.py"; then
 sudo sed -i -e 's/^Type=notify/Type=simple/' -e '/^WatchdogSec=/d' -e '/^NotifyAccess=/d' /etc/systemd/system/smartpanel.service
 sudo systemctl daemon-reload
fi
sudo systemctl start smartpanel
