import calendar
import pygame as pg
from datetime import date

MONTHS = ['Gennaio','Febbraio','Marzo','Aprile','Maggio','Giugno','Luglio','Agosto','Settembre','Ottobre','Novembre','Dicembre']

class CalendarView:
    """Modello e renderer condiviso del calendario mensile e del giorno attualmente selezionato."""

    def __init__(self):
        """Imposta mese/anno correnti e seleziona la data odierna."""
        today = date.today()
        self.year, self.month = today.year, today.month
        self.selected = today

    def move(self, delta):
        """Sposta il mese visualizzato avanti o indietro di `delta` mesi."""
        index = self.year * 12 + self.month - 1 + delta
        self.year, month = divmod(index, 12)
        self.month = month + 1

    def draw(self, ui, rect, events=None):
        """Disegna la griglia mensile, i pulsanti mese precedente/successivo e i pallini evento."""
        x,y,w,h = rect
        ui.card(rect)
        ui.button((x+10,y+10,36,32), '<', lambda: self.move(-1))
        ui.button((x+w-46,y+10,36,32), '>', lambda: self.move(1))
        ui.text(f'{MONTHS[self.month-1]} {self.year}', x+w//2,y+26,19,center=True)
        cw = (w-20)//7
        ch = (h-78)//6
        for i, day in enumerate('L M M G V S D'.split()):
            ui.text(day,x+10+i*cw+cw//2,y+60,16,'muted',True)
        for row, week in enumerate(calendar.monthcalendar(self.year,self.month)):
            for col, day in enumerate(week):
                if day:
                    d = date(self.year,self.month,day)
                    r = (x+10+col*cw,y+76+row*ch,cw-2,ch-2)
                    ui.button(r,str(day),lambda d=d: setattr(self,'selected',d),d==self.selected)

                    if events and d in events:
                        pg.draw.circle(ui.surface,ui.color("text"),(r[0]+r[2]//2,r[1]+r[3]-4),2)
