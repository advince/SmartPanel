import math
import pygame as pg
from core.widget import BaseWidget

class Widget(BaseWidget):
    """Widget icona ingranaggio nell'header per accedere alla pagina Impostazioni."""
    native_size = (48, 48)
    def render(self, ui, context):
        """Disegna un'icona ingranaggio vettoriale tramite poligono a 32 vertici."""
        ui.card((0, 0, 48, 48))
        color = ui.color('text')
        points = []
        for i in range(32):
            a = i * math.tau / 32
            r = 17 if i % 4 in (1, 2) else 13
            points.append((round(24+r*math.cos(a)), round(24+r*math.sin(a))))
        pg.draw.polygon(ui.surface, color, points)
        pg.draw.circle(ui.surface, ui.color('card'), (24,24), 6)
