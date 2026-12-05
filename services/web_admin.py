"""Small authenticated LAN configuration server; no external web dependencies."""
import sys, base64, hmac, html, json, os, secrets, tempfile, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo
import yaml
from services.power import validate_power
from services.lifecycle import system_action
from services.device_manager import DeviceManager
from services.web_forms import config_form, device_form, layout_form

FILES = ('config.yaml', 'layout.yaml', 'devices.yaml')

def atomic(path, content):
    """Scrive `content` su `path` in modo atomico usando un file temporaneo nella stessa cartella."""
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as f: f.write(content)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def validate(name, obj, root):
    """Valida la struttura e i vincoli di config.yaml, layout.yaml o devices.yaml prima del salvataggio."""
    if not isinstance(obj, dict): raise ValueError('Attesa una mappa YAML')
    if name == 'devices.yaml':
        if not isinstance(obj.get('devices'), list): raise ValueError('devices deve essere una lista')
        DeviceManager(obj['devices'])
    elif name == 'layout.yaml':
        pages = obj['pages']; header = obj.get('header', [])
        if not isinstance(pages, dict) or 'Home' not in pages: raise ValueError('Home obbligatoria')
        for specs in pages.values():
            for s in header + specs:
                n=s['type']; x,y=s['position']; w,h=s['size']
                if not n.isidentifier() or not (root/'widgets'/ (n+'.py')).is_file(): raise ValueError('Widget sconosciuto')
                if any(type(v) is not int for v in (x,y,w,h)) or min(x,y)<0 or min(w,h)<=0 or x+w>800 or y+h>480: raise ValueError('Rettangolo non valido')
                if s.get('navigate') and s['navigate'] not in pages: raise ValueError('Destinazione sconosciuta')
    else:
        validate_power(obj.get('power',{}))
        d=obj['display']; t=obj['theme']
        if d['driver'] not in ('kmsdrm','x11','wayland','dummy') or d.get('rotation',0) not in (0,180) or not 1<=int(d.get('fps',10))<=30 or not all(1<=int(d[k])<=4096 for k in ('width','height')): raise ValueError('Display non valido')
        for k in ('background','card','text','muted','accent'):
            v=t[k]; assert isinstance(v,str) and len(v)==7 and v.startswith('#'); int(v[1:],16)
        for k in ('calendar','weather'):
            c=obj.get(k,{}); ZoneInfo(c.get('timezone','Europe/Rome'))
            if int(c.get('refresh_interval',300))<30: raise ValueError('Intervallo troppo breve')
        w=obj.get('weather',{}); m=obj.get('mqtt',{})
        if not -90<=float(w.get('latitude',0))<=90 or not -180<=float(w.get('longitude',0))<=180: raise ValueError('Coordinate non valide')
        if not 1<=int(m.get('port',1883))<=65535 or not isinstance(m.get('subscriptions',[]),list): raise ValueError('MQTT non valido')
        web=obj.get('web',{}); assert 1<=int(web.get('port',8080))<=65535

