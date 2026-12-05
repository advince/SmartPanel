from core.widget import BaseWidget
from services.lifecycle import system_action
from widgets.calendar_settings import Widget as CalendarSettings

class Widget(BaseWidget):
    """Widget impostazioni multi-schermata (calendari, meteo con tastiera virtuale, energia, sistema)."""
    native_size=(760,305)
    def setup(self, options):
        """Inizializza sottomenu attivo, sotto-widget calendari, query meteo ed eventuali errori."""
        self.mode='menu'; self.cal=CalendarSettings(); self.cal.setup(options)
        self.query=''; self.offset=0; self.error=''
    def set_mode(self, mode):
        """Cambia sottomenu azzerando l'eventuale messaggio di errore."""
        self.mode=mode; self.error=''
    def add(self, char):
        """Aggiunge un carattere alla ricerca comune limitandola a 40 caratteri."""
        self.query=(self.query+char)[:40]
    def search(self, weather):
        """Avvia la ricerca del comune tramite WeatherService e passa alla vista risultati."""
        self.offset=0; weather.search(self.query); self.set_mode('results')
    def select(self, weather, result):
        """Salva il comune selezionato e torna alla schermata meteo, mostrando errore se fallisce."""
        if weather.select(result): self.set_mode('weather')
        else: self.error='Errore salvataggio: riprova'
    def execute_action(self):
        """Esegue l'azione di sistema confermata (poweroff/reboot) catturando eventuali errori."""
        try: system_action(self.mode)
        except Exception as exc: self.error=str(exc)
    def render(self, ui, context):
        """Renderizza la schermata corrispondente allo stato `self.mode` corrente."""
        w=context.weather
        if self.mode=='calendar':
            self.cal.render(ui,context)
            # Back button replaces unused middle status area at top.
            ui.button((350,7,125,34),'Indietro',lambda:self.set_mode('menu'))
            return
        ui.card((0,0,760,305))
        if self.mode=='menu':
            ui.text('Impostazioni',20,12,24)
            ui.button((20,65,350,90),'Calendari Google',lambda:self.set_mode('calendar'))
            ui.button((390,65,350,90),'Meteo',lambda:self.set_mode('weather'))
            ui.button((20,170,350,90),'Display e energia',lambda:self.set_mode('power'))
            ui.button((390,170,350,90),'Sistema',lambda:self.set_mode('system'))
        elif self.mode=='system':
            ui.text('Alimentazione sistema',20,12,24)
            ui.button((610,8,130,38),'Indietro',lambda:self.set_mode('menu'))
            ui.button((20,80,350,65),'Spegni',lambda:self.set_mode('poweroff'))
            ui.button((390,80,350,65),'Riavvia',lambda:self.set_mode('reboot'))
        elif self.mode in ('poweroff','reboot'):
            ui.text('Confermare '+('spegnimento' if self.mode=='poweroff' else 'riavvio')+'?',20,20,24)
            ui.button((20,100,350,65),'Annulla',lambda:self.set_mode('system'))
            ui.button((390,100,350,65),'Conferma',self.execute_action)
            ui.text(self.error[:85],20,190,16,'muted')
        elif self.mode=='power':
            p=context.power
            ui.text('Display e energia',20,12,24)
            ui.button((610,8,130,38),'Indietro',lambda:self.set_mode('menu'))
            ui.text('Luminosità temporanea',20,65,20)
            for i,v in enumerate((15,30,60,100)):
                ui.button((20+i*180,105,165,55),str(v)+'%',lambda v=v:setattr(p,'override',v),p.override==v)
            ui.button((20,175,350,55),'Automatico',lambda:setattr(p,'override',None))
            ui.text('Modalità: '+p.mode,20,245,18)
            if p.error or not p.path: ui.text('Retroilluminazione non accessibile',20,272,16,'muted')
        elif self.mode=='weather':
            ui.text('Località meteo',20,12,24)
            ui.button((610,8,130,38),'Indietro',lambda:self.set_mode('menu'))
            ui.text('Comune attuale: '+str(w.config.get('location','Milano')),20,75,24)
            ui.text(f"{w.key()[0]:.4f}, {w.key()[1]:.4f}",20,112,18,'muted')
            ui.button((20,175,350,60),'Cerca comune',lambda:self.set_mode('keyboard'))
        elif self.mode=='keyboard':
            ui.text('Cerca comune italiano',20,8,22)
            ui.button((610,5,130,35),'Indietro',lambda:self.set_mode('weather'))
            ui.card((15,46,730,40),'background'); ui.text(self.query or 'Inserisci il nome',25,54,22)
            for row, keys in enumerate(('QWERTYUIOP','ASDFGHJKL','ZXCVBNM')):
                for i,char in enumerate(keys):
                    ui.button((15+(10-len(keys))*35+i*73,94+row*48,68,43),char,lambda c=char:self.add(c))
            ui.button((15,242,100,48),'Cancella',lambda:setattr(self,'query',''))
            ui.button((120,242,95,48),'⌫',lambda:setattr(self,'query',self.query[:-1]))
            ui.button((220,242,300,48),'Spazio',lambda:self.add(' '))
            ui.button((525,242,220,48),'Cerca',lambda:self.search(w),True)
        elif self.mode=='results':
            results,status=w.search_state
            ui.text(status,20,10,20)
            ui.button((610,5,130,35),'Indietro',lambda:self.set_mode('keyboard'))
            self.offset=min(self.offset,max(0,len(results)-4))
            for i,r in enumerate(results[self.offset:self.offset+4]):
                y=48+i*51
                ui.text(r['name'][:38],20,y,20)
                ui.text(' / '.join(str(r.get(k,'')) for k in ('admin2','admin1') if r.get(k))[:60],20,y+23,14,'muted')
                ui.button((610,y,130,43),'Salva',lambda r=r:self.select(w,r))
            ui.button((20,260,70,35),'<',lambda:setattr(self,'offset',max(0,self.offset-4)))
            ui.button((670,260,70,35),'>',lambda:setattr(self,'offset',min(max(0,len(results)-4),self.offset+4)))
            ui.text(self.error or f'{len(results)} risultati',380,278,15,'muted',True)
