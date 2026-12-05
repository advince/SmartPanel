# Smart home and MQTT

Configure a reachable broker in `config.yaml` and devices in `devices.yaml`. Example:

```yaml
mqtt:
  enabled: true
  host: 192.0.2.10
  port: 1883
  tls: false
```

Replace the documentation IP with your broker. Device types: sensor, state, switch, dimmer, rgb, climate, cover, energy, camera. Commands require a command topic and state feedback; no automatic Home Assistant discovery or RTSP. Energy history and JPEG snapshots are supported. Test a sensor with `mosquitto_pub -h BROKER -t smartpanel/test/temperatura -m 21.4`. [Full device reference (Italian)](../../SMART_HOME.md).
