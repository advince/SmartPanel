# Architettura e SDK widget

Il main loop gestisce input, rendering e watchdog. I servizi in background gestiscono calendario, meteo, MQTT e web. SQLite e JSON forniscono persistenza locale.

```mermaid
graph TD
  Touch --> Main[Main loop]
  Main --> Widgets[WidgetManager]
  Widgets --> Context
  Calendar --> Context
  Weather --> Context
  MQTT --> Context
  Calendar --> SQLite
  Web --> YAML
```

Crea `widgets/example.py`:

```python
from core.widget import BaseWidget

class Widget(BaseWidget):
    native_size = (100, 100)
    def render(self, ui, context):
        ui.surface.fill(ui.color('card'))
```

Aggiungi una voce layout con `type: example`. Il manager importa `widgets.<type>.Widget`, chiama `setup(options)`, `update(dt, context)`, `render(ui, context)`, `on_touch(x,y)` e `shutdown()`. Evita I/O nel rendering; update restituisce true quando serve ridisegnare. Context espone now, info, events, status, service, selected, weather, mqtt e power.
