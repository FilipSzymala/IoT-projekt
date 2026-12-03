import time

from config import DEVICES
from device import SimulatedDevice
from environment import WeatherEnvironment


class WeatherSimulator:
    def __init__(self, interval, offline_device=None, anomaly_device=None):
        self.interval = interval
        self.environment = WeatherEnvironment()

        self.devices = [
            SimulatedDevice(
                device_id=device_id,
                biases=biases,
                anomaly=device_id == anomaly_device,
            )
            for device_id, biases in DEVICES.items()
            if device_id != offline_device
        ]

        self.offline_device = offline_device

    def start(self):
        if self.offline_device:
            print(f"[{self.offline_device}] OFFLINE")

        for device in self.devices:
            device.connect()

        try:
            while True:
                started_at = time.monotonic()

                weather = self.environment.read()

                print()
                print(
                    "Environment: "
                    f"{weather.temperature:.2f} C | "
                    f"{weather.humidity:.2f} % | "
                    f"{weather.pressure:.2f} hPa"
                )

                for device in self.devices:
                    device.publish(weather)

                elapsed = time.monotonic() - started_at
                time.sleep(max(0.0, self.interval - elapsed))

        except KeyboardInterrupt:
            print()
            print("Stopping simulator...")

        finally:
            for device in self.devices:
                device.disconnect()
