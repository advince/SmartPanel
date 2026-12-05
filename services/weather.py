import json, threading
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlencode

CURRENT='temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,is_day'
DAILY='weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max'
def request(url, params):
    """Esegue una GET HTTP con query string e decodifica la risposta JSON."""
    with urlopen(url+'?'+urlencode(params),timeout=15) as response:
        return json.load(response)
def save(path, data):
    """Salva dati JSON su file in modo atomico tramite file temporaneo."""
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp'); tmp.write_text(json.dumps(data)); tmp.replace(path)
class WeatherService:
    """Servizio meteo basato su Open-Meteo con cache locale e ricerca comuni italiani."""

    def __init__(self, root, config):
        """Carica la località salvata e avvia i thread di aggiornamento meteo e geocoding."""
        self.config=dict(config); self.path=Path(root)/'data/weather.json'
        self.preferences=Path(root)/'data/weather_location.json'
        try: self.config.update(json.loads(self.preferences.read_text()))
        except (OSError,ValueError,TypeError): pass
        self.lock=threading.Lock(); self.state=(None,'In attesa')
        self.stop=threading.Event(); self.wake=threading.Event(); self.search_wake=threading.Event()
        self.query=''; self.search_state=([], ''); self.search_generation=0
        self.thread=threading.Thread(target=self.run,daemon=True); self.thread.start()
        self.search_thread=threading.Thread(target=self.search_loop,daemon=True); self.search_thread.start()
    def key(self):
        """Restituisce la chiave [latitudine, longitudine, timezone] corrente per validare la cache."""
        return [self.config.get('latitude',45.4642),self.config.get('longitude',9.19),self.config.get('timezone','Europe/Rome')]
    def snapshot(self):
        """Restituisce la tupla (dati_meteo, stato_connessione)."""
        return self.state
    def search(self, query):
        """Avvia una ricerca asincrona di comuni italiani per la query inserita."""
        with self.lock:
            self.query=query.strip(); self.search_generation+=1
            self.search_state=([], 'Ricerca...' if len(self.query)>=2 else 'Inserisci almeno 2 lettere')
            self.search_wake.set()
    def search_loop(self):
        """Thread worker che interroga l'API di geocoding Open-Meteo evitando risultati obsoleti."""
        while not self.stop.is_set():
            self.search_wake.wait(); self.search_wake.clear()
            if self.stop.is_set(): break
            with self.lock: q=self.query; generation=self.search_generation
            if len(q)<2: continue
            try:
                data=request('https://geocoding-api.open-meteo.com/v1/search',dict(name=q,count=20,language='it',format='json',countryCode='IT'))
                results=[r for r in data.get('results',[]) if r.get('country_code')=='IT' and 'latitude' in r and 'longitude' in r]
                state=(results, 'Seleziona un comune' if results else 'Nessun risultato')
            except Exception: state=([], 'Ricerca non disponibile: riprova')
            with self.lock:
                if generation==self.search_generation: self.search_state=state
    def select(self, result):
        """Salva il comune selezionato su disco e richiede un aggiornamento meteo immediato."""
        config=dict(location=result['name'],latitude=result['latitude'],longitude=result['longitude'],timezone=result.get('timezone','Europe/Rome'))
        try: save(self.preferences,config)
        except OSError: return False
        with self.lock:
            self.config.update(config); self.state=(None,'Aggiornamento...'); self.wake.set()
        return True
    def run(self):
        """Thread worker che carica la cache offline e aggiorna periodicamente le previsioni."""
        try:
            cached=json.loads(self.path.read_text())
            with self.lock:
                if cached['key']==self.key(): self.state=(cached['data'],'Cache offline')
        except (OSError,ValueError,KeyError,TypeError): pass
        while not self.stop.is_set():
            with self.lock: self.wake.clear(); key=self.key()
            try:
                data=request('https://api.open-meteo.com/v1/forecast',dict(latitude=key[0],longitude=key[1],timezone=key[2],current=CURRENT,daily=DAILY,forecast_days=5))
                if not isinstance(data.get('current'),dict) or not isinstance(data.get('daily'),dict): raise ValueError('Risposta incompleta')
                with self.lock:
                    if key==self.key(): self.state=(data,'Online')
                save(self.path,{'key':key,'data':data})
            except Exception as exc:
                with self.lock:
                    if key==self.key(): self.state=(self.state[0],'Offline')
                print('Weather:',exc,flush=True)
            self.wake.wait(max(60,int(self.config.get('refresh_interval',900))))
    def shutdown(self):
        """Segnala l'arresto ai thread di aggiornamento e ricerca."""
        self.stop.set(); self.wake.set(); self.search_wake.set()
def description(code):
    """Traduce il codice meteo WMO di Open-Meteo in una breve descrizione italiana."""
    if code==0:return 'Sereno'
    if code in (1,2):return 'Parz. nuvoloso'
    if code==3:return 'Nuvoloso'
    if code in (45,48):return 'Nebbia'
    if code in (71,73,75,77,85,86):return 'Neve'
    if code in (95,96,99):return 'Temporale'
    if code in (51,53,55,56,57,61,63,65,66,67,80,81,82):return 'Pioggia'
    return 'N/D'
