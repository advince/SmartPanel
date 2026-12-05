import pygame as pg
from core.widget import BaseWidget
class Widget(BaseWidget):
    """Widget per attivare/disattivare i singoli calendari Google e forzare la sincronizzazione."""
    native_size=(760,305)
    def setup(self,options):
        """Inizializza l'offset di paginazione della lista calendari."""
        self.offset=0
    def scroll(self,delta):
        """Scorre la lista dei calendari di `delta` posizioni."""
        self.offset=max(0,self.offset+delta)
    def render(self,ui,context):
        """Disegna i calendari disponibili con stato, ruolo, colore e pulsante ON/OFF."""
        service=context.service
        ui.card((0,0,760,305))
        ui.text('Gestione calendari',20,10,24)
        ui.button((580,7,160,34),'Sincronizza',service.refresh)
        items=service.settings()
        self.offset=min(self.offset,max(0,len(items)-4))
        if not items: ui.text('Nessun calendario disponibile',20,70,18)
        for i,(c,enabled) in enumerate(items[self.offset:self.offset+4]):
            y=47+i*52
            pg.draw.circle(ui.surface,pg.Color(c['color']),(28,y+17),6)
            ui.text(c['name'][:46],44,y,18)
            role={'freeBusyReader':'Solo disponibilita','reader':'Lettura','writer':'Modifica','owner':'Proprietario'}.get(c['role'],c['role'])
            ui.text((c['account']+' | '+role)[:60],44,y+23,14,'muted')
            ui.button((610,y,125,38),'ON' if enabled else 'OFF',lambda key=c['key']:service.toggle(key),enabled)
        ui.button((20,262,70,32),'<',lambda:self.scroll(-4))
        ui.button((670,262,70,32),'>',lambda:self.scroll(4))
        ui.text(f'{sum(v for c,v in items)}/{len(items)} attivi | {context.status}',380,278,15,'muted',True)
