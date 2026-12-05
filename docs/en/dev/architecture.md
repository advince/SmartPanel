# Architecture and widget SDK

The main loop handles input, rendering and watchdog notifications. Background services handle calendar, weather, MQTT and web administration. SQLite and JSON provide local persistence.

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

Create `widgets/example.py`:

```python
from core.widget import BaseWidget

class Widget(BaseWidget):
    native_size = (100, 100)
    def render(self, ui, context):
        ui.surface.fill(ui.color('card'))
```

Add a layout entry with `type: example`. The manager imports `widgets.<type>.Widget`, calls `setup(options)`, `update(dt, context)`, `render(ui, context)`, `on_touch(x,y)` and `shutdown()`. Keep I/O out of rendering; return true from update when redraw is needed. Context exposes now, info, events, status, service, selected, weather, mqtt and power.
