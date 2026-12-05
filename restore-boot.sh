#!/bin/bash
set -euo pipefail
[[ $EUID == 0 ]] || exit 1
cd /boot/firmware
for f in config.txt cmdline.txt; do cp -a "$f.smartpanel-original" "$f"; done
systemctl disable --now smartpanel.service
systemctl unmask getty@tty1.service
