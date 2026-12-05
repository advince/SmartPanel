import pygame as pg
from pathlib import Path
from functools import lru_cache

class UI:
    """Wrapper grafico su una Surface Pygame: gestisce font, colori del tema, disegno e aree cliccabili."""

    def __init__(self, surface, theme):
        """Inizializza il contesto UI associato a una superficie e a un dizionario tema."""
        self.surface = surface
        self.theme = theme
        self.fonts = {}
        self.buttons = []

    def color(self, name):
        """Restituisce un oggetto pg.Color risolvendo prima il nome nel tema."""
        return pg.Color(self.theme.get(name, name))

    def text(self, value, x, y, size=20, color='text', center=False):
        """Disegna una stringa sulla superficie alle coordinate (x, y), opzionalmente centrata."""
        if size not in self.fonts:
            path = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
            self.fonts[size] = pg.font.Font(str(path) if path.is_file() else None, size)
        image = self.render_text(str(value), size, color)
        rect = image.get_rect(center=(x,y)) if center else image.get_rect(topleft=(x,y))
        self.surface.blit(image, rect)

    @lru_cache(maxsize=256)
    def render_text(self, value, size, color):
        """Renderizza e mette in cache la Surface di un testo per evitare ricalcoli a ogni frame."""
        return self.fonts[size].render(value, True, self.color(color))

    def card(self, rect, color='card'):
        """Disegna un riquadro con angoli arrotondati (scheda di sfondo)."""
        pg.draw.rect(self.surface, self.color(color), rect, border_radius=10)

    def button(self, rect, label, action, active=False):
        """Disegna un pulsante con etichetta e registra la callback associata al suo rettangolo."""
        rect = pg.Rect(rect)
        self.card(rect, 'accent' if active else 'card')
        self.text(label, *rect.center, size=18, center=True)
        self.buttons.append((rect, action))

    def click(self, pos):
        """Verifica se pos ricade in un pulsante (dall'ultimo disegnato) ed esegue la relativa azione."""
        for entry in reversed(self.buttons):
            rect, action = entry[:2]
            if rect.collidepoint(pos):
                action(pos) if len(entry) == 3 else action()
                return True
        return False