def start(root, cfg, calendar, weather, mqtt, restart=None):
    """Avvia il server HTTP locale di amministrazione con Basic Auth, protezione CSRF e backup YAML."""
    settings=cfg.get('web',{})
    if not settings.get('enabled',False): return None
    root=root.resolve(); data=root/'data'; data.mkdir(exist_ok=True)
    key=data/'web_password.txt'
    if not key.exists(): atomic(key,secrets.token_urlsafe(24)+'\n')
    password=key.read_text().strip()
    if len(password)<16: raise ValueError('Password web troppo corta')
    auth='Basic '+base64.b64encode(('admin:'+password).encode()).decode(); csrf=secrets.token_urlsafe(32)
    esc=lambda v: html.escape(str(v),quote=True)
    def form(action, body):
        """Genera un form HTML POST protetto dal token CSRF di sessione."""
        return f'<form method="post" action="{action}"><input type="hidden" name="csrf" value="{csrf}">{body}</form>'
    class Handler(BaseHTTPRequestHandler):
        """Gestore HTTP delle pagine di amministrazione e delle azioni POST."""
        def setup(self):
            """Imposta un timeout sul socket per evitare connessioni appese."""
            super().setup(); self.connection.settimeout(8)
        def log_message(self,*args):
            """Silenzia il log HTTP standard su stderr."""
            pass
        def allowed(self):
            """Verifica l'intestazione Authorization Basic in tempo costante."""
            if hmac.compare_digest(self.headers.get('Authorization',''),auth): return True
            self.send_response(401); self.send_header('WWW-Authenticate','Basic realm="SmartPanel"'); self.end_headers(); return False
        def send(self, body, status=200):
            """Invia una risposta HTML con header di sicurezza (CSP, no-store, X-Frame-Options)."""
            payload=body.encode(); self.send_response(status); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Cache-Control','no-store'); self.send_header('X-Frame-Options','DENY'); self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; script-src 'self'; form-action 'self'; frame-ancestors 'none'"); self.send_header('Content-Length',str(len(payload))); self.end_headers(); self.wfile.write(payload)
        def page(self,body,status=200):
            """Avvolge il contenuto nel layout HTML comune con barra di navigazione."""
            self.send('<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SmartPanel Admin</title><style>body{font:16px system-ui;background:#101722;color:#f1f5f9;max-width:900px;margin:auto;padding:20px}a{color:#93c5fd}section,form{background:#1c2736;padding:16px;margin:12px 0;border-radius:10px}textarea,input,button{box-sizing:border-box;font:inherit;padding:10px;max-width:100%}textarea[hidden]{display:none}textarea{width:100%;height:420px;background:#101722;color:white}button{background:#2563eb;color:white;border:0;border-radius:6px}nav{line-height:2.5}label{display:block;margin:8px 0}</style><h1>SmartPanel Admin</h1><nav><a href="/">Dashboard</a> · <a href="/calendar">Calendario</a> · <a href="/weather">Meteo</a> · <a href="/settings">Configurazione</a> · <a href="/visual">Layout visuale</a> · <a href="/devices">Device Manager</a> · <a href="/backup">Backup</a> · <a href="/system">Sistema</a> · <a href="/edit?file=config.yaml">YAML</a> · <a href="/edit?file=layout.yaml">Layout</a> · <a href="/edit?file=devices.yaml">Dispositivi</a></nav>'+body+'</html>',status)
        def do_GET(self):
            """Gestisce le route GET dell'interfaccia web (dashboard, editor, export, stato)."""
            if not self.allowed(): return
            u=urlsplit(self.path); q=parse_qs(u.query)
            try:
                if u.path=='/layout.js':
                    payload=(root/'services/layout.js').read_bytes(); self.send_response(200); self.send_header('Content-Type','application/javascript'); self.send_header('Content-Length',str(len(payload))); self.end_headers(); self.wfile.write(payload)
                elif u.path=='/settings':
                    obj=yaml.safe_load((root/'config.yaml').read_text()); self.page('<h2>Impostazioni</h2>'+''.join('<h3>'+k+'</h3>'+config_form(obj,k,form) for k in ('display','calendar','weather','mqtt','web','power'))+'<p>Il comune selezionato nell’app prevale sulle coordinate YAML.</p>')
                elif u.path=='/visual': self.page(layout_form(yaml.safe_load((root/'layout.yaml').read_text()),form))
                elif u.path=='/devices': self.page(device_form(yaml.safe_load((root/'devices.yaml').read_text()),form))
                elif u.path=='/backup': self.page('<h2>Backup configurazioni</h2><p>Include password MQTT; custodire il file.</p><a href="/export">Scarica JSON</a>'+form('/import','<textarea name="content" placeholder="Incolla JSON esportato"></textarea><button>Ripristina configurazioni</button>')+form('/restart','<label><input type="checkbox" name="confirm" value="yes" required> Confermo riavvio applicazione</label><button>Riavvia</button>'))
                elif u.path=='/system': self.page('<h2>Alimentazione sistema</h2>'+form('/system','<select name="operation"><option value="reboot">Riavvia Raspberry Pi</option><option value="poweroff">Spegni Raspberry Pi</option></select><label><input type="checkbox" name="confirm" value="yes" required> Confermo</label><button>Esegui</button>'))
                elif u.path=='/export':
                    payload=json.dumps({n:(root/n).read_text() for n in FILES},ensure_ascii=False).encode(); self.send_response(200); self.send_header('Content-Type','application/json'); self.send_header('Content-Disposition','attachment; filename="smartpanel-config.json"'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(payload))); self.end_headers(); self.wfile.write(payload)
                elif u.path=='/edit':
                    n=q.get('file',[''])[0]
                    if n not in FILES: raise ValueError('File non consentito')
                    self.page('<h2>'+esc(n)+'</h2><p>Salvataggio con backup. Riavvia SmartPanel per applicare.</p>'+form('/save',f'<input type="hidden" name="file" value="{n}"><textarea name="content">{esc((root/n).read_text())}</textarea><button>Salva</button>')+form('/restore',f'<input type="hidden" name="file" value="{n}"><button>Ripristina ultimo backup</button>'))
                elif u.path=='/calendar':
                    body='<h2>Calendari Google</h2>'+form('/sync','<button>Sincronizza ora</button>')
                    for c,on in calendar.settings(): body+=form('/toggle',f'<input type="hidden" name="key" value="{esc(c["key"])}">{esc(c.get("name",c.get("summary",c["key"])))} <button>{"Disattiva" if on else "Attiva"}</button>')
                    self.page(body)
                elif u.path=='/weather':
                    with weather.lock: results,status=weather.search_state; location=weather.config.get('location','Milano')
                    body='<h2>Meteo: '+esc(location)+'</h2>'+form('/search','<input name="query" required maxlength="80" placeholder="Comune"><button>Cerca</button>')+'<p>'+esc(status)+' · <a href="/weather">Aggiorna risultati</a></p>'
                    for i,r in enumerate(results): body+=form('/select',f'<input type="hidden" name="result" value="{esc(json.dumps(r))}">{esc(r["name"])} – {esc(r.get("admin2",""))} {esc(r.get("admin1",""))} <button>Seleziona</button>')
                    self.page(body)
                elif u.path=='/':
                    self.page('<h2>Stato servizi</h2><section>Google: '+esc(calendar.snapshot()[1])+'<br>Meteo: '+esc(weather.snapshot()[1])+'<br>MQTT: '+esc(mqtt.snapshot()[0])+'</section><p>Le modifiche ai file YAML richiedono il riavvio manuale. Calendari e comune sono applicati subito.</p>')
                else: self.page('Pagina non trovata',404)
            except Exception as e: self.page(esc(type(e).__name__)+': '+esc(e),400)
        def do_POST(self):
            """Valida CSRF e payload, salva le modifiche con backup/rollback ed esegue le azioni richieste."""
            if not self.allowed(): return
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=262144: raise ValueError('Dimensione richiesta non valida')
                p={k:v[0] for k,v in parse_qs(self.rfile.read(size).decode(),keep_blank_values=True).items()}
                if not hmac.compare_digest(p.get('csrf',''),csrf): self.page('Richiesta non autorizzata',403); return
                action=self.path; dest='/'
                if action in ('/settings-save','/device-save','/device-delete','/layout-save','/import'):
                    changes={}
                    if action=='/import':
                        changes=json.loads(p['content']);
                        if set(changes)!=set(FILES): raise ValueError('Backup non valido')
                    elif action=='/layout-save': changes['layout.yaml']=yaml.safe_dump(json.loads(p['content']),allow_unicode=True,sort_keys=False); dest='/visual'
                    elif action=='/settings-save':
                        n='config.yaml'; obj=yaml.safe_load((root/n).read_text()); section=p.pop('section'); allowed={'display':'width height rotation fps driver touch_rotate','calendar':'timezone refresh_interval','weather':'location latitude longitude timezone refresh_interval','mqtt':'enabled host port username password tls subscriptions','web':'enabled bind port','power':'enabled day_brightness night_brightness night_start night_end idle_seconds night_fps'}
                        for k in allowed[section].split():
                            v=p[k]; obj.setdefault(section,{})[k]=int(v) if k in ('width','height','rotation','fps','refresh_interval','port','day_brightness','night_brightness','idle_seconds','night_fps') else float(v) if k in ('latitude','longitude') else v=='true' if k in ('enabled','tls','touch_rotate') else json.loads(v) if k=='subscriptions' else v
                        changes[n]=yaml.safe_dump(obj,allow_unicode=True,sort_keys=False); dest='/settings'
                    else:
                        n='devices.yaml'; obj=yaml.safe_load((root/n).read_text()); items=obj['devices']; i=int(p.pop('index')); p.pop('csrf',None)
                        if action=='/device-delete':
                            if not 0<=i<len(items): raise ValueError('Indice non valido')
                            items.pop(i)
                        else:
                            if not -1<=i<len(items): raise ValueError('Indice non valido')
                            d=dict(items[i]) if i>=0 else {}
                            for k,v in p.items():
                                if k not in ("id","name","room","type","topic","state_topic","command_topic","path","unit","precision","scale","offset","stale_after","on_value","off_value","command_template","min","max","snapshot_url"): raise ValueError("Campo non valido")
                                if not v: d.pop(k,None)
                                else: d[k]=float(v) if k in ('scale','offset','min','max','stale_after') else int(v) if k=='precision' else v
                            if not d.get('id') or not d.get('name'): raise ValueError('ID e nome obbligatori')
                            if i<0: items.append(d)
                            else: items[i]=d
                        changes[n]=yaml.safe_dump(obj,allow_unicode=True,sort_keys=False); dest='/devices'
                    for n,content in changes.items(): validate(n,yaml.safe_load(content),root)
                    old={n:(root/n).read_text() for n in changes}
                    for n,content in old.items(): atomic(data/(n+'.bak'),content)
                    try:
                        for n,content in changes.items(): atomic(root/n,content)
                    except Exception:
                        for n,content in old.items(): atomic(root/n,content)
                        raise
                elif action=='/system':
                    if p.get('confirm')!='yes': raise ValueError('Conferma obbligatoria')
                    system_action(p.get('operation')); self.page('Operazione richiesta'); return
                elif action=='/restart':
                    if p.get('confirm')!='yes' or restart is None: raise ValueError('Riavvio non disponibile')
                    self.page('Riavvio richiesto. Ricarica tra qualche secondo.'); restart.set(); return
                elif action in ('/save','/restore'):
                    n=p['file']; assert n in FILES
                    path=root/n; backup=data/(n+'.bak'); content=p['content'] if action=='/save' else backup.read_text()
                    validate(n,yaml.safe_load(content),root)
                    if action=='/save': atomic(backup,path.read_text())
                    atomic(path,content); dest='/edit?file='+n
                elif action=='/sync': calendar.refresh(); dest='/calendar'
                elif action=='/toggle': calendar.toggle(p['key']); dest='/calendar'
                elif action=='/search': weather.search(p['query'][:80]); dest='/weather'
                elif action=='/select':
                    r=json.loads(p['result'])
                    with weather.lock: valid=r in weather.search_state[0]
                    if not valid or not weather.select(r): raise ValueError('Selezione non valida')
                    dest='/weather'
                else: raise ValueError('Azione sconosciuta')
                self.send_response(303); self.send_header('Location',dest); self.end_headers()
            except Exception as e: self.page('Modifica non applicata: '+esc(type(e).__name__)+': '+esc(e),400)
    server=HTTPServer((settings.get('bind','127.0.0.1'),int(settings.get('port',8080))),Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    print('Web admin:',server.server_address,'password in',key,flush=True)
    return server
