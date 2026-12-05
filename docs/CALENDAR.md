# SmartPanel — Google Calendar

Manuale per v0.5.7 (funzionalità calendario v0.4.4). Raspberry Pi OS Lite, installazione `~/smartpanel`.

## Utilizzo sul touchscreen

- Toccare l'orologio per tornare alla Home; selezionare un giorno nel calendario mensile. Le frecce del mese cambiano mese.
- L'agenda mostra fino a sei eventi del giorno selezionato, con colore del calendario e orario oppure «Tutto il giorno». Le frecce consentono di consultare gli altri eventi.
- Toccare un evento per leggere titolo, calendario, luogo, inizio e descrizione. Su/Giu scorrono la descrizione (otto righe per volta); Indietro torna alla lista. HTML convertito in testo semplice, senza link interattivi.
- Rotellina → Calendari Google: ON/OFF per ciascun calendario, frecce per scorrere quattro calendari per volta, Sincronizza per richiedere un aggiornamento. Indietro torna al menu.
- L'aggiunta o rimozione di account OAuth non è disponibile dal touchscreen. L'app è in sola lettura: non crea o modifica eventi.

## Prima configurazione Google

1. In [Google Cloud Console](https://console.cloud.google.com/) creare/selezionare un progetto e abilitare Google Calendar API.
2. Configurare la schermata di consenso OAuth, aggiungere gli utenti di test se necessario e creare un client OAuth di tipo applicazione desktop. Scaricare il JSON come `credentials.json`.
3. Sul PC copiare `authorize.py` dal progetto, insieme a `credentials.json`. Eseguire nella stessa directory:

```bash
sudo apt install python3-venv
python3 -m venv .venv
source .venv/bin/activate
pip install google-auth-oauthlib
python authorize.py --credentials credentials.json --account personal
python authorize.py --credentials credentials.json --account work
```

Il secondo account è facoltativo. Autorizzare l'account corretto nel browser per ogni esecuzione. Il nome account deve essere alfanumerico. Lo scope è `https://www.googleapis.com/auth/calendar.readonly`. Il programma genera `accounts/personal.json` e, se richiesto, `accounts/work.json`.

```bash
ssh advince@raspberrypi.local 'mkdir -p ~/smartpanel/accounts; chmod 700 ~/smartpanel/accounts'
scp accounts/*.json advince@raspberrypi.local:~/smartpanel/accounts/
ssh advince@raspberrypi.local 'chmod 600 ~/smartpanel/accounts/*.json'
```

Non pubblicare token, client secret o cache in Git. I token OAuth possono scadere o essere revocati; in particolare un'app OAuth esterna in modalità test può avere refresh token di durata limitata. Ripetere l'autorizzazione se necessario.

## Configurazione manuale

Modificare la sezione esistente di `config.yaml`, senza duplicarla:

```yaml
calendar:
  timezone: Europe/Rome
  refresh_interval: 300
  exclude_freebusy: true
  hide_untitled: true
  hide_declined: true
```

| Chiave | Default | Significato |
|---|---|---|
| timezone | Europe/Rome | Fuso per eventi con orario |
| refresh_interval | 300 | Secondi tra sincronizzazioni, minimo 30 |
| exclude_freebusy | true | Esclude per default calendari con ruolo freeBusyReader |
| hide_untitled | true | Nasconde eventi senza titolo |
| hide_declined | true | Esclude inviti rifiutati dall'utente |

I calendari nascosti o non selezionati su Google sono disabilitati per default; le preferenze locali ON/OFF prevalgono sulla selezione predefinita. Gli eventi cancellati sono sempre esclusi. La finestra di download va da 365 giorni prima a 366 giorni dopo la data corrente; non è configurabile in questa versione. Gli eventi ricorrenti sono espansi dalle API.

Dopo una modifica YAML fermare e riavviare SmartPanel (`cd ~/smartpanel && python3 -u main.py`); se installato come servizio usare `sudo systemctl restart smartpanel`.

## File e persistenza

| File | Contenuto |
|---|---|
| accounts/*.json | Credenziali OAuth per account |
| data/calendar.db | Cache SQLite degli eventi e catalogo calendari |
| data/calendar_preferences.json | Preferenze ON/OFF per account e ID calendario |
| services/google_calendar.py | Sincronizzazione e indicizzazione in background |
| widgets/agenda.py | Lista e dettaglio eventi |
| widgets/calendar_settings.py | Impostazioni calendari |

La chiave delle preferenze è una stringa JSON contenente la coppia `[nome_account, calendar_id]`; esempio illustrativo: `{"[\"personal\", \"example@gmail.com\"]": false}`. Preferire il touchscreen alla modifica manuale. Le preferenze sono scritte dal worker: attendere la sincronizzazione prima di spegnere.

Per ripristinare i default, fermare l'app e rinominare `data/calendar_preferences.json` (se esiste). Per rimuovere un account spostare il relativo JSON fuori da `accounts/`; per evitare che eventi precedenti restino nella cache, rinominare anche `data/calendar.db` e riavviare. Revocare l'accesso in Google se desiderato. La cache contiene dati personali in chiaro.

## Diagnostica

- Nessun calendario: verificare token, API abilitata, rete e permessi; premere Sincronizza.
- Eventi mancanti: controllare giorno, ON/OFF, filtri e ruolo di accesso; un calendario free/busy non garantisce accesso ai dettagli.
- Offline / errore sync: consultare stdout o `journalctl -u smartpanel -f` se in servizio. La cache precedente resta disponibile; un account non valido può interrompere l'intero ciclo di sincronizzazione.
- Cache incoerente: fermare l'app, rinominare `data/calendar.db` come backup e riavviare con rete disponibile. Non cancellare i token.

## Riferimenti

[Google Calendar API](https://developers.google.com/workspace/calendar/api) · [OAuth per app desktop](https://developers.google.com/identity/protocols/oauth2/native-app).

## Configurazione web (v0.6.4)
Pagina Calendario: selezione e sincronizzazione immediata. Impostazioni: timezone e intervallo, applicati al riavvio. OAuth resta manuale.
