import html,json
from services.power import DEFAULTS

def e(v):
    """Esegue l'escape HTML (inclusi gli apici) di un valore."""
    return html.escape(str(v),quote=True)
def field(k,v='',kind='text'):
    """Genera un campo input HTML con label."""
    return f'<label>{e(k)} <input name="{e(k)}" type="{kind}" value="{e(v)}"></label>'
def config_form(cfg,section,form):
    """Costruisce il form HTML per modificare una sezione di config.yaml."""
    defaults={'display':dict(width=800,height=480,rotation=0,fps=10,driver='kmsdrm',touch_rotate=False),'calendar':dict(timezone='Europe/Rome',refresh_interval=300),'weather':dict(location='Inverigo',latitude=45.7381,longitude=9.2188,timezone='Europe/Rome',refresh_interval=900),'mqtt':dict(enabled=True,host='192.168.178.110',port=1883,username='',password='',tls=False,subscriptions=[]),'web':dict(enabled=True,bind='127.0.0.1',port=8080)}
    defaults["power"]=dict(DEFAULTS)
    values=defaults[section]; values.update({k:v for k,v in cfg.get(section,{}).items() if k in values})
    body=f'<input type="hidden" name="section" value="{section}">'
    for k,v in values.items():
        if isinstance(v,bool): body+=f'<label>{k} <select name="{k}"><option value="true" {"selected" if v else ""}>Sì</option><option value="false" {"selected" if not v else ""}>No</option></select></label>'
        else: body+=field(k,json.dumps(v) if isinstance(v,list) else v,'password' if k=='password' else 'text')
    return form('/settings-save',body+'<button>Salva</button>')

def device_form(obj,form):
    """Costruisce i form HTML per modificare, aggiungere o eliminare i dispositivi in devices.yaml."""
    body='<h2>Dispositivi</h2>'
    keys=['id','name','room','type','topic','state_topic','command_topic','path','unit','precision','scale','offset','stale_after','on_value','off_value','command_template','min','max','snapshot_url']
    for i,d in list(enumerate(obj['devices']))+[(-1,{})]:
        b=f'<input type="hidden" name="index" value="{i}"><h3>{e(d.get("name","Nuovo dispositivo"))}</h3>'
        for k in keys:
            if k=='type': b+='<label>type <select name="type">'+''.join(f'<option {"selected" if d.get(k,"sensor")==t else ""}>{t}</option>' for t in ('sensor','switch','dimmer','rgb','climate','cover','energy','camera'))+'</select></label>'
            else: b+=field(k,d.get(k,''))
        body+=form('/device-save',b+'<button>Salva</button>')
        if i>=0: body+=form('/device-delete',f'<input type="hidden" name="index" value="{i}"><button>Elimina {e(d.get("id"))}</button>')
    return body

def layout_form(obj,form):
    """Costruisce la pagina HTML dell'editor visuale di layout 800x480."""
    return '<h2>Layout 800 × 480</h2><p>Trascina i widget; usa il quadratino in basso a destra per ridimensionare. Le intestazioni sono condivise.</p><select id="page"></select><div id="stage" style="position:relative;width:100%;aspect-ratio:5/3;background:#101722;touch-action:none"></div>'+form('/layout-save',f'<textarea hidden id="layoutdata" name="content">{e(json.dumps(obj))}</textarea><button>Salva layout</button>')+'<script src="/layout.js"></script>'
