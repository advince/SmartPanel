# SmartPanel — Domotica e MQTT

Manuale v0.5.7. Broker di riferimento: `192.168.178.110:1883`. Home Assistant non è obbligatorio. I topic e gli indirizzi dei dispositivi negli esempi sono dimostrativi.

## Utilizzo tramite touchscreen

Toccare la casa nell'intestazione per aprire Dispositivi. La pagina mostra sei schede per volta con nome, stanza, valore e stato. Su/Giu cambiano pagina; Diagnostica mostra gli ultimi topic ricevuti, payload, orari e contatore. Dispositivi torna alle schede. L'orologio torna alla Home.

| Tipo | Controllo disponibile |
|---|---|
| sensor | Valore numerico |
| state | Stato testuale in sola lettura |
| switch | ON/OFF |
| dimmer | +/- 10 punti percentuali |
| rgb | R/G/B/W predefiniti |
| climate | Setpoint +/- 0,5 °C |
| cover | Posizione +/- 10 punti percentuali |
| energy | Dettagli, grafico ultime 24 ore |
| camera | Dettagli, snapshot JPEG, Aggiorna |

I controlli richiedono un broker connesso e un `command_topic`; dimmer, climate e cover richiedono anche un valore iniziale valido. La stanza è un'etichetta, non un filtro. Non esiste ancora un editor dei dispositivi o del broker nella rotellina: queste impostazioni si modificano via YAML e riavvio.

## Installazione e broker

```bash
sudo apt update
sudo apt install python3-paho-mqtt mosquitto-clients
cd ~/smartpanel
nano config.yaml
```

Aggiungere/modificare una sola sezione MQTT:

```yaml
mqtt:
  enabled: true
  host: 192.168.178.110
  port: 1883
  username: ""
  password: ""
  tls: false
  subscriptions:
    - "smartpanel/test/#"
```

| Chiave | Default | Uso |
|---|---|---|
| enabled | true | Abilita client MQTT |
| host | 192.168.178.110 | Broker |
| port | 1883 | Porta MQTT |
| username/password | assenti | Credenziali, se richieste |
| tls | false | TLS con trust store predefinito; impostare anche la porta corretta |
| subscriptions | smartpanel/test/# | Topic diagnostici aggiuntivi |

I topic di stato dei dispositivi sono sottoscritti automaticamente (QoS 0). La diagnostica conserva gli ultimi 100 topic distinti, payload fino a 512 byte; il DeviceManager elabora payload fino a 65536 byte. Riconnessione automatica con ritardo 1–60 secondi. Evitare `#` in produzione su Pi 1. Usare credenziali dedicate, ACL limitate e TLS su reti non fidate; proteggere `config.yaml` con `chmod 600 config.yaml` e non pubblicarlo con segreti.

## Registro dei dispositivi

`devices.yaml` è obbligatorio all'avvio. Inserire tutti gli elementi sotto una sola chiave `devices:`. Ogni ID deve essere unico e ogni topic di stato concreto (senza wildcard). Il topic di comando deve essere distinto da quello di stato. `state_topic` prevale su `topic`.

Esempio completo, da adattare ai topic reali:

```yaml
devices:
  - id: temp
    name: Temperatura
    room: Soggiorno
    type: sensor
    topic: casa/esp32/telemetry
    path: sensors.temperature
    unit: "°C"
    precision: 1
    scale: 1
    offset: 0
    stale_after: 300
  - id: humidity
    name: Umidità
    room: Soggiorno
    type: sensor
    topic: casa/esp32/telemetry
    path: sensors.humidity
    unit: "%"
    precision: 0
  - id: light
    name: Luce
    room: Soggiorno
    type: switch
    state_topic: casa/luce/state
    command_topic: casa/luce/set
    on_value: "ON"
    off_value: "OFF"
  - id: dimmer
    name: Dimmer
    type: dimmer
    state_topic: casa/dimmer/state
    command_topic: casa/dimmer/set
    unit: "%"
  - id: rgb
    name: LED RGB
    type: rgb
    state_topic: casa/rgb/state
    command_topic: casa/rgb/set
  - id: climate
    name: Termostato
    type: climate
    state_topic: casa/clima/state
    command_topic: casa/clima/set
    min: 16
    max: 30
    unit: "°C"
  - id: cover
    name: Tapparella
    type: cover
    state_topic: casa/tapparella/state
    command_topic: casa/tapparella/set
    unit: "%"
  - id: power
    name: Potenza casa
    type: energy
    topic: casa/potenza
    unit: W
    precision: 0
  - id: camera
    name: Ingresso
    type: camera
    topic: casa/camera/state
    snapshot_url: "http://192.168.178.120/snapshot.jpg"
```

| Campo | Descrizione |
|---|---|
| id | Identificatore univoco obbligatorio |
| name, room | Etichette UI; name ripiega su id |
| type | Tipo dispositivo; default sensor |
| topic / state_topic | Topic MQTT di stato obbligatorio anche per camera |
| path | Percorso JSON con punti, ad es. sensors.temperature; chiavi di oggetti, non indici array |
| unit | Suffisso visualizzato, non conversione automatica |
| scale, offset | Solo sensor/energy: raw × scale + offset; default 1 e 0 |
| precision | Decimali sensor/energy, default 1, limitati a 0–6 |
| stale_after | Secondi prima di Scaduto, default 300 |
| command_topic | Topic di invio comandi |
| on_value/off_value | Valori switch, default stringhe ON/OFF |
| command_template | Sostituzione letterale di `{value}` nel payload |
| min/max | Limiti climate, default 16/30 |
| snapshot_url | URL HTTP(S) JPEG per camera |

