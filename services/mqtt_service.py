import threading
import time
from collections import OrderedDict

class MQTTService:
    """Client MQTT asincrono (paho-mqtt) che riceve messaggi, aggiorna i dispositivi e pubblica comandi."""

    def __init__(self, config, devices=None):
        """Configura il client MQTT, le sottoscrizioni e avvia il loop di rete in background."""
        self.devices = devices
        if devices: devices.publisher = self.publish
        self.config = config
        self.host = str(config.get('host', '192.168.178.110'))
        self.port = int(config.get('port', 1883))
        self.lock = threading.Lock()
        self.messages = OrderedDict()
        self.status = 'Connessione...'
        self.total = 0
        self.client = None
        self.filters = list(config.get('subscriptions', ['smartpanel/test/#']))
        if devices:
            self.filters = list(dict.fromkeys(self.filters + devices.topics))
        if not config.get('enabled', True):
            self.status = 'Disabilitato'
            return
        try:
            import paho.mqtt.client as mqtt
            c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2) if hasattr(mqtt, 'CallbackAPIVersion') else mqtt.Client()
            self.client = c
            if config.get('username'):
                c.username_pw_set(config['username'], config.get('password'))
            if config.get('tls', False):
                c.tls_set()
            c.on_connect = self._connect
            c.on_disconnect = self._disconnect
            c.on_message = self._message
            c.reconnect_delay_set(1, 60)
            c.connect_async(self.host, self.port, 30)
            c.loop_start()
        except Exception as exc:
            self.status = 'Errore: ' + str(exc)[:65]

    def _connect(self, client, userdata, flags, reason, properties=None):
        """Callback di connessione: aggiorna lo stato e sottoscrive tutti i topic configurati."""
        with self.lock:
            self.status = 'Connesso' if reason == 0 else 'Connessione rifiutata: ' + str(reason)
        if reason == 0:
            for topic in self.filters:
                client.subscribe(topic, qos=0)

    def _disconnect(self, client, userdata, *args):
        """Callback di disconnessione: segnala lo stato di riconnessione."""
        with self.lock:
            self.status = 'Disconnesso - riconnessione'

    def _message(self, client, userdata, msg):
        """Callback di ricezione: inoltra al DeviceManager e conserva gli ultimi 100 topic per la diagnostica."""
        if self.devices and len(msg.payload) <= 65536:
            self.devices.receive(msg.topic, msg.payload)
        with self.lock:
            self.total += 1
            self.messages[msg.topic] = (msg.payload[:512].decode('utf-8', errors='replace'), time.time())
            self.messages.move_to_end(msg.topic)
            while len(self.messages) > 100:
                self.messages.popitem(last=False)

    def snapshot(self):
        """Restituisce stato connessione, contatore totale messaggi e ultimi topic in ordine inverso."""
        with self.lock:
            return self.status, self.total, list(reversed(self.messages.items()))

    def publish(self, topic, payload):
        """Pubblica un messaggio MQTT con QoS 1 se il client è connesso."""
        if self.client is None or not self.client.is_connected(): return False
        try:
            return self.client.publish(topic, payload, qos=1, retain=False).rc == 0
        except Exception:
            return False

    def shutdown(self):
        """Disconnette il client MQTT e arresta il thread di rete."""
        if self.client is not None:
            self.client.disconnect()
            self.client.loop_stop()
