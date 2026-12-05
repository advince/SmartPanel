from core.widget import BaseWidget
from datetime import datetime
import pygame as pg
import io

class Widget(BaseWidget):
    """Widget Smart Home: griglia dispositivi MQTT, diagnostica messaggi e dettagli camera/energia."""
    native_size = (760,355)
    def setup(self, options):
        """Inizializza paginazione, flag vista diagnostica e dispositivo selezionato per i dettagli."""
        self.offset = 0
        self.diagnostic = False
        self.detail = None
    def render(self, ui, context):
        """Smista il rendering tra vista dettaglio, dashboard dispositivi e diagnostica MQTT."""
        if self.detail is not None:
            return self.show_detail(ui,context)
        if not self.diagnostic:
            return self.dashboard(ui, context)
        mqtt = context.mqtt
        status, total, messages = mqtt.snapshot()
        ui.card((0,0,760,355))
        ui.text('Diagnostica MQTT',15,10,24)
        ui.button((285,8,115,32),'Dispositivi',self.toggle)
        ui.text(status,410,15,16, 'text' if status == 'Connesso' else 'muted')
        ui.text(f'{mqtt.host}:{mqtt.port} | Messaggi: {total} | Topic: {len(messages)}',15,45,17,'muted')
        self.offset = min(self.offset,max(0,len(messages)-5))
        if not messages:
            ui.text('In attesa di messaggi MQTT...',15,105,20)
            ui.text('Topic: '+', '.join(mqtt.filters)[:75],15,145,16,'muted')
        for i,(topic,(payload,ts)) in enumerate(messages[self.offset:self.offset+5]):
            y=76+i*47
            ui.text(topic[:65],15,y,16)
            ui.text(' '.join(payload.split())[:72],15,y+20,15,'muted')
            ui.text(datetime.fromtimestamp(ts).strftime('%H:%M:%S'),660,y,14,'muted')
        if self.offset:
            ui.button((15,315,100,32),'Su',lambda: self.move(-5))
        if self.offset+5<len(messages):
            ui.button((645,315,100,32),'Giu',lambda: self.move(5))
    def move(self, delta):
        """Aggiorna l'offset di paginazione mantenendolo >= 0."""
        self.offset=max(0,self.offset+delta)

    def toggle(self):
        """Alterna tra la dashboard dispositivi e la lista messaggi MQTT di diagnostica."""
        self.diagnostic = not self.diagnostic
        self.offset = 0

    def dashboard(self, ui, context):
        """Disegna le schede dei dispositivi MQTT (6 per pagina) con i relativi controlli."""
        mqtt = context.mqtt
        status, _, _ = mqtt.snapshot()
        items = mqtt.devices.snapshot() if mqtt.devices else []
        ui.card((0,0,760,355))
        ui.text('Dispositivi',15,10,24)
        ui.text(status[:32],240,15,16,'muted')
        ui.button((605,8,140,32),'Diagnostica',self.toggle)
        self.offset = min(self.offset, max(0, ((len(items)-1)//6)*6))
        for i,(spec,value,state) in enumerate(items[self.offset:self.offset+6]):
            x=12+(i%3)*249; y=52+(i//3)*125
            ui.card((x,y,240,116),'background')
            ui.text(str(spec.get('name',spec['id']))[:23],x+10,y+8,17)
            ui.text(str(spec.get('room',''))[:26],x+10,y+30,14,'muted')
            ui.text((str(value)[:13]+' '+str(spec.get('unit',''))[:8]) if value is not None else '--',x+10,y+51,24)
            kind = spec.get('type')
            enabled = status == 'Connesso' and state != 'In attesa' and spec.get('command_topic')
            ui.text(state if status=='Connesso' else 'Offline',x+10,y+88,14,'muted')
            def cmd(v, ident=spec['id']):
                """Invia un comando MQTT per il dispositivo specificato."""
                mqtt.devices.command(ident,v)
            if enabled and kind == 'switch':
                on, off = str(spec.get('on_value','ON')), str(spec.get('off_value','OFF'))
                ui.button((x+120,y+47,52,32),'ON',lambda f=cmd,v=on:f(v),value==on)
                ui.button((x+178,y+47,52,32),'OFF',lambda f=cmd,v=off:f(v),value==off)
            elif enabled and kind == 'dimmer' and value is not None:
                n=int(value)
                ui.button((x+125,y+47,48,32),'-',lambda f=cmd,v=max(0,n-10):f(v))
                ui.button((x+181,y+47,48,32),'+',lambda f=cmd,v=min(100,n+10):f(v))
            elif enabled and kind in ('climate','cover'):
                if value is not None:
                    n=float(value); step=0.5 if kind=='climate' else 10
                    lo=float(spec.get('min',16)) if kind=='climate' else 0
                    hi=float(spec.get('max',30)) if kind=='climate' else 100
                    ui.button((x+125,y+47,48,32),'-',lambda f=cmd,v=max(lo,n-step):f(v))
                    ui.button((x+181,y+47,48,32),'+',lambda f=cmd,v=min(hi,n+step):f(v))
            elif kind in ('energy','camera'):
                ui.button((x+120,y+78,110,30),'Dettagli',lambda s=spec:self.open_detail(mqtt,s))
            elif enabled and kind == 'rgb':
                for j,(label,v) in enumerate([('R','#FF0000'),('G','#00FF00'),('B','#0000FF'),('W','#FFFFFF')]):
                    ui.button((x+91+j*35,y+80,33,30),label,lambda f=cmd,v=v:f(v),value==v)
        if not items: ui.text('Nessun dispositivo configurato',15,100,20)
        if self.offset: ui.button((15,315,100,32),'Su',lambda:self.move(-6))
        if self.offset+6<len(items): ui.button((645,315,100,32),'Giu',lambda:self.move(6))

    def open_detail(self,mqtt,spec):
        """Apre la vista dettaglio di un dispositivo camera/energy e richiede uno snapshot se camera."""
        self.detail=spec
        if spec.get('type')=='camera': mqtt.extras.snapshot(spec)
    def show_detail(self,ui,context):
        """Mostra lo snapshot JPEG della telecamera o il grafico 24h del sensore energetico."""
        spec=self.detail; ex=context.mqtt.extras; ident=spec['id']
        ui.card((0,0,760,355)); ui.text(spec.get('name',ident),15,10,24)
        ui.button((620,8,125,32),'Indietro',lambda:setattr(self,'detail',None))
        if spec.get('type')=='camera':
            ui.button((480,8,130,32),'Aggiorna',lambda:ex.snapshot(spec))
            with ex.lock: data,status=ex.images.get(ident,(None,'Attesa'))
            if data:
                try:
                    if getattr(self,'last_image',None) is not data:
                        im=pg.image.load(io.BytesIO(data)); w,h=im.get_size(); scale=min(730/w,295/h); self.image=pg.transform.scale(im,(max(1,int(w*scale)),max(1,int(h*scale)))); self.last_image=data
                    ui.surface.blit(self.image,(15,50))
                except Exception: ui.text('JPEG non valido',15,60,18)
            else: ui.text(status,15,60,18)
        else:
            with ex.lock: rows=list(ex.history.get(ident,[]))
            ui.text('Ultime 24 ore',15,50,18)
            if len(rows)<2: ui.text('In attesa di campioni',15,100,18); return
            low=min(v for t,v in rows); high=max(v for t,v in rows); span=max(1e-9,high-low); duration=max(1,rows[-1][0]-rows[0][0])
            pts=[(int(30+690*(t-rows[0][0])/duration),int(305-210*(v-low)/span)) for t,v in rows]
            pg.draw.lines(ui.surface,ui.color('accent'),False,pts,2)
            ui.text(f'Min {low:g} / Max {high:g} '+spec.get('unit',''),30,320,16)
