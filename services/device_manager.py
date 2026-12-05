import json
import math
import time
import threading

class DeviceManager:
    """Gestisce configurazione, stato, normalizzazione e invio comandi per i dispositivi MQTT."""

    def __init__(self, specs):
        """Valida le specifiche dei dispositivi e costruisce l'indice per topic di stato."""
        self.lock = threading.Lock()
        self.specs = []
        self.values = {}
        self.pending = {}
        self.errors = {}
        self.publisher = None
        self.by_topic = {}
        ids = set()
        for spec in specs:
            ident = spec['id']
            topic = spec.get('state_topic', spec.get('topic'))
            spec = dict(spec, topic=topic)
            command = spec.get('command_topic')
            if command is not None and (not isinstance(command,str) or not command or any(c in command for c in '+#\x00') or command == topic):
                raise ValueError('Invalid command topic: '+str(ident))
            if ident in ids or not isinstance(topic, str) or not topic or '+' in topic or '#' in topic:
                raise ValueError('Invalid or duplicate device: '+str(ident))
            ids.add(ident)
            self.specs.append(dict(spec))
            self.by_topic.setdefault(topic, []).append(spec)
        self.topics = list(self.by_topic)

    def receive(self, topic, payload):
        """Elabora un payload MQTT in ingresso, applica parsing/scala/normalizzazione e aggiorna lo stato."""
        for spec in self.by_topic.get(topic, ()):
            try:
                value = payload.decode('utf-8')
                if spec.get('path'):
                    value = json.loads(value)
                    for key in spec['path'].split('.'):
                        value = value[key]
                if spec.get('type', 'sensor') in ('sensor','energy'):
                    value = float(value)
                    if not math.isfinite(value): raise ValueError('nonfinite')
                    value = value * float(spec.get('scale', 1)) + float(spec.get('offset', 0))
                    if not math.isfinite(value): raise ValueError('nonfinite')
                    value = f"{value:.{max(0,min(6,int(spec.get('precision',1))))}f}"
                elif spec.get('type') in ('dimmer','rgb','climate','cover'):
                    value = self.normalize(spec, value)
                else:
                    value = str(value)[:100]
                state = (value, time.monotonic())
            except (ValueError, TypeError, KeyError, UnicodeError, OverflowError):
                state = (None, time.monotonic())
            with self.lock:
                self.values[spec['id']] = state
                pending = self.pending.get(spec['id'])
                if pending and state[0] == pending[0]:
                    self.pending.pop(spec['id'], None)
                    self.errors.pop(spec['id'], None)

    def snapshot(self):
        """Restituisce una fotografia thread-safe di tutti i dispositivi con valore e stato (OK/Scaduto/Timeout)."""
        now = time.monotonic()
        with self.lock:
            values = dict(self.values)
            for ident, (_, deadline) in list(self.pending.items()):
                if now >= deadline:
                    self.pending.pop(ident)
                    self.errors[ident] = "Timeout"
            pending = dict(self.pending)
            errors = dict(self.errors)
        result = []
        for spec in self.specs:
            value, ts = values.get(spec['id'], (None, None))
            status = 'Attesa' if ts is None else 'Errore' if value is None else 'Scaduto' if now-ts > float(spec.get('stale_after',300)) else 'OK'
            result.append((spec, value, "In attesa" if spec["id"] in pending else errors.get(spec["id"], status)))
        return result

    @staticmethod
    def normalize(spec, value):
        """Normalizza e valida il valore in base al tipo di dispositivo (climate, cover, dimmer, rgb, switch)."""
        kind = spec.get('type')
        if kind == 'climate':
            n=float(value)
            if not math.isfinite(n) or not float(spec.get('min',16)) <= n <= float(spec.get('max',30)): raise ValueError('range')
            return f'{n:g}'
        if kind == 'cover':
            n=int(value)
            if not 0 <= n <= 100: raise ValueError('range')
            return str(n)
        if kind == 'dimmer':
            n = int(value)
            if not 0 <= n <= 100: raise ValueError('range')
            return str(n)
        if kind == 'rgb':
            v = str(value).upper().lstrip('#')
            if len(v) != 6 or any(c not in '0123456789ABCDEF' for c in v): raise ValueError('RGB')
            return '#'+v
        return str(value)

    def command(self, ident, value):
        """Prepara e pubblica un comando MQTT verso il dispositivo, impostando un timeout di attesa conferma."""
        spec = next((s for s in self.specs if s['id']==ident), None)
        if not spec or not spec.get('command_topic') or not self.publisher: return False
        try:
            expected = self.normalize(spec, value)
            if spec.get('type') == 'switch' and expected not in (str(spec.get('on_value','ON')),str(spec.get('off_value','OFF'))): return False
            payload = expected
            if spec.get('command_template'):
                payload = spec['command_template'].replace('{value}', expected)
            with self.lock:
                if ident in self.pending: return False
                self.errors.pop(ident,None)
                self.pending[ident] = (expected,time.monotonic()+8)
            if self.publisher(spec['command_topic'],payload): return True
            with self.lock:
                self.pending.pop(ident,None)
                self.errors[ident] = 'Invio fallito'
        except (ValueError,TypeError,OverflowError):
            return False
        return False
