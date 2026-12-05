# YAML e layout

`config.yaml` contiene display, theme, calendar, weather, mqtt, web e power. `devices.yaml` contiene dispositivi MQTT; `layout.yaml` definisce intestazione e pagine. Coordinate su canvas logico 800 × 480. Ogni widget ha `type`, `position`, `size`, opzionali `options` e `navigate`. L’editor visuale sposta e ridimensiona widget esistenti; aggiunta/rimozione via YAML. Fai backup e riavvia dopo il salvataggio.

```yaml
- {type: clock, position: [15, 0], size: [280, 100], navigate: Home}
```
