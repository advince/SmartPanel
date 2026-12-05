# Architecture

## Runtime

```mermaid
flowchart TD
  SD[systemd] --> MAIN[main.py / Pygame loop]
  MAIN --> WM[WidgetManager / UI]
  WM --> DSI[SDL KMSDRM / DSI touch]
  MAIN --> P[Power / Linux backlight]
  MAIN --> C[Calendar worker]
  MAIN --> W[Weather worker]
  MAIN --> M[MQTT service / DeviceManager]
  M --> E[Extras / energy and snapshots]
  MAIN --> A[HTTP Web Admin]
  C --> G[Google Calendar REST]
  W --> O[Open-Meteo]
  M --> B[MQTT broker]
  C --> DB[(SQLite calendar cache)]
  E --> ED[(Energy history)]
  A --> Y[YAML configuration]
  MAIN --> SD
```

The main thread owns display and input. Widgets are dynamically imported from `widgets.<type>.Widget`; the manager scales their native surfaces into logical 800×480 rectangles. Touch coordinates are transformed into widget-local coordinates. Background services perform network work independently; the calendar worker publishes indexed snapshots rather than scanning the entire event list each frame. DeviceManager protects state and pending commands with a lock; a command is confirmed by matching feedback, not by publishing alone.

## Configuration and persistence

`config.yaml` controls display, theme and services; `layout.yaml` defines pages/header; `devices.yaml` maps MQTT topics and commands. `accounts/` holds OAuth tokens; `data/` contains runtime preferences, caches, histories and web password. Keep these local. Web configuration writes validated YAML; restart applies configuration changes. Configuration backup is not a full data backup.

## Lifecycle and security

Systemd runs the non-root app on tty1 and receives watchdog notifications from the main loop, including standby. Backlight uses sysfs when writable; otherwise standby is a black frame. Shutdown/reboot use narrowly scoped sudo permissions. Web administration uses HTTP Basic and CSRF protection; no logout or encrypted transport in 1.0. Restrict to trusted LAN. MQTT TLS is configurable. Do not expose the admin port publicly.

## Extension points

Implement a widget using BaseWidget (`setup`, `update`, `render`, `on_touch`, `shutdown`), then register its type in layout YAML. Keep network I/O out of rendering. Use service snapshots and avoid mutating published data. Test on the target hardware; desktop CI does not reproduce DSI, KMSDRM or systemd.
