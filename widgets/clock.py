from core.widget import BaseWidget
DAYS = ['Lunedì','Martedì','Mercoledì','Giovedì','Venerdì','Sabato','Domenica']
class Widget(BaseWidget):
    """Widget orologio digitale con ora, giorno della settimana e data."""
    native_size = (400,100)
    def render(self, ui, context):
        """Mostra l'orario corrente (HH:MM:SS) e la data formattata in italiano."""
        now=context.now
        ui.text(now.strftime('%H:%M:%S'),0,8,48)
        ui.text(f'{DAYS[now.weekday()]} {now:%d/%m/%Y}',4,69,20,'muted')
