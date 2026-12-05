# Guida al Codice di SmartPanel

Questo documento spiega come funziona **SmartPanel** nel suo complesso e a cosa serve ciascun file del progetto.

---

## 1. Come funziona il codice

SmartPanel è un pannello touch da parete basato su **Pygame** (progettato per Raspberry Pi con driver SDL `kmsdrm`, ma eseguibile anche su `x11`/`wayland`/`dummy`) con un'architettura **single-UI-thread + worker in background**:

```mermaid
flowchart TD
  CFG["YAML: config, layout, devices"] --> MAIN["main.py (Loop UI)"]
  MAIN --> WM["WidgetManager (core/widget.py)"]
  WM --> UI["UI / Pygame Surface (core/ui.py)"]
  WM --> W["Widget (widgets/*.py)"]
  MAIN --> PWR["Power (services/power.py)"]
  MAIN --> CAL["CalendarService (thread)"]
  MAIN --> WEA["WeatherService (thread)"]
  MAIN --> MQTT["MQTTService + DeviceManager"]
  MQTT --> EXT["Extras: Energia & Camera (thread)"]
  MAIN --> WEB["Web Admin HTTP (thread)"]
```

### Ciclo di vita e loop principale (`main.py`)
1. **Avvio e configurazione**:
   - Legge `config.yaml` e imposta le variabili d'ambiente SDL (`SDL_VIDEODRIVER`, `SDL_KMSDRM_DEVICE_INDEX`, gestione touch/mouse) prima di importare `pygame`.
   - Inizializza il display fullscreen e mostra subito uno splash screen su un canvas logico **800×480** (eventualmente ruotato e scalato alla risoluzione fisica dello schermo).
   - Avvia i servizi in background: `CalendarService`, `WeatherService`, `DeviceManager` + `MQTTService` + `Extras`, `Power` e (se abilitato) il server HTTP `web_admin`.
   - Carica `layout.yaml`, unisce gli elementi condivisi di `header` a ogni pagina definita in `pages` e istanzia i widget tramite `WidgetManager`.
   - Invia `READY=1` a `systemd` (se presente `NOTIFY_SOCKET`).

2. **Loop degli eventi e rendering**:
   - Ad ogni iterazione invia `WATCHDOG=1` a `systemd`.
   - **Input touch/mouse**: converte le coordinate dello schermo fisico in coordinate logiche `800×480` (applicando `touch_rotate` se attivo). Il primo tocco in modalità `standby` risveglia lo schermo (`power.touch()`) senza attivare pulsanti sottostanti; altrimenti inoltra il click a `ui.click((x, y))`.
   - **Gestione energia (`Power`)**: `power.update(now)` decide tra `'day'`, `'night'` e `'standby'` in base alla fascia oraria e al timer di inattività (`idle_seconds`). In `'standby'` lo schermo mostra un frame nero a 5 FPS.
   - **Aggiornamento dati**: ogni secondo forza il ridisegno dell'orologio; ogni 30 secondi legge IP, temperatura CPU e RAM (`read_system()`). Poi chiama `manager.update(...)` passando un `Context` immutabile con gli `snapshot()` dei servizi.
   - **Rendering**: quando `dirty` è `True`, pulisce `ui.buttons`, ridisegna tutti i widget della pagina corrente sul canvas `800×480`, applica rotazione/scaling sul display fisico (e, in modalità notte senza controllo hardware sysfs, sovrappone un velo nero semitrasparente) e aggiorna lo schermo con `pg.display.flip()`.

3. **Chiusura e riavvio**:
   - Nel blocco `finally`, arresta ordinatamente server web, `Extras`, `MQTTService`, `WeatherService`, `WidgetManager`, `CalendarService`, ripristina la luminosità originale (`power.close()`) e chiude Pygame.
   - Se è stato richiesto un riavvio dall'interfaccia web (`restart.is_set()`), termina con codice `75` sotto `systemd` (per far riavviare il servizio) oppure esegue `os.execv` in locale.

### Come funzionano UI e Widget (`core/ui.py`, `core/widget.py`)
- Ogni widget eredita da `BaseWidget`, dichiara una propria `native_size` (es. `(400, 355)`) e implementa `setup`, `update`, `render`, `on_touch` e `shutdown`.
- `WidgetManager` crea per ogni widget una superficie dedicata (`pg.Surface(widget.native_size)`) con un proprio oggetto `UI`.
- Durante `render()`, il widget disegna alle proprie coordinate locali; `WidgetManager` poi scala la superficie del widget nel rettangolo configurato in `layout.yaml` e registra l'area cliccabile sul canvas principale:
  - Se il widget in `layout.yaml` ha `navigate: <Pagina>`, il tocco cambia pagina.
  - Altrimenti il tocco viene tradotto in coordinate locali del widget: prima controlla i pulsanti (`local.click`) e, se nessuno corrisponde, chiama `widget.on_touch(x, y)`.

