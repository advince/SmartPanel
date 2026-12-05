import pygame as pg
from html.parser import HTMLParser
from functools import lru_cache

class DescriptionParser(HTMLParser):
    """Converte la descrizione HTML di un evento Google Calendar in testo semplice con a capo ed elenchi."""
    def __init__(self):
        """Inizializza il parser abilitando la conversione delle entità HTML."""
        super().__init__(convert_charrefs=True)
        self.parts=[]
    def handle_data(self,data):
        """Accumula il testo normale incontrato nel documento."""
        self.parts.append(data)
    def handle_starttag(self,tag,attrs):
        """Inserisce interruzioni di riga o punti elenco in corrispondenza dei tag di blocco."""
        if tag in ("br","p","div","li"): self.parts.append("\n" if tag != "li" else "\n• ")
    def handle_endtag(self,tag):
        """Chiude i tag di blocco aggiungendo una nuova riga."""
        if tag in ("p","div","li"): self.parts.append("\n")

@lru_cache(maxsize=16)
def wrap_description(raw,font):
    """Effettua il word-wrap della descrizione HTML entro 360px per il font indicato."""
    parser=DescriptionParser(); parser.feed(raw); parser.close()
    lines=[]
    for paragraph in "".join(parser.parts).splitlines():
        line=""
        for word in paragraph.split():
            candidate=(line+" "+word).strip()
            if font.size(candidate)[0]<=360:
                line=candidate; continue
            if line: lines.append(line); line=""
            for char in word:
                if font.size(line+char)[0]>360 and line:
                    lines.append(line); line=""
                line+=char
        lines.append(line)
    return tuple(lines) if any(lines) else ("Nessuna descrizione",)

from core.widget import BaseWidget
class Widget(BaseWidget):
    """Widget agenda giornaliera con lista appuntamenti paginata e vista dettaglio."""
    native_size=(400,355)
    def setup(self,options):
        """Inizializza offset di scorrimento, evento selezionato e data precedente."""
        self.offset=0; self.detail=None; self.last_selected=None; self.description_offset=0
    def scroll(self,delta):
        """Scorre l'elenco degli appuntamenti mantenendo l'offset non negativo."""
        self.offset=max(0,self.offset+delta)
    def select_event(self,event):
        """Apre o chiude il dettaglio dell'evento azzerando lo scorrimento della descrizione."""
        self.detail=event; self.description_offset=0
    def scroll_description(self,delta):
        """Scorre il testo della descrizione nella vista dettaglio."""
        self.description_offset=max(0,self.description_offset+delta)
    def render(self,ui,context):
        """Disegna la lista degli eventi del giorno selezionato oppure il dettaglio dell'evento scelto."""
        if self.last_selected != context.selected.selected:
            self.offset=0; self.detail=None; self.last_selected=context.selected.selected
        daily=context.events.get(context.selected.selected,())
        if self.detail is not None and self.detail not in daily: self.detail=None
        self.offset=min(self.offset,max(0,len(daily)-6))
        ui.card((0,0,400,355))
        if self.detail:
            e=self.detail
            for i,key in enumerate(('title','calendar','location','start')):
                value=str(e.get(key) or '')
                if key=='start': value='Tutto il giorno' if e.get('all_day') else value[:16].replace('T',' ')
                ui.text(value[:40],20,12+i*24,16)
            ui.text('Descrizione',20,112,16,'muted')
            ui.text('',20,136,15)
            lines=wrap_description(str(e.get('description') or ''),ui.fonts[15])
            count=8
            self.description_offset=min(self.description_offset,max(0,len(lines)-count))
            for i,line in enumerate(lines[self.description_offset:self.description_offset+count]):
                ui.text(line,20,136+i*20,15)
            ui.button((20,307,120,32),'Indietro',lambda:self.select_event(None))
            if self.description_offset>0:
                ui.button((220,307,70,32),'Su',lambda:self.scroll_description(-count))
            if self.description_offset+count<len(lines):
                ui.button((310,307,70,32),'Giu',lambda:self.scroll_description(count))
        else:
            if not daily: ui.text('Nessun appuntamento',20,130,18)
            for i,e in enumerate(daily[self.offset:self.offset+6]):
                y=15+i*47
                ui.button((20,y,360,44),'',lambda e=e:self.select_event(e))
                pg.draw.rect(ui.surface,pg.Color(e['color']),(20,y+3,4,36))
                ui.text('Tutto il giorno' if e['all_day'] else e['start'][11:16],32,y+2,13,'muted')
                ui.text(e['title'][:30],32,y+18,17)
            if len(daily)>6:
                ui.button((20,310,60,32),'<',lambda:self.scroll(-6))
                ui.button((320,310,60,32),'>',lambda:self.scroll(6))
