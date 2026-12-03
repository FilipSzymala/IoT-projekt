import unittest
from unittest.mock import patch

import main as room


class OutdoorWeatherTests(unittest.TestCase):
    def setUp(self):
        initial = dict(humidity=55.0, pm25=12.0, temperature=24.0, presence=True)
        self.enterContext(patch.object(room, 'state', initial))
        self.enterContext(patch.object(room, 'manual_until', 0))
        self.enterContext(patch.object(room, 'outdoor', None))
        self.enterContext(patch.object(room, 'weather_received', 0))
        self.enterContext(patch.object(room.time, 'monotonic', return_value=100))
        self.enterContext(patch.object(room.random, 'uniform', return_value=0))
        self.enterContext(patch.object(room.random, 'random', return_value=1))
        self.reading = b'{"active_devices":3,"temperature":14,"humidity":75}'
        room.receive_weather(self.reading)

    def test_weather_moves_only_temperature_and_humidity(self):
        room.advance_room(105)
        self.assertEqual(room.state, dict(humidity=56.2, pm25=12, temperature=23.4, presence=True))

    def test_expired_or_offline_stations_do_not_drive_the_room(self):
        self.assertIsNone(room.fresh_weather(100 + room.WEATHER_TIMEOUT))
        room.receive_weather(b'{"active_devices":0}')
        self.assertIsNone(room.fresh_weather(101))

    def test_manual_scenario_holds_until_its_deadline(self):
        room.manual_until = 108
        before = room.state.copy()
        room.advance_room(107)
        self.assertEqual(room.state, before)
        room.advance_room(108)
        self.assertLess(room.state['temperature'], before['temperature'])

    def test_invalid_data_does_not_refresh_the_previous_sample(self):
        with patch.object(room.time, 'monotonic', return_value=110):
            room.receive_weather(b'{"active_devices":3,"temperature":1,"humidity":200}')
        self.assertIsNone(room.fresh_weather(112))