Per uno switch ESP32 con feedback JSON `{"relay":1}` usare `path: relay`, `on_value: "1"`, `off_value: "0"` e `command_template: '{"relay": {value}}'`. Il comando ON sarà `{"relay": 1}`. Per valori stringa aggiungere le virgolette nel template. Il template non effettua escaping JSON automatico.

I dimmer e le tapparelle accettano interi 0–100; RGB usa `#RRGGBB` (feedback normalizzato in maiuscolo); climate usa valori numerici di setpoint, non la temperatura ambiente. Per quest'ultima aggiungere un sensore separato. Concordare il significato 0/100 delle tapparelle con il firmware.

## Comandi e conferme

Pubblicazione QoS 1, retain false; attesa feedback sul topic di stato per 8 secondi. Un comando pendente blocca altri comandi sullo stesso ID. La UI non assume che un comando inviato sia stato eseguito: il feedback deve coincidere con il valore atteso. QoS 1 non equivale a conferma fisica e può produrre duplicati: preferire comandi idempotenti. Usare retained per lo stato, non per i comandi.

Stati: Attesa (nessun dato), OK, Scaduto, Errore (payload invalido), In attesa (comando), Timeout, Invio fallito. Offline è mostrato dalla UI quando il broker è disconnesso. Un valore retained ricevuto alla riconnessione può essere vecchio: il timeout misura il tempo dalla ricezione locale, non dall'acquisizione originale.

## Test MQTT

```bash
mosquitto_sub -h 192.168.178.110 -t 'casa/#' -v
```

In un altro terminale, con la configurazione di esempio:

```bash
mosquitto_pub -h 192.168.178.110 -t casa/esp32/telemetry -m '{"sensors":{"temperature":23.5,"humidity":48}}' -r
mosquitto_pub -h 192.168.178.110 -t casa/potenza -m '420' -r
```

Per simulare uno switch usare topic di test dedicati, non un attuatore reale. Aggiungere una scheda switch con `state_topic: smartpanel/test/relay/state` e `command_topic: smartpanel/test/relay/set`, poi riavviare. In un terminale:

```bash
mosquitto_sub -h 192.168.178.110 -t smartpanel/test/relay/set |
while IFS= read -r value; do
  mosquitto_pub -h 192.168.178.110 -t smartpanel/test/relay/state -m "$value" -r
done
```

Pubblicare OFF iniziale sul topic state, poi provare ON/OFF dall'app. Se il broker richiede autenticazione usare le opzioni client appropriate senza esporre password nei log.

## Energia e telecamere

`data/energy.db` contiene campioni SQLite ogni 60 secondi quando lo stato del sensore è OK; retention sette giorni, grafico ultime 24 ore (max 1440 punti). Non calcola automaticamente kWh o costi a partire dai watt. Il worker non verifica direttamente la connessione MQTT: durante una disconnessione può ancora campionare un valore memorizzato finché non scade. Non usare come misura fiscale o fatturazione.

Le telecamere scaricano JPEG su richiesta, timeout 8 secondi, limite 2.000.000 byte. Immagini in memoria, non registrate su disco. Non è previsto streaming RTSP, autenticazione camera dedicata o registrazione video. Utilizzare URL di rete fidata e non esporre le telecamere a Internet.

## Home Assistant

Integrazione indiretta tramite broker condiviso: configurare automazioni lato HA per pubblicare lo stato reale (preferibilmente retained) e sottoscrivere i comandi SmartPanel, quindi chiamare il servizio HA appropriato. Esempio di mapping: `smartpanel/ha/light/state` e `smartpanel/ha/light/set`, payload ON/OFF. Non è presente discovery automatico né client REST/WebSocket HA.

## File, manutenzione e limiti

- `config.yaml`: connessione broker; `devices.yaml`: registro attivo; `devices-v057.example.yaml`: esempi aggiuntivi, non caricato automaticamente.
- `services/mqtt_service.py`: trasporto; `services/device_manager.py`: mapping e conferme; `services/extras.py`: storico e snapshot; `widgets/smart_home.py`: UI.
- `data/energy.db`: storico persistente; stati MQTT e diagnostica sono in memoria.

Dopo modifiche YAML fermare e riavviare SmartPanel (`cd ~/smartpanel && python3 -u main.py` oppure `sudo systemctl restart smartpanel` se in servizio). Fare backup dei file prima delle modifiche. Verificare YAML con `python3 -c "import yaml; print(yaml.safe_load(open('devices.yaml')))"` dalla directory progetto (non usare su config contenente segreti in log condivisi).

Se Offline verificare broker, porta, credenziali e TLS. Se Attesa verificare topic esatto e pubblicazione iniziale. Se Errore verificare JSON, path, tipo e range. Se Timeout controllare il feedback effettivo con mosquitto_sub. Consultare stdout o journalctl.

Non implementati nella v0.5.7: editor touchscreen/web, discovery HA, modalità HVAC, STOP tapparelle, RTSP, slider e color picker completi. Le protezioni fisiche e i finecorsa devono essere gestiti dal dispositivo, non dalla UI.

## Configurazione web (v0.6.4)
Device Manager web: aggiunta, modifica e rimozione; Impostazioni: broker MQTT. Salvare e riavviare. Editor YAML disponibile per configurazioni avanzate.
