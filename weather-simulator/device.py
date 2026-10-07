import json
import random
import uuid

import paho.mqtt.client as mqtt

from config import MQTT_BROKER, MQTT_PORT, MQTT_TOPIC_PREFIX
from environment import WeatherReading


class SimulatedDevice:
    def __init__(self, device_id, biases, anomaly=False):
        self.device_id = device_id
        self.biases = biases
        self.anomaly = anomaly

        self.topic = f"{MQTT_TOPIC_PREFIX}/{device_id}/telemetry"

        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=f"sim-{device_id}-{uuid.uuid4().hex[:8]}",
        )

        self.client.reconnect_delay_set(min_delay=1, max_delay=30)

    def connect(self):
        self.client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
        self.client.loop_start()
        print(f"[{self.device_id}] MQTT connected")

    def create_reading(self, environment: WeatherReading):
        temperature = (
            environment.temperature
            + self.biases["temperature_bias"]
            + random.gauss(0, 0.05)
        )

        humidity = (
            environment.humidity
            + self.biases["humidity_bias"]
            + random.gauss(0, 0.2)
        )

        pressure = (
            environment.pressure
            + self.biases["pressure_bias"]
            + random.gauss(0, 0.05)
        )

        if self.anomaly:
            temperature += 10.0

        return {
            "device_id": self.device_id,
            "temperature": round(temperature, 2),
            "humidity": round(humidity, 2),
            "pressure": round(pressure, 2),
        }

    def publish(self, environment: WeatherReading):
        payload = self.create_reading(environment)

        result = self.client.publish(
            self.topic,
            json.dumps(payload),
            qos=0,
            retain=False,
        )

        print(
            f"[{self.device_id}] "
            f"{payload} "
            f"(rc={result.rc})"
        )

    def disconnect(self):
        self.client.loop_stop()
        self.client.disconnect()
        print(f"[{self.device_id}] MQTT disconnected")
