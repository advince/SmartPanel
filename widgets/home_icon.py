import pygame as pg
from core.widget import BaseWidget
class Widget(BaseWidget):
    """Widget icona casa nell'header per Smart Home con LED di stato connessione MQTT."""
    native_size=(48,48)
    def render(self,ui,context):
        """Disegna l'icona della casa e un indicatore verde/grigio in base allo stato MQTT."""
        ui.card((0,0,48,48))
        c=ui.color('text')
        pg.draw.lines(ui.surface,c,False,[(7,23),(24,9),(41,23)],3)
        pg.draw.lines(ui.surface,c,False,[(12,21),(12,39),(36,39),(36,21)],3)
        pg.draw.rect(ui.surface,c,(21,28,7,11),2)
        status,_,_=context.mqtt.snapshot()
        pg.draw.circle(ui.surface,(74,222,128) if status=='Connesso' else (148,163,184),(40,7),4)
