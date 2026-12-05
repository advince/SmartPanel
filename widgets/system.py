from core.widget import BaseWidget
class Widget(BaseWidget):
    """Widget pagina Sistema con informazioni estese su rete, CPU e memoria."""
    native_size=(760,305)
    def render(self,ui,context):
        """Disegna la scheda riassuntiva con etichette e valori di `context.info`."""
        ui.card((0,0,760,305))
        ui.text('Informazioni di sistema',20,20,26)
        for i,(label,value) in enumerate(zip(['Indirizzo IP','Temperatura CPU','RAM utilizzata'],context.info)):
            ui.text(f'{label}: {value}',20,75+i*48,23)
