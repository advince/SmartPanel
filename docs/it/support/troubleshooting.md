# Risoluzione problemi

| Sintomo | Verifica |
|---|---|
| EGL not initialized | Pacchetti Mesa, tty1, permessi DRM |
| Touch invertito | `touch_rotate` e rotazione display |
| Calendario vuoto | Token OAuth, calendari selezionati, rete |
| Comune meteo errato | JSON località prevale su YAML |
| MQTT offline | Broker, credenziali, ACL e rete |
| Web irraggiungibile | Enabled, bind, porta e tunnel SSH |
| Standby illuminato | Permessi backlight |

Inizia con `journalctl -u smartpanel -b`. Ferma il servizio prima di modificare file runtime; rinomina le cache anziché cancellarle. Mantieni SSH disponibile prima del boot silenzioso.
