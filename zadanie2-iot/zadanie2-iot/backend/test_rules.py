import unittest

from rules import automate


class RulesTests(unittest.TestCase):
    def test_humidity_boundaries(self):
        cases = [
            (49.9, False, True),
            (50, False, False),
            (55, False, False),
            (60, False, False),
            (60.1, True, False),
        ]
        for humidity, dry, humidify in cases:
            with self.subTest(humidity=humidity):
                result = automate(dict(humidity=humidity, pm25=12, temperature=24, presence=True))
                self.assertEqual((result['dehumidifier'], result['humidifier']), (dry, humidify))

    def test_purifier_switches_off_at_threshold(self):
        reading = dict(humidity=55, pm25=35.1, temperature=24, presence=True)
        self.assertTrue(automate(reading)['purifier'])
        reading['pm25'] = 35
        self.assertFalse(automate(reading)['purifier'])

    def test_air_conditioning_requires_heat_and_presence(self):
        reading = dict(humidity=55, pm25=12, temperature=28, presence=True)
        self.assertFalse(automate(reading)['ac'])
        reading['temperature'] = 28.1
        self.assertTrue(automate(reading)['ac'])
        reading['presence'] = False
        self.assertFalse(automate(reading)['ac'])

    def test_devices_can_run_together(self):
        reading = dict(humidity=70, pm25=65, temperature=31, presence=True)
        self.assertEqual(automate(reading), dict(dehumidifier=True, humidifier=False, purifier=True, ac=True))
