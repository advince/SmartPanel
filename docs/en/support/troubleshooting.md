# Troubleshooting

| Symptom | Check |
|---|---|
| EGL not initialized | Mesa packages, tty1 ownership, DRM permissions |
| Touch reversed | `touch_rotate` and display rotation |
| Calendar empty | OAuth token, selected calendars, connectivity |
| Wrong weather town | Saved location JSON overrides YAML |
| MQTT offline | Broker address, credentials, ACL and network |
| Web unreachable | Enabled flag, bind address, port and SSH tunnel |
| Standby still lit | Backlight device permissions |

Start with `journalctl -u smartpanel -b`. Stop the service before changing runtime files; rename caches rather than deleting them. Keep SSH available before enabling silent boot.
