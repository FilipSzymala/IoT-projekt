import math
import random
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class WeatherReading:
    temperature: float
    humidity: float
    pressure: float


class WeatherEnvironment:
    def __init__(self):
        self.temperature = None
        self.humidity = None
        self.pressure = 1013.0

    @staticmethod
    def _clamp(value, minimum, maximum):
        return max(minimum, min(maximum, value))

    def _targets(self):
        now = datetime.now()

        hour = now.hour + now.minute / 60 + now.second / 3600

        phase = 2 * math.pi * (hour - 6) / 24

        target_temperature = 18.0 + 5.0 * math.sin(phase)
        target_humidity = 67.0 - 12.0 * math.sin(phase)

        return target_temperature, target_humidity

    def read(self):
        target_temperature, target_humidity = self._targets()

        if self.temperature is None:
            self.temperature = target_temperature

        if self.humidity is None:
            self.humidity = target_humidity

        self.temperature += (
            (target_temperature - self.temperature) * 0.05
            + random.gauss(0, 0.03)
        )

        self.humidity += (
            (target_humidity - self.humidity) * 0.05
            + random.gauss(0, 0.15)
        )

        self.pressure += (
            random.gauss(0, 0.02)
            + (1013.0 - self.pressure) * 0.001
        )

        self.humidity = self._clamp(self.humidity, 20.0, 100.0)
        self.pressure = self._clamp(self.pressure, 970.0, 1045.0)

        return WeatherReading(
            temperature=self.temperature,
            humidity=self.humidity,
            pressure=self.pressure,
        )
