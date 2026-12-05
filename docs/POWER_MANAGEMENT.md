# SmartPanel 0.7 — Power Management

Add to config.yaml (optional; these are defaults):

```yaml
power:
  enabled: true
  day_brightness: 100
  night_brightness: 15
  night_start: '22:00'
  night_end: '07:00'
  idle_seconds: 300
  night_fps: 5
```

Times use the system local timezone. Equal start/end disables the night interval. idle_seconds: 0 disables standby. Settings > Display e energia offers temporary brightness overrides (not persisted). Automatico clears the override. Web > Configurazione > power saves persistent settings; restart the app to apply. First touch in standby wakes without activating widgets. Background services continue. Standby uses a black frame and 5 Hz event polling; it does not suspend Linux. Night mode uses reduced backlight, or software dimming if hardware is inaccessible. Hardware brightness requires write access to /sys/class/backlight/*/brightness. Inspect the actual path and permissions before granting access; do not run the whole app as root. No hardware light sensor or separate night palette is included. Manual brightness override requires writable hardware. Original brightness is restored on normal exit.
