"""Backlight and idle policy; all hardware access stays in the UI thread."""
import time
from pathlib import Path
from datetime import time as daytime

DEFAULTS=dict(enabled=True,day_brightness=100,night_brightness=15,night_start='22:00',night_end='07:00',idle_seconds=300,night_fps=5)

def validate_power(config):
    """Valida e completa con i default la configurazione di retroilluminazione e standby."""
    c={**DEFAULTS,**config}
    for k in ('day_brightness','night_brightness'):
        if type(c[k]) is not int or not 1<=c[k]<=100: raise ValueError(k+' deve essere 1–100')
    for k in ('night_start','night_end'): daytime.fromisoformat(c[k])
    if type(c['idle_seconds']) is not int or not 0<=c['idle_seconds']<=86400: raise ValueError('idle_seconds non valido')
    if type(c['night_fps']) is not int or not 1<=c['night_fps']<=30: raise ValueError('night_fps non valido')
    return c

class Power:
    """Gestisce modalità giorno/notte/standby e scrittura della luminosità su sysfs."""

    def __init__(self,config,root=Path('/sys/class/backlight')):
        """Valida la configurazione e individua il primo dispositivo backlight in sysfs."""
        self.config=validate_power(config); self.last=time.monotonic(); self.mode='day'; self.override=None; self.applied=None; self.error=''; self.path=None; self.original=None
        for p in sorted(root.glob('*')):
            try:
                self.maximum=int((p/'max_brightness').read_text()); self.original=int((p/'brightness').read_text()); self.path=p/'brightness'; break
            except (OSError,ValueError): continue
    def touch(self):
        """Registra attività utente; se lo schermo era in standby lo risveglia e ritorna True."""
        wake=self.mode=='standby'; self.last=time.monotonic()
        if wake: self.mode='day'; self.applied=None
        return wake
    def update(self,now):
        """Calcola la modalità corrente (day/night/standby) e aggiorna il livello di luminosità."""
        c=self.config; t=now.time(); a=daytime.fromisoformat(c['night_start']); b=daytime.fromisoformat(c['night_end']); night=(a<=t<b if a<b else (t>=a or t<b) if a>b else False)
        mode='night' if night else 'day'
        if not c['enabled']: mode='day'
        elif c['idle_seconds'] and time.monotonic()-self.last>=c['idle_seconds']: mode='standby'
        changed=mode!=self.mode; self.mode=mode
        level=0 if mode=='standby' else self.override if self.override is not None else c[mode+'_brightness']
        if c['enabled'] and level!=self.applied:
            self.applied=level
            if self.path:
                try: self.path.write_text(str(round(self.maximum*level/100))); self.error=''
                except OSError as exc: self.error=str(exc)
        return changed
    def close(self):
        """Ripristina su sysfs la luminosità originale letta all'avvio."""
        if self.path and self.original is not None and self.config['enabled']:
            try: self.path.write_text(str(self.original))
            except OSError: pass
