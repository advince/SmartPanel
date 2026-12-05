from core.widget import BaseWidget
DAYS = ['Lunedì','Martedì','Mercoledì','Giovedì','Venerdì','Sabato','Domenica']
class Widget(BaseWidget):
    native_size = (400,100)
    def render(self, ui, context):
        now=context.now
        ui.text(now.strftime('%H:%M:%S'),0,8,48)
        ui.text(f'{DAYS[now.weekday()]} {now:%d/%m/%Y}',4,69,20,'muted')
