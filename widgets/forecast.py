from core.widget import BaseWidget
from widgets.weather import icon,number
from datetime import date
class Widget(BaseWidget):
    """Widget previsioni meteo a 5 giorni con dettagli correnti e pulsante di aggiornamento."""
    native_size=(760,305)
    def render(self,ui,context):
        """Renderizza i dati meteo attuali e le schede dei prossimi 5 giorni."""
        data,status=context.weather.snapshot()
        data=data or {}; c=data.get('current',{}); d=data.get('daily',{})
        ui.card((0,0,760,305))
        ui.text(str(context.weather.config.get('location','Milano'))[:35],15,10,24)
        ui.button((610,8,135,34),'Aggiorna',context.weather.wake.set)
        ui.text(f"Percepita {number(c.get('apparent_temperature'),'°C')}   Umidità {number(c.get('relative_humidity_2m'),'%')}   Vento {number(c.get('wind_speed_10m'),' km/h')}",15,48,18)
        for i,day in enumerate(d.get('time',[])[:5]):
            x=10+i*150
            def val(k):
                """Estrae in sicurezza il valore del giorno `i` dalla lista giornaliera `k`."""
                a=d.get(k,[]); return a[i] if i<len(a) else None
            ui.card((x,85,140,175),'background')
            label=['Lun','Mar','Mer','Gio','Ven','Sab','Dom'][date.fromisoformat(day).weekday()]
            ui.text(label+' '+day[8:10],x+70,105,19,center=True)
            icon(ui,x+70,145,val('weather_code'))
            ui.text(number(val('temperature_2m_max'),'°')+' / '+number(val('temperature_2m_min'),'°'),x+70,195,22,center=True)
            ui.text('Pioggia '+number(val('precipitation_probability_max'),'%'),x+70,230,15,center=True)
        ui.text(f"Open-Meteo | {status} | {c.get('time','--')}",15,277,15,'muted')
