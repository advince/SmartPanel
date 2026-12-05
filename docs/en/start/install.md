# Installation and first boot

Use Raspberry Pi OS Lite, working SSH, a configured display, internet access for package installation and a normal user with sudo. Extract the release outside `~/smartpanel`, enter its directory and run:

```bash
bash install.sh
sudo systemctl start smartpanel
systemctl status smartpanel
```

The installer installs Pygame, YAML, Paho MQTT, Mesa and fonts, sets hardware groups and enables systemd. Free tty1 before starting. Configure YAML and accounts in `~/smartpanel`. Do not run a manual instance alongside systemd. For upgrades use the [maintenance guide](../admin/maintenance.md).
