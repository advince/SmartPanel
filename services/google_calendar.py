import json, sqlite3, threading, time
from datetime import datetime, date, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

class CalendarService:
    """Servizio in background che sincronizza i calendari Google via OAuth2 e mantiene una cache SQLite."""

    def __init__(self, root, config):
        """Carica le preferenze dei calendari e avvia il thread di sincronizzazione."""
        self.root = Path(root); self.config = config
        self.zone = ZoneInfo(config.get('timezone', 'Europe/Rome'))
        self.data = self.root / 'data'; self.data.mkdir(exist_ok=True)
        self.events = {}; self.status = 'Google Calendar non configurato'
        self.lock = threading.Lock(); self.stop = threading.Event()
        self.wake = threading.Event(); self.revision = 0
        self.catalog = (); self.raw = []
        self.prefs_path = self.data / 'calendar_preferences.json'
        try: self.prefs = json.loads(self.prefs_path.read_text())
        except (OSError, ValueError): self.prefs = {}
        self.pending = False
        threading.Thread(target=self.run, daemon=True).start()

    def snapshot(self):
        """Restituisce in modo thread-safe l'indice degli eventi e lo stato della sincronizzazione."""
        with self.lock: return self.events, self.status

    def settings(self):
        """Restituisce la lista dei calendari noti abbinati al loro stato di attivazione."""
        with self.lock:
            return tuple((c, self.enabled(c)) for c in self.catalog)

    def enabled(self, c):
        """Determina se un calendario è abilitato secondo le preferenze salvate o il default."""
        return self.prefs.get(c['key'], c['default'])

    def toggle(self, key):
        """Attiva/disattiva la visibilità di un calendario e sveglia il worker per salvare e re-indicizzare."""
        with self.lock:
            c = next((c for c in self.catalog if c['key'] == key), None)
            if c is None: return
            self.prefs[key] = not self.enabled(c)
            self.revision += 1
            self.pending = True
        self.wake.set()

    def refresh(self):
        """Forza una sincronizzazione immediata svegliando il thread worker."""
        self.wake.set()

    def visible(self, events, prefs):
        """Filtra gli eventi in base ai calendari abilitati e all'opzione hide_untitled."""
        return [e for e in events if prefs.get(e.get('key'), True)
                and (not self.config.get('hide_untitled', True) or e.get('title','').strip() not in ('', 'Senza titolo'))]

    def request(self, url, token=None, fields=None):
        """Esegue una richiesta HTTP GET/POST JSON verso le API Google con eventuale Bearer token."""
        req = Request(url, data=urlencode(fields).encode() if fields else None,
                      headers={'Authorization': 'Bearer '+token} if token else {})
        with urlopen(req, timeout=20) as r: return json.load(r)

    def pages(self, endpoint, token, params):
        """Itera su tutte le pagine di un endpoint Google Calendar seguendo nextPageToken."""
        while True:
            result = self.request('https://www.googleapis.com/calendar/v3/'+endpoint+'?'+urlencode(params), token)
            yield from result.get('items', [])
            if not result.get('nextPageToken'): break
            params['pageToken'] = result['nextPageToken']

    def sync(self, paths):
        """Sincronizza eventi e catalogo calendari per tutti gli account JSON configurati."""
        from urllib.parse import quote
        today = datetime.now(self.zone).date()
        start = datetime.combine(today-timedelta(days=365), datetime.min.time(), self.zone)
        end = datetime.combine(today+timedelta(days=366), datetime.min.time(), self.zone)
        events = []; catalog = []
        with self.lock: prefs = dict(self.prefs)
        for path in paths:
            auth = json.loads(path.read_text())
            token = self.request('https://oauth2.googleapis.com/token', fields={
                'client_id':auth['client_id'], 'client_secret':auth['client_secret'],
                'refresh_token':auth['refresh_token'], 'grant_type':'refresh_token'})['access_token']
            for cal in self.pages('users/me/calendarList', token, {}):
                key = json.dumps([path.stem, cal['id']])
                role = cal.get('accessRole','reader')
                c = dict(key=key, account=path.stem, name=cal.get('summaryOverride') or cal.get('summary') or cal['id'], role=role, color=cal.get('backgroundColor','#3b82f6'), default=not cal.get('hidden') and cal.get('selected',True) and (role != 'freeBusyReader' or not self.config.get('exclude_freebusy',True)))
                catalog.append(c)
                if not prefs.get(key,c['default']): continue
                for e in self.pages('calendars/'+quote(cal['id'],safe='')+'/events', token, {
                    'timeMin':start.isoformat(), 'timeMax':end.isoformat(), 'singleEvents':'true', 'orderBy':'startTime', 'maxResults':2500}):
                    if e.get('status')=='cancelled': continue
                    if self.config.get('hide_declined',True) and any(a.get('self') and a.get('responseStatus')=='declined' for a in e.get('attendees',[])): continue
                    if not e.get('start') or not e.get('end'): continue
                    title = (e.get('summary') or '').strip()
                    if not title and self.config.get('hide_untitled',True): continue
                    s=e['start']; t=e['end']; all_day='date' in s
                    if all_day: a,b=s['date'],t['date']
                    else:
                        a=datetime.fromisoformat(s['dateTime']).astimezone(self.zone).isoformat()
                        b=datetime.fromisoformat(t['dateTime']).astimezone(self.zone).isoformat()
                    events.append(dict(key=key,title=title or 'Occupato', start=a,end=b,all_day=all_day,color=cal.get('backgroundColor','#3b82f6'),calendar=cal.get('summary',''),location=e.get('location',''),description=e.get('description','')))
        return sorted(events,key=lambda e:e['start']), catalog

    def run(self):
        """Loop principale del worker: carica la cache SQLite, salva preferenze e sincronizza periodicamente."""
        with sqlite3.connect(self.data/'calendar.db') as db:
            db.execute('CREATE TABLE IF NOT EXISTS cache (id INTEGER PRIMARY KEY, payload TEXT)')
            row=db.execute('SELECT payload FROM cache WHERE id=1').fetchone()
            db.execute('CREATE TABLE IF NOT EXISTS calendar_catalog (id INTEGER PRIMARY KEY, payload TEXT)')
            cat = db.execute('SELECT payload FROM calendar_catalog WHERE id=1').fetchone()
            if cat: self.catalog = tuple(json.loads(cat[0]))
            if row:
                self.raw = json.loads(row[0])
                self.events = index_events(self.visible(self.raw,self.prefs), self.zone)
                self.status = 'Cache locale'
            while not self.stop.is_set():
                self.wake.clear()
                with self.lock:
                    prefs = dict(self.prefs); revision = self.revision
                    pending = self.pending; self.pending = False
                if pending:
                    try:
                        tmp = self.prefs_path.with_suffix('.tmp')
                        tmp.write_text(json.dumps(prefs)); tmp.replace(self.prefs_path)
                        index = index_events(self.visible(self.raw,prefs),self.zone)
                        with self.lock: self.events = index
                    except Exception as exc:
                        print('Calendar preferences:',type(exc).__name__,flush=True)
                paths=sorted((self.root/'accounts').glob('*.json'))
                if paths:
                    try:
                        events,catalog=self.sync(paths)
                        with self.lock: current = dict(self.prefs)
                        events=self.visible(events,current)
                        index=index_events(events,self.zone)
                        db.execute('INSERT OR REPLACE INTO cache VALUES (1,?)',(json.dumps(events),))
                        db.execute('INSERT OR REPLACE INTO calendar_catalog VALUES (1,?)',(json.dumps(catalog),)); db.commit()
                        self.raw=events
                        with self.lock:
                            self.catalog=tuple(catalog); self.events=index; self.status='Sync '+datetime.now(self.zone).strftime('%H:%M')
                    except Exception as exc:
                        with self.lock: self.status='Offline / errore sync'
                        print('Calendar sync:',type(exc).__name__,flush=True)
                self.wake.wait(max(30,int(self.config.get('refresh_interval',300))))


def on_day(e, day):
    """Verifica se l'evento `e` ricade nella data `day` (gestendo sia tutto-il-giorno sia orari)."""
    if e['all_day']: return e['start'] <= day.isoformat() < e['end']
    a,b=datetime.fromisoformat(e['start']),datetime.fromisoformat(e['end'])
    start=datetime.combine(day,datetime.min.time(),a.tzinfo)
    end=start+timedelta(days=1)
    return a < end and b > start


def index_events(events, zone):
    """Costruisce una mappa immutabile {date: tuple(eventi)} espandendo gli eventi multi-giorno."""
    # Build once in the worker; published dictionaries are never mutated.
    index = {}
    for event in events:
        if event['all_day']:
            first = date.fromisoformat(event['start'])
            end = date.fromisoformat(event['end'])
        else:
            a = datetime.fromisoformat(event['start']).astimezone(zone)
            b = datetime.fromisoformat(event['end']).astimezone(zone)
            first = a.date()
            end = b.date() + timedelta(days=int(b.time() != datetime.min.time()))
            if b <= a:
                continue
        day = first
        while day < end:
            index.setdefault(day, []).append(event)
            day += timedelta(days=1)
    return {day: tuple(items) for day, items in index.items()}
