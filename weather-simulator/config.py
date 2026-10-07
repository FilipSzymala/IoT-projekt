import os

MQTT_BROKER = os.getenv("MQTT_BROKER", "test.mosquitto.org")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC_PREFIX = os.getenv("MQTT_TOPIC_PREFIX", "iot/fszymala/weather")
SIMULATOR_INTERVAL = float(os.getenv("SIMULATOR_INTERVAL", "5"))

DEVICES = {
    "esp1": {
        "temperature_bias": -0.12,
        "humidity_bias": 0.4,
        "pressure_bias": 0.15,
    },
    "esp2": {
        "temperature_bias": 0.08,
        "humidity_bias": -0.3,
        "pressure_bias": -0.10,
    },
    "esp3": {
        "temperature_bias": 0.02,
        "humidity_bias": 0.1,
        "pressure_bias": 0.05,
    },
}
