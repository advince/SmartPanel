from core.widget import BaseWidget
class Widget(BaseWidget):
    native_size=(345,305)
    def render(self,ui,context):
        context.selected.draw(ui,(0,0,345,305),context.events)
