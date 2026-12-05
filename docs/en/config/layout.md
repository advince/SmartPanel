# YAML and layout

`config.yaml` holds display, theme, calendar, weather, mqtt, web and power settings. `devices.yaml` holds MQTT devices; `layout.yaml` defines shared header and pages. Coordinates use a fixed logical 800 × 480 canvas. Each widget has `type`, `position`, `size`, optional `options` and `navigate`. The visual editor moves and resizes existing widgets; add/remove via YAML. Back up before editing and restart after saving.

```yaml
- {type: clock, position: [15, 0], size: [280, 100], navigate: Home}
```
