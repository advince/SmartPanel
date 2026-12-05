# Installazione e primo avvio

Usa Raspberry Pi OS Lite, SSH funzionante, display configurato, accesso Internet per i pacchetti e un utente normale con sudo. Estrai la release fuori da `~/smartpanel`, entra nella directory ed esegui:

```bash
bash install.sh
sudo systemctl start smartpanel
systemctl status smartpanel
```

L’installer installa Pygame, YAML, Paho MQTT, Mesa e font, configura i gruppi hardware e abilita systemd. Libera tty1 prima dell’avvio. Configura YAML e account in `~/smartpanel`. Non avviare una seconda istanza manuale. Per aggiornare consulta la [manutenzione](../admin/maintenance.md).
