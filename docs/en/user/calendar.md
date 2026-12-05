# Google Calendar

Enable Calendar API in Google Cloud, configure OAuth consent and create a desktop OAuth client. Save the downloaded JSON as `credentials.json`. On a PC run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install google-auth-oauthlib
python authorize.py --credentials credentials.json --account personal
```

Copy `accounts/personal.json` securely to `~/smartpanel/accounts/` on the Pi (directory mode 700, file mode 600). Repeat for additional accounts. Read-only access; no event editing. Settings allow calendar selection and sync. Cache: `data/calendar.db`; preferences: `data/calendar_preferences.json`. Default sync 300 seconds; free/busy, untitled and declined events excluded by default. Never commit tokens. If revoked, authorize again. [Detailed original manual (Italian)](../../CALENDAR.md).
