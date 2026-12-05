import pygame as pg
from core.widget import BaseWidget
from services.weather import description

def icon(ui,x,y,code,day=True):
    """Disegna un'icona meteo stilizzata (sole/luna, nuvola, pioggia) dal codice WMO."""
    s=ui.surface
    if code in (0,1,2):
        pg.draw.circle(s,(250,190,60) if day else (190,205,235),(x,y-5),15)
    if code!=0:
        for dx,dy,r in [(-12,5,11),(0,-2,15),(15,5,10)]:
            pg.draw.circle(s,(170,185,200),(x+dx,y+dy),r)
        pg.draw.rect(s,(170,185,200),(x-22,y+4,45,12),border_radius=5)
        if description(code) in ('Pioggia','Temporale','Neve'):
            for dx in (-12,0,12): pg.draw.line(s,(100,190,250),(x+dx,y+20),(x+dx-3,y+28),3)

def number(value,suffix=''):
    """Formatta un valore numerico arrotondato all'intero con suffisso, oppure '--' se assente."""
    return f'{value:.0f}{suffix}' if isinstance(value,(int,float)) else '--'

class Widget(BaseWidget):
    """Widget meteo compatto nell'header con icona, temperatura attuale e stato connessione."""
    native_size=(200,100)
    def render(self,ui,context):
        """Renderizza le condizioni meteo correnti lette da `context.weather`."""
        data,status=context.weather.snapshot()
        c=(data or {}).get('current',{})
        ui.card((0,5,200,90))
        icon(ui,30,38,c.get('weather_code'),c.get('is_day',1))
        ui.text(number(c.get('temperature_2m'),'°C'),65,10,30)
        ui.text(description(c.get('weather_code')),65,47,14)
        ui.text(status,65,68,12,'muted')
