#!/bin/bash
set -euo pipefail
[[ $EUID == 0 ]] || { echo 'sudo bash silent-boot.sh'; exit 1; }
cd /boot/firmware
for f in config.txt cmdline.txt; do [[ -f "$f.smartpanel-original" ]] || cp -a "$f" "$f.smartpanel-original"; done
python3 - <<'PY'
from pathlib import Path
p=Path('cmdline.txt'); tokens=p.read_text().split(); tokens=[x for x in tokens if not x.startswith(('console=tty1','loglevel=','systemd.show_status=','vt.global_cursor_default='))]; tokens+=['quiet','loglevel=3','systemd.show_status=false','vt.global_cursor_default=0']; p.write_text(' '.join(dict.fromkeys(tokens))+'\n')
p=Path('config.txt'); s=p.read_text(); marker='# SmartPanel silent boot';
if marker not in s: p.write_text(s+'\n[all]\n'+marker+'\ndisable_splash=1\n')
PY
systemctl mask getty@tty1.service
echo 'Riavviare per applicare. Ripristino: restore-boot.sh'
