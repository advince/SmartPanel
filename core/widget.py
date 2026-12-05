from dataclasses import dataclass
import importlib
import pygame as pg

@dataclass
class Context:
    """Contesto condiviso passato ai widget durante update() e render()."""
    now: object
    info: tuple
    events: dict
    status: str
    service: object
    selected: object
    weather: object = None
    mqtt: object = None
    power: object = None

class BaseWidget:
    """Classe base per tutti i widget dell'interfaccia: definisce il ciclo di vita standard."""
    native_size = (100, 100)
    def setup(self, options):
        """Inizializza lo stato del widget con le opzioni provenienti da layout.yaml."""
        pass
    def update(self, dt, context):
        """Aggiorna lo stato logico del widget; ritorna True se serve ridisegnare."""
        return False
    def render(self, ui, context):
        """Disegna il widget sulla propria UI locale."""
        raise NotImplementedError
    def on_touch(self, x, y):
        """Gestisce un tocco che non ha colpito nessun pulsante registrato."""
        return False
    def shutdown(self):
        """Rilascia eventuali risorse allocate dal widget alla chiusura dell'app."""
        pass

class WidgetManager:
    """Carica, aggiorna, renderizza e gestisce gli eventi touch dei widget per ogni pagina."""

    def __init__(self, layouts, theme):
        """Istanzia tutti i widget definiti in layout.yaml validandone nome e rettangolo sul canvas 800x480."""
        from core.ui import UI
        self.pages = {}
        for page, specs in layouts.items():
            self.pages[page] = []
            for spec in specs:
                name = spec['type']
                if not name.isidentifier(): raise ValueError('Invalid widget type: '+name)
                cls = importlib.import_module('widgets.'+name).Widget
                widget = cls()
                widget.setup(spec.get('options', {}))
                rect = pg.Rect(*spec['position'], *spec['size'])
                if rect.width <= 0 or rect.height <= 0 or not pg.Rect(0,0,800,480).contains(rect):
                    raise ValueError('Invalid widget rectangle: '+name)
                surface = pg.Surface(widget.native_size)
                self.pages[page].append((widget, rect, UI(surface, theme), spec.get("navigate")))
    def update(self, page, dt, context):
        """Esegue update() su tutti i widget della pagina corrente e segnala se serve ridisegnare."""
        changed = False
        for widget, _, _, _ in self.pages[page]:
            changed |= bool(widget.update(dt, context))
        return changed
    def render(self, page, ui, context, navigate=None):
        """Renderizza i widget della pagina su superficie locale, li scala sul canvas e registra i tocchi."""
        for widget, rect, local, target in self.pages[page]:
            local.buttons.clear()
            local.surface.fill(ui.color('background'))
            widget.render(local, context)
            w,h = widget.native_size
            image = local.surface if (w,h)==rect.size else pg.transform.scale(local.surface,rect.size)
            ui.surface.blit(image,rect)
            def touch(pos, widget=widget, rect=rect, local=local, w=w,h=h):
                """Converte le coordinate del canvas in coordinate locali del widget e gestisce il click."""
                x=(pos[0]-rect.x)*w//rect.width; y=(pos[1]-rect.y)*h//rect.height
                if not local.click((x,y)): widget.on_touch(x,y)
            if target and navigate:
                ui.buttons.append((rect, lambda target=target: navigate(target)))
            else:
                ui.buttons.append((rect, touch, True))
    def shutdown(self):
        """Chiama shutdown() su tutti i widget di tutte le pagine."""
        for items in self.pages.values():
            for widget, _, _, _ in items: widget.shutdown()