### Comunicazione tra thread (Thread-Safety)
- **Nessun widget fa chiamate di rete o I/O bloccanti in `render()`**.
- I servizi di rete (`CalendarService`, `WeatherService`, `MQTTService`, `Extras`) girano in thread daemon separati, proteggono i propri dati con `threading.Lock` ed espongono metodi `snapshot()` che restituiscono stati pronti per il rendering.

---

## 2. Mappa dei file del progetto

### Root del progetto
| File | Scopo |
| :--- | :--- |
| `main.py` | Punto di ingresso dell'applicazione: inizializza display, servizi, widget e gestisce il loop principale UI/eventi/standby. |
| `authorize.py` | Script CLI per autorizzare un account Google Calendar tramite OAuth2 locale e salvare il refresh token in `accounts/<nome>.json` con permessi `0600`. |
| `config.yaml` | Configurazione principale di display, tema colori, calendario, meteo, MQTT, server web admin e gestione energia (`power`). |
| `layout.yaml` | Definizione dell'interfaccia grafica su canvas `800×480`: widget condivisi in `header` e pagine (`Home`, `SmartHome`, `Weather`, `CalendarSettings`, `Settings`, `System`). |
| `devices.yaml` | Elenco dei dispositivi Smart Home MQTT (sensori, switch, dimmer, RGB, clima, tapparelle, energia, telecamere) con topic, template e soglie. |
| `devices-v057.example.yaml` | File di esempio con configurazioni di dispositivi compatibili con la versione 0.5.7+. |
| `requirements.txt` | Dipendenze Python principali (`pygame`, `PyYAML`, `paho-mqtt`, ecc.). |
| `requirements-auth.txt` | Dipendenze aggiuntive per `authorize.py` (flusso OAuth2 Google). |
| `requirements-docs.txt` | Dipendenze per generare la documentazione statica con MkDocs. |
| `smartpanel.service` | Unit file `systemd` per eseguire SmartPanel come servizio su Raspberry Pi con watchdog e riavvio automatico. |
| `install.sh` | Script di installazione del servizio e dei permessi `sudoers` limitati a `poweroff` e `reboot`. |
| `update.sh` | Script di aggiornamento dell'applicazione. |
| `rollback.sh` | Script per ripristinare la versione precedente in caso di problemi dopo un aggiornamento. |
| `silent-boot.sh` / `restore-boot.sh` | Script per abilitare/ripristinare l'avvio silenzioso su Raspberry Pi. |
| `VERSION` | Numero di versione corrente del progetto. |
| `ARCHITECTURE.md` | Panoramica architetturale sintetica del progetto (in inglese). |
| `README.md`, `CHANGELOG.md`, `ROADMAP.md`, `CONTRIBUTING.md`, `LICENSE` | Documentazione generale, storico modifiche, roadmap, linee guida ai contributi e licenza. |

---

### Cartella `core/` — Motore grafico e gestione widget
| File | Scopo |
| :--- | :--- |
| `core/__init__.py` | Rende `core` un package Python. |
| `core/ui.py` | Classe `UI`: astrazione su `pygame.Surface` per risolvere i colori del tema, renderizzare testo con cache (`lru_cache`), disegnare card/pulsanti e gestire i click. |
| `core/widget.py` | Definisce `Context` (stato condiviso passato ai widget), `BaseWidget` (interfaccia base) e `WidgetManager` (caricamento dinamico, scaling, routing dei tocchi e shutdown). |

---

