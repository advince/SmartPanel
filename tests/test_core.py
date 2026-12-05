import unittest
from datetime import datetime, date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zoneinfo import ZoneInfo
import yaml
from services.device_manager import DeviceManager
from services.power import Power, validate_power
from services.google_calendar import index_events
from services.web_admin import validate
from services.lifecycle import system_action

ROOT = Path(__file__).resolve().parents[1]

class ConfigTests(unittest.TestCase):
    def test_release_configs(self):
        for name in ('config.yaml', 'layout.yaml', 'devices.yaml'):
            with self.subTest(name=name):
                validate(name, yaml.safe_load((ROOT/name).read_text()), ROOT)
    def test_invalid_power(self):
        with self.assertRaises(ValueError):
            validate_power({'night_brightness': 101})
    def test_invalid_layout(self):
        with self.assertRaises(ValueError):
            validate('layout.yaml', {'pages': {'Home': [{'type':'clock','position':[790,0],'size':[20,20]}]}}, ROOT)

class DeviceTests(unittest.TestCase):
    def test_json_sensor(self):
        d = DeviceManager([dict(id='t', topic='test/t', path='data.temp', scale=0.1)])
        d.receive('test/t', b'{"data":{"temp":235}}')
        self.assertEqual(d.snapshot()[0][1:], ('23.5','OK'))
        d.receive('test/t', b'bad')
        self.assertEqual(d.snapshot()[0][1:], (None,'Errore'))
    def test_command_feedback(self):
        d = DeviceManager([dict(id='s',type='switch',state_topic='s/state',command_topic='s/set')])
        sent=[]
        d.publisher=lambda t,v: sent.append((t,v)) or True
        self.assertTrue(d.command('s','ON'))
        self.assertEqual(sent,[('s/set','ON')])
        self.assertEqual(d.snapshot()[0][2],'In attesa')
        d.receive('s/state',b'ON')
        self.assertEqual(d.snapshot()[0][1:],('ON','OK'))
    def test_timeout(self):
        d=DeviceManager([dict(id='s',type='switch',state_topic='s/state',command_topic='s/set')])
        d.publisher=lambda *args: True
        with patch('services.device_manager.time.monotonic',return_value=10):
            self.assertTrue(d.command('s','ON'))
        with patch('services.device_manager.time.monotonic',return_value=19):
            self.assertEqual(d.snapshot()[0][2],'Timeout')
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            DeviceManager([dict(id='x',topic='a'),dict(id='x',topic='b')])

class PowerTests(unittest.TestCase):
    def test_schedule_standby_wake_restore(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'fake'; p.mkdir()
            (p/'max_brightness').write_text('100')
            b=p/'brightness'; b.write_text('70')
            with patch('services.power.time.monotonic',return_value=0):
                power=Power({'idle_seconds':15},Path(tmp))
                power.update(datetime(2026,12,5,23))
                self.assertEqual((power.mode,b.read_text()),('night','15'))
            with patch('services.power.time.monotonic',return_value=16):
                power.update(datetime(2026,12,5,23))
                self.assertEqual((power.mode,b.read_text()),('standby','0'))
                self.assertTrue(power.touch())
                power.update(datetime(2026,12,5,23))
                self.assertEqual(b.read_text(),'15')
            power.close()
            self.assertEqual(b.read_text(),'70')

class CalendarTests(unittest.TestCase):
    def test_exclusive_end(self):
        e=dict(all_day=True,start='2026-12-05',end='2026-12-07')
        result=index_events([e],ZoneInfo('Europe/Rome'))
        self.assertEqual(set(result),{date(2026,12,5),date(2026,12,6)})
    def test_midnight_end(self):
        e=dict(all_day=False,start='2026-12-05T22:00:00+01:00',end='2026-12-06T00:00:00+01:00')
        self.assertEqual(set(index_events([e],ZoneInfo('Europe/Rome'))),{date(2026,12,5)})

class LifecycleTests(unittest.TestCase):
    @patch('services.lifecycle.subprocess.run')
    def test_allowlist(self, run):
        with self.assertRaises(ValueError): system_action('halt')
        run.assert_not_called()
        system_action('reboot')
        run.assert_called_once_with(['/usr/bin/sudo','-n','/usr/bin/systemctl','reboot'],check=True,timeout=10)
