# Web administration

Enable the web server explicitly:

```yaml
web:
  enabled: true
  bind: 127.0.0.1
  port: 8080
```

Use SSH forwarding: `ssh -L 8080:127.0.0.1:8080 USER@PANEL`, then open `http://localhost:8080`. Username `admin`; password in `data/web_password.txt`. LAN binding is optional but HTTP is unencrypted. No logout in 1.0. Configuration, layout, devices, calendars, weather, backup and system controls are available. Restart after YAML changes. [Full manual (Italian)](../../WEB_ADMIN.md).
