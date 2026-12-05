# SmartPanel v0.6 — Web Admin

Aggiungere a config.yaml (non sostituire il file):

```yaml
web:
  enabled: true
  bind: 127.0.0.1
  port: 8080
```

Avviare SmartPanel. Leggere `cat ~/smartpanel/data/web_password.txt` via SSH. Utente admin. Dal PC: `ssh -L 8080:127.0.0.1:8080 advince@raspberrypi.local` e aprire http://localhost:8080. Per accesso LAN diretto impostare bind: 0.0.0.0, solo su rete fidata: HTTP Basic non cifra password o dati. Non esporre a Internet. Per cambiare password fermare SmartPanel, eliminare il file password e riavviare.

Dashboard: stato Google, meteo, MQTT. Calendario: selezione calendari già autorizzati e sync. Nuovi account richiedono authorize.py. Meteo: ricerca comune, aggiornare risultati dopo la ricerca asincrona, selezionare. Configurazione, Layout e Dispositivi: editor YAML con validazione di base e backup precedente in data/*.bak. Salvare e riavviare manualmente SmartPanel per applicare YAML. Il comune scelto via UI prevale sullo YAML. Non sono presenti editor visuale drag-and-drop, wizard dispositivi, export completo o riavvio remoto. I backup possono contenere credenziali, non condividerli. Conservare un backup completo prima di aggiornare.

## v0.6.4
- `/settings`: form display, calendar, weather, MQTT e web. Le modifiche richiedono riavvio; la località selezionata in app prevale sullo YAML.
- `/visual`: selezionare pagina, trascinare e ridimensionare i widget esistenti, salvare. Intestazione condivisa. Coordinate logiche 800×480; evitare sovrapposizioni.
- `/devices`: aggiungere, modificare o eliminare dispositivi; campi opzionali vuoti rimossi. Salvare e riavviare.
- `/backup`: esportare JSON dei tre YAML, incollare il JSON per ripristinarli. Non comprende token OAuth, cache, password web o preferenze runtime. Contiene eventuali credenziali MQTT: proteggere il file.
- Riavvio: confermare nella pagina Backup. Riavvia solo il processo Python, non il sistema operativo. Una configurazione errata può richiedere recupero via SSH.
- Editor YAML ancora disponibili. Usare tunnel SSH; HTTP diretto non cifra le credenziali.
