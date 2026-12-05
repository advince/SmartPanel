import sqlite3, threading, time, urllib.request, urllib.parse, json
from pathlib import Path
class Extras:
    """Gestisce storico energetico su SQLite e download asincrono di snapshot JPEG dalle telecamere."""

    def __init__(self, root, devices):
        """Inizializza strutture condivise, cartella dati e avvia il thread di campionamento energia."""
        self.root=Path(root); self.devices=devices; self.stop=threading.Event(); self.lock=threading.Lock(); self.images={}; self.history={}; self.busy=set()
        (self.root/'data').mkdir(exist_ok=True)
        self.thread=threading.Thread(target=self.run,daemon=True); self.thread.start()
    def run(self):
        """Campione ogni 60s i dispositivi energy su SQLite mantenendo 24h in RAM e 7 giorni su disco."""
        try:
            with sqlite3.connect(self.root/'data/energy.db') as db:
                db.execute('create table if not exists samples(id text, ts integer, value real, primary key(id,ts))')
                while not self.stop.is_set():
                    now=int(time.time())
                    for spec,v,status in self.devices.snapshot():
                        if spec.get('type')!='energy': continue
                        if status=='OK' and v is not None:
                            db.execute('insert or replace into samples values(?,?,?)',(spec['id'],now,float(v)))
                        rows=db.execute('select ts,value from samples where id=? and ts>? order by ts desc limit 1440',(spec['id'],now-86400)).fetchall()
                        with self.lock: self.history[spec['id']]=list(reversed(rows))
                    db.execute('delete from samples where ts<?',(now-7*86400,)); db.commit(); self.stop.wait(60)
        except Exception as e: print('Energy history:',e)
    def snapshot(self,spec):
        """Scarica in un thread separato uno snapshot JPEG (max 2 MB) per il dispositivo camera indicato."""
        ident=spec['id']
        with self.lock:
            if ident in self.busy: return
            self.busy.add(ident)
        def work():
            """Worker asincrono che esegue la richiesta HTTP e valida l'intestazione JPEG."""
            try:
                url=spec['snapshot_url']; assert urllib.parse.urlsplit(url).scheme in ('http','https')
                with urllib.request.urlopen(url,timeout=8) as r: data=r.read(2000001)
                if len(data)>2000000 or not data.startswith(b'\xff\xd8'): raise ValueError('JPEG richiesto, max 2 MB')
                result=(data,'OK')
            except Exception as e: result=(None,str(e)[:80])
            with self.lock: self.images[ident]=result; self.busy.discard(ident)
        threading.Thread(target=work,daemon=True).start()
    def shutdown(self):
        """Ferma il thread di campionamento energia attendendone la terminazione."""
        self.stop.set(); self.thread.join(2)
