from core.widget import BaseWidget
class Widget(BaseWidget):
    """Widget calendario mensile che delega il disegno al CalendarView condiviso."""
    native_size=(345,305)
    def render(self,ui,context):
        """Disegna il calendario mensile evidenziando il giorno selezionato e gli eventi."""
        context.selected.draw(ui,(0,0,345,305),context.events)
