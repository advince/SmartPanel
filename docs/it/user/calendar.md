# Google Calendar

Abilita Calendar API in Google Cloud, configura il consenso OAuth e crea un client desktop. Salva il JSON come `credentials.json`. Sul PC esegui:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install google-auth-oauthlib
python authorize.py --credentials credentials.json --account personal
```

Copia in sicurezza `accounts/personal.json` in `~/smartpanel/accounts/` sulla Pi (directory 700, file 600). Ripeti per altri account. Accesso in sola lettura. Le impostazioni permettono selezione calendari e sincronizzazione. Cache: `data/calendar.db`; preferenze: `data/calendar_preferences.json`. Intervallo 300 secondi; eventi senza titolo, rifiutati e free/busy esclusi di default. Non pubblicare token. Se revocati, ripeti l’autorizzazione. [Manuale dettagliato](../../CALENDAR.md).