### Cartella `services/` — Logica applicativa e worker in background
| File | Scopo |
| :--- | :--- |
| `services/__init__.py` | Rende `services` un package Python. |
| `services/power.py` | `validate_power` e classe `Power`: gestisce modalità giorno/notte/standby, inattività e scrittura/ripristino della luminosità su `/sys/class/backlight`. |
| `services/lifecycle.py` | Integrazione con il sistema operativo: `notify()` per `sd_notify` (`systemd`) e `system_action()` per eseguire `poweroff`/`reboot` tramite `sudo systemctl`. |
| `services/google_calendar.py` | `CalendarService`: sincronizza periodicamente Google Calendar via API REST/OAuth2, salva la cache in SQLite (`data/calendar.db`) e le preferenze visibilità (`data/calendar_preferences.json`), espandendo gli eventi multi-giorno con `index_events`. |
| `services/weather.py` | `WeatherService`: interroga Open-Meteo per previsioni attuali e a 5 giorni (con cache in `data/weather.json`) e gestisce la ricerca geocoding asincrona dei comuni italiani. |
| `services/mqtt_service.py` | `MQTTService`: client `paho-mqtt` asincrono che gestisce connessione/riconnessione, sottoscrizioni, pubblicazione comandi (`QoS 1`), inoltro a `DeviceManager` e buffer circolare degli ultimi 100 messaggi per la diagnostica. |
| `services/device_manager.py` | `DeviceManager`: valida i dispositivi da `devices.yaml`, estrae valori JSON/scalari dai payload MQTT, li normalizza per tipo (`sensor`, `energy`, `switch`, `dimmer`, `rgb`, `climate`, `cover`) e gestisce comandi con conferma e timeout. |
| `services/extras.py` | `Extras`: campiona ogni 60s i dispositivi `energy` in SQLite (`data/energy.db`, 24h in RAM e 7 giorni su disco) e scarica in modo asincrono gli snapshot JPEG delle telecamere. |
| `services/web_admin.py` | Server HTTP locale autenticato (HTTP Basic Auth + protezione CSRF) per modificare `config.yaml`, `layout.yaml`, `devices.yaml` con validazione, backup e rollback atomico, oltre a gestire calendari, meteo, export/import e riavvio/spegnimento. |
| `services/web_forms.py` | Generatori HTML per i form della web admin (sezioni di `config.yaml`, CRUD dispositivi di `devices.yaml` e contenitore dell'editor visuale). |
| `services/layout.js` | Script client-side dell'editor visuale web per spostare e ridimensionare i widget sullo stage `800×480` tramite Pointer Events. |

---

### Cartella `widgets/` — Componenti dell'interfaccia grafica
| File | Scopo |
| :--- | :--- |
| `widgets/__init__.py` | Rende `widgets` un package Python. |
| `widgets/clock.py` | Orologio digitale con data completa in italiano (nell'header). |
| `widgets/status.py` | Riepilogo compatto di IP locale, temperatura CPU e RAM nell'header. |
| `widgets/system_info.py` | Funzione helper `read_system()` usata da `main.py` per leggere IP, temperatura da `/sys/class/thermal` e RAM da `/proc/meminfo`. |
| `widgets/system.py` | Pagina estesa con le informazioni di sistema (IP, temperatura CPU, RAM). |
| `widgets/weather.py` | Widget meteo compatto nell'header con icona vettoriale, temperatura attuale e stato; fornisce anche le funzioni `icon()` e `number()`. |
| `widgets/forecast.py` | Vista previsioni meteo a 5 giorni con temperatura percepita, umidità, vento e probabilità di pioggia. |
| `widgets/calendar_view.py` | Classe `CalendarView`: stato e disegno della griglia mensile condivisa con selezione del giorno. |
| `widgets/month.py` | Widget calendario mensile nella Home (delega il disegno a `CalendarView`). |
| `widgets/agenda.py` | Lista paginata degli appuntamenti del giorno selezionato e vista dettaglio con parser HTML (`DescriptionParser`) e word-wrap della descrizione. |
| `widgets/calendar_settings.py` | Lista paginata dei calendari Google per attivarli/disattivarli (`ON`/`OFF`) e forzare la sincronizzazione. |
| `widgets/smart_home.py` | Dashboard dispositivi MQTT (6 per pagina) con controlli interattivi, vista diagnostica dei messaggi MQTT ricevuti e vista dettaglio (snapshot telecamera o grafico 24h consumi energia). |
| `widgets/settings.py` | Menu impostazioni multi-schermata: accesso a calendari, selezione comune meteo con tastiera QWERTY su schermo, luminosità temporanea (`Power.override`) e spegnimento/riavvio. |
| `widgets/gear.py` | Icona ingranaggio nell'header per aprire le Impostazioni. |
| `widgets/home_icon.py` | Icona casa nell'header per aprire Smart Home, con indicatore LED verde/grigio sullo stato della connessione MQTT. |

---

### Test e Documentazione
| File / Cartella | Scopo |
| :--- | :--- |
| `tests/test_core.py` | Suite di unit test (`unittest`) su validazione configurazione `power`, ciclo di `Power` (notte/standby/touch/close), `DeviceManager`, `index_events`/`on_day` del calendario e logica di `web_admin`. |
| `docs/` e `mkdocs.yml` | Sorgenti Markdown della documentazione utente e sviluppatore (italiano e inglese). |
| `site/` | Sito HTML statico generato da MkDocs a partire da `docs/`. |
