import os
import sys
import threading
import signal
from pathlib import Path
import time
from datetime import datetime
import yaml

ROOT = Path(__file__).resolve().parent
cfg = yaml.safe_load((ROOT/'config.yaml').read_text())
display = cfg['display']
os.environ['SDL_VIDEODRIVER'] = display['driver']
os.environ['SDL_KMSDRM_DEVICE_INDEX'] = '0'
os.environ['SDL_TOUCH_MOUSE_EVENTS'] = '1'
os.environ['SDL_MOUSE_TOUCH_EVENTS'] = '0'
import pygame as pg
from core.ui import UI
from core.widget import WidgetManager, Context
from services.google_calendar import CalendarService
from services.weather import WeatherService
from services.mqtt_service import MQTTService
from services.device_manager import DeviceManager
from services.extras import Extras
from services.power import Power
from services.lifecycle import notify
from services.web_admin import start as start_web
from widgets.calendar_view import CalendarView
from widgets.system_info import read_system

DAYS = ['Lunedì','Martedì','Mercoledì','Giovedì','Venerdì','Sabato','Domenica']

def main():
    """Punto di ingresso principale: inizializza display, servizi, widget ed esegue il loop UI."""
    pg.display.init()
    pg.font.init()
    screen = pg.display.set_mode((display['width'],display['height']),pg.FULLSCREEN)
    pg.mouse.set_visible(False)
    canvas = pg.Surface((800,480))
    canvas.fill((16,23,34))
    font=pg.font.Font('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',52)
    logo=font.render('SmartPanel',True,(241,245,249))
    canvas.blit(logo,logo.get_rect(center=(400,220)))
    subtitle=pg.font.Font('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20).render('Avvio del sistema  •  v1.0',True,(148,163,184))
    canvas.blit(subtitle,subtitle.get_rect(center=(400,285)))
    splash=pg.transform.rotate(canvas,display.get('rotation',0))
    screen.blit(pg.transform.scale(splash,screen.get_size()),(0,0)); pg.display.flip()
    ui = UI(canvas,cfg['theme'])
    cal = CalendarView()
    service = CalendarService(ROOT, cfg.get("calendar", {}))
    weather = WeatherService(ROOT, cfg.get('weather', {}))
    devices = DeviceManager(yaml.safe_load((ROOT/'devices.yaml').read_text()).get('devices', []))
    mqtt = MQTTService(cfg.get('mqtt', {}), devices)
    mqtt.extras = Extras(ROOT, devices)
    page = 'Home'
    layout = yaml.safe_load((ROOT/'layout.yaml').read_text())
    layouts = {name: layout.get("header", []) + specs for name, specs in layout["pages"].items()}
    manager = WidgetManager(layouts, cfg['theme'])
    def navigate(name):
        """Cambia la pagina attiva se il nome esiste nei layout caricati."""
        nonlocal page
        if name in layouts:
            page = name
    clock = pg.time.Clock()
    last_second = None
    last_info = -60
    info = ('','','')
    running = True
    dirty = True
    rotation = display.get('rotation',0)
    power = Power(cfg.get("power", {}))
    web = None
    restart = threading.Event()
    try:
        try: web = start_web(ROOT, cfg, service, weather, mqtt, restart)
        except Exception as exc: print("Web admin:", exc, flush=True)
        notify("READY=1")
        while running and not restart.is_set():
            notify("WATCHDOG=1")
            woke = False
            for event in pg.event.get():
                if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                    running = False
                pos = None
                if event.type == pg.MOUSEBUTTONDOWN and event.button == 1 and not getattr(event,'touch',False):
                    x,y = event.pos
                    pos = (int(x*800/screen.get_width()),int(y*480/screen.get_height()))
                elif event.type == pg.FINGERDOWN:
                    pos = (int(event.x*800),int(event.y*480))
                if pos is not None:
                    if power.touch(): woke = True; dirty = True
                    if woke: continue
                    x,y = max(0,min(799,pos[0])),max(0,min(479,pos[1]))
                    if display.get('touch_rotate',False): x,y = 799-x,479-y
                    dirty |= ui.click((x,y))
            now = datetime.now()
            dirty |= power.update(now)
            if power.mode == "standby":
                if dirty:
                    screen.fill((0,0,0)); pg.display.flip(); dirty = False
                clock.tick(5)
                continue
            second = now.replace(microsecond=0)
            if second != last_second:
                dirty = True
                last_second = second
            if time.monotonic()-last_info >= 30:
                info = read_system()
                last_info = time.monotonic()
                dirty = True
            events, status = service.snapshot()
            dirty |= manager.update(page, clock.get_time()/1000, Context(now, info, events, status, service, cal, weather, mqtt, power))
            if dirty:
                ui.buttons.clear()
                canvas.fill(ui.color('background'))
                manager.render(page, ui, Context(now, info, events, status, service, cal, weather, mqtt, power), navigate)
                frame = pg.transform.rotate(canvas,rotation) if rotation else canvas
                if frame.get_size()!=screen.get_size():
                    frame = pg.transform.scale(frame,screen.get_size())
                screen.blit(frame,(0,0))
                if power.mode == 'night' and (not power.path or power.error):
                    shade = pg.Surface(screen.get_size()); shade.fill((0,0,0)); shade.set_alpha(round(255*(1-power.config['night_brightness']/100))); screen.blit(shade,(0,0))
                pg.display.flip()
                dirty = False
            clock.tick(min(display.get('fps',10),power.config['night_fps']) if power.mode=='night' else display.get('fps',10))
    finally:
        if web:
            web.shutdown()
            web.server_close()
        mqtt.extras.shutdown()
        mqtt.shutdown()
        weather.shutdown()
        manager.shutdown()
        service.stop.set()
        service.wake.set()
        power.close()
        pg.quit()
    if restart.is_set():
        if os.environ.get("NOTIFY_SOCKET"): sys.exit(75)
        os.execv(sys.executable, [sys.executable, str(ROOT / "main.py")])

if __name__ == '__main__':
    main()
