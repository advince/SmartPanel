# Domotica e MQTT

Configura un broker raggiungibile in `config.yaml` e i dispositivi in `devices.yaml`. Esempio:

```yaml
mqtt:
  enabled: true
  host: 192.0.2.10
  port: 1883
  tls: false
```

Sostituisci l’IP dimostrativo con quello del broker. Tipi: sensor, state, switch, dimmer, rgb, climate, cover, energy, camera. I comandi richiedono topic di comando e feedback di stato; discovery Home Assistant e RTSP non disponibili. Supportati storico energetico e snapshot JPEG. Test sensore: `mosquitto_pub -h BROKER -t smartpanel/test/temperatura -m 21.4`. [Riferimento completo](../../SMART_HOME.md).
