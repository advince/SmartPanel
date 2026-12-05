# SmartPanel 1.0
Dashboard Raspberry Pi OS Lite, DSI 800×480, Python/Pygame KMSDRM.

## Aggiornamento dalla 0.7
Verificare accesso SSH, fermare eventuale avvio manuale. Estrarre lo ZIP in una directory separata, ad esempio `~/release-v1`, quindi `cd ~/release-v1/smartpanel && bash update.sh`. Il backup completo contiene anche segreti: proteggerlo. Configurazioni, account e dati non vengono sovrascritti. Non eseguire contemporaneamente due istanze.

## Installazione nuova
Estrarre in una directory separata da ~/smartpanel; eseguire `bash install.sh` come utente normale. Configurare YAML, account e broker seguendo docs/. Avviare via `sudo systemctl start smartpanel`. Il servizio è abilitato al boot. Il controllo backlight usa i permessi già configurati; su nuova Pi configurarli secondo il dispositivo effettivo.

## Boot
Dopo aver verificato il servizio via SSH, `cd ~/smartpanel && sudo bash silent-boot.sh`, poi `sudo reboot`. Mantiene gli overlay DSI e le altre opzioni kernel. Lo splash appare quando Pygame acquisisce il display, non durante firmware/kernel. Per ripristinare il boot: `sudo bash restore-boot.sh` e riavviare; ripristina i file originali e disabilita SmartPanel.

## Manutenzione
`systemctl status smartpanel`, `journalctl -u smartpanel -f`, `sudo systemctl restart smartpanel`, `sudo systemctl stop smartpanel`. Watchdog systemd 30 s, notifiche dal loop grafico anche in standby; non controlla la salute di ogni servizio remoto. Journald usa la configurazione di sistema. `bash rollback.sh` ripristina l'intero snapshot precedente, inclusi dati (perdita modifiche successive); conserva la versione sostituita. Il servizio systemd 1.0 resta installato: per rollback a 0.7 usare Type=simple e rimuovere WatchdogSec/NotifyAccess, poi daemon-reload e restart. 

## Sicurezza
Web Basic Auth invariata, niente logout, solo LAN fidata; HTTP non cifrato. Spegnimento/riavvio richiedono conferma e sudoers limitato ai due comandi systemctl. Nessun accesso root generale. Non esporre la porta web su Internet.

## Validazione
Testare avvio a freddo, splash, touch, standby/wake, web, MQTT, calendario, riavvio app, reboot e poweroff. Per crash recovery: `sudo systemctl kill -s SIGKILL smartpanel`; per watchdog: `sudo systemctl kill -s SIGSTOP smartpanel`, attendere timeout e recovery. Verificare log e PID. Testare rollback su copia. Non scollegare alimentazione prima dello shutdown.

## Sviluppo e repository

- [Architettura](ARCHITECTURE.md), [changelog](CHANGELOG.md), [roadmap](ROADMAP.md).
- [Contribuire e test automatici](CONTRIBUTING.md).
- [Validazione hardware 1.0.0](docs/VALIDATION.md): 21/21 test riportati dal proprietario.
- I file YAML distribuiti sono esempi: non sostituirli nel repository con configurazioni private. Prima di pubblicare verificare anche gli URL e gli indirizzi locali nei sorgenti e nella documentazione.

## Licenza

SmartPanel è distribuito con licenza [Apache License 2.0](LICENSE) (SPDX: Apache-2.0). Le dipendenze di terze parti mantengono le rispettive licenze.

## Documentation portal

`python -m pip install -r requirements-docs.txt` then `mkdocs serve`. Build with `mkdocs build --strict`. Enable GitHub Pages with source GitHub Actions to deploy on main. English and Italian chapters are under docs/en and docs/it.
