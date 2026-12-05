import pygame as pg
from pathlib import Path
from functools import lru_cache

class UI:
    def __init__(self, surface, theme):
        self.surface = surface
        self.theme = theme
        self.fonts = {}
        self.buttons = []

    def color(self, name):
        return pg.Color(self.theme.get(name, name))

    def text(self, value, x, y, size=20, color='text', center=False):
        if size not in self.fonts:
            path = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
            self.fonts[size] = pg.font.Font(str(path) if path.is_file() else None, size)
        image = self.render_text(str(value), size, color)
        rect = image.get_rect(center=(x,y)) if center else image.get_rect(topleft=(x,y))
        self.surface.blit(image, rect)

    @lru_cache(maxsize=256)
    def render_text(self, value, size, color):
        return self.fonts[size].render(value, True, self.color(color))

    def card(self, rect, color='card'):
        pg.draw.rect(self.surface, self.color(color), rect, border_radius=10)

    def button(self, rect, label, action, active=False):
        rect = pg.Rect(rect)
        self.card(rect, 'accent' if active else 'card')
        self.text(label, *rect.center, size=18, center=True)
        self.buttons.append((rect, action))

    def click(self, pos):
        for entry in reversed(self.buttons):
            rect, action = entry[:2]
            if rect.collidepoint(pos):
                action(pos) if len(entry) == 3 else action()
                return True
        return False
