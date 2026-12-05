from core.widget import BaseWidget
class Widget(BaseWidget):
    """Widget compatto nell'header che mostra IP locale, temperatura CPU e uso RAM."""
    native_size=(260,100)
    def render(self,ui,context):
        """Visualizza le metriche di sistema lette periodicamente in `context.info`."""
        info=context.info
        ui.text(info[0],50,25,20)
        ui.text(f'CPU {info[1]} | RAM {info[2]}',0,57,16,'muted')
