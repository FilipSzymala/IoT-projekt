import json
import os
import statistics
import threading
import time
import uuid

import paho.mqtt.client as mqtt
from dotenv import load_dotenv

from opentelemetry import metrics
from opentelemetry.metrics import Observation
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter


load_dotenv()

MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC_PREFIX = os.getenv("MQTT_TOPIC_PREFIX", "iot/fszymala/weather")
MQTT_TOPIC = f"{MQTT_TOPIC_PREFIX}/+/telemetry"
SUMMARY_TOPIC = os.getenv("WEATHER_SUMMARY_TOPIC")

os.environ.setdefault("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:9090/api/v1/otlp")

EXPECTED_DEVICES = {"esp1", "esp2", "esp3"}

OFFLINE_TIMEOUT = 15

TEMPERATURE_THRESHOLD = 2.0
HUMIDITY_THRESHOLD = 10.0
PRESSURE_THRESHOLD = 5.0

devices = {}
devices_lock = threading.Lock()


def get_devices_snapshot():
    with devices_lock:
        return {
            device_id: data.copy()
            for device_id, data in devices.items()
        }


def get_active_devices():
    now = time.time()
    snapshot = get_devices_snapshot()

    return {
        device_id: data
        for device_id, data in snapshot.items()
        if now - data["last_seen"] <= OFFLINE_TIMEOUT
    }


def calculate_medians(active_devices):
    if not active_devices:
        return None

    return {
        "temperature": statistics.median(
            device["temperature"]
            for device in active_devices.values()
        ),
        "humidity": statistics.median(
            device["humidity"]
            for device in active_devices.values()
        ),
        "pressure": statistics.median(
            device["pressure"]
            for device in active_devices.values()
        ),
    }


def detect_anomalies(active_devices, medians):
    anomalies = {}

    if len(active_devices) < 3 or medians is None:
        return anomalies

    for device_id, data in active_devices.items():
        problems = []

        if abs(data["temperature"] - medians["temperature"]) > TEMPERATURE_THRESHOLD:
            problems.append("temperature")

        if abs(data["humidity"] - medians["humidity"]) > HUMIDITY_THRESHOLD:
            problems.append("humidity")

        if abs(data["pressure"] - medians["pressure"]) > PRESSURE_THRESHOLD:
            problems.append("pressure")

        if problems:
            anomalies[device_id] = problems

    return anomalies


def get_system_status(active_count):
    if active_count == 3:
        return "HEALTHY"

    if active_count == 2:
        return "DEGRADED"

    if active_count == 1:
        return "CRITICAL"

    return "DOWN"


def print_status():
    active_devices = get_active_devices()
    active_count = len(active_devices)
    medians = calculate_medians(active_devices)
    anomalies = detect_anomalies(active_devices, medians)

    print()
    print("=== WEATHER SYSTEM ===")
    print(f"Status: {get_system_status(active_count)}")
    print(f"Active devices: {active_count}/3")

    for device_id in sorted(EXPECTED_DEVICES):
        if device_id in active_devices:
            data = active_devices[device_id]

            print(
                f"{device_id}: ONLINE | "
                f"{data['temperature']:.2f} C | "
                f"{data['humidity']:.2f} % | "
                f"{data['pressure']:.2f} hPa"
            )
        else:
            print(f"{device_id}: OFFLINE")

    if medians is not None:
        print()
        print(
            "Median: "
            f"{medians['temperature']:.2f} C | "
            f"{medians['humidity']:.2f} % | "
            f"{medians['pressure']:.2f} hPa"
        )

    if anomalies:
        print()
        print("Anomalies:")

        for device_id, problems in anomalies.items():
            print(
                f"{device_id}: "
                + ", ".join(problems)
            )


def on_connect(client, userdata, connect_flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT broker")
        print(f"Subscribed to: {MQTT_TOPIC}")
        client.subscribe(MQTT_TOPIC)
    else:
        print(f"MQTT connection failed: {reason_code}")


def on_message(client, userdata, message):
    try:
        payload = json.loads(message.payload.decode())

        device_id = payload["device_id"]

        if device_id not in EXPECTED_DEVICES:
            print(f"Ignoring unknown device: {device_id}")
            return

        with devices_lock:
            devices[device_id] = {
                "temperature": float(payload["temperature"]),
                "humidity": float(payload["humidity"]),
                "pressure": float(payload["pressure"]),
                "last_seen": time.time(),
            }

        print()
        print(f"Received from {device_id}: {payload}")

    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        print(f"Invalid MQTT message: {error}")


def observe_temperature(options):
    active_devices = get_active_devices()

    return [
        Observation(
            data["temperature"],
            {"device_id": device_id},
        )
        for device_id, data in active_devices.items()
    ]


def observe_humidity(options):
    active_devices = get_active_devices()

    return [
        Observation(
            data["humidity"],
            {"device_id": device_id},
        )
        for device_id, data in active_devices.items()
    ]


def observe_pressure(options):
    active_devices = get_active_devices()

    return [
        Observation(
            data["pressure"],
            {"device_id": device_id},
        )
        for device_id, data in active_devices.items()
    ]


def observe_device_online(options):
    active_devices = get_active_devices()

    return [
        Observation(
            1 if device_id in active_devices else 0,
            {"device_id": device_id},
        )
        for device_id in sorted(EXPECTED_DEVICES)
    ]


def observe_active_devices(options):
    return [
        Observation(len(get_active_devices()))
    ]


def observe_temperature_median(options):
    medians = calculate_medians(get_active_devices())

    if medians is None:
        return []

    return [
        Observation(medians["temperature"])
    ]


def observe_humidity_median(options):
    medians = calculate_medians(get_active_devices())

    if medians is None:
        return []

    return [
        Observation(medians["humidity"])
    ]


def observe_pressure_median(options):
    medians = calculate_medians(get_active_devices())

    if medians is None:
        return []

    return [
        Observation(medians["pressure"])
    ]


def observe_sensor_anomaly(options):
    active_devices = get_active_devices()
    medians = calculate_medians(active_devices)
    anomalies = detect_anomalies(active_devices, medians)

    return [
        Observation(
            1 if device_id in anomalies else 0,
            {"device_id": device_id},
        )
        for device_id in sorted(EXPECTED_DEVICES)
    ]


def setup_metrics():
    resource = Resource.create({
        "service.name": "weather-aggregator",
        "service.instance.id": "weather-aggregator",
    })

    exporter = OTLPMetricExporter()

    reader = PeriodicExportingMetricReader(
        exporter,
        export_interval_millis=5000,
    )

    provider = MeterProvider(
        resource=resource,
        metric_readers=[reader],
    )

    metrics.set_meter_provider(provider)

    meter = metrics.get_meter("iot-weather")

    meter.create_observable_gauge(
        "weather_temperature_celsius",
        callbacks=[observe_temperature],
        unit="Cel",
    )

    meter.create_observable_gauge(
        "weather_humidity_percent",
        callbacks=[observe_humidity],
        unit="%",
    )

    meter.create_observable_gauge(
        "weather_pressure_hpa",
        callbacks=[observe_pressure],
        unit="hPa",
    )

    meter.create_observable_gauge(
        "weather_device_online",
        callbacks=[observe_device_online],
        unit="1",
    )

    meter.create_observable_gauge(
        "weather_active_devices",
        callbacks=[observe_active_devices],
        unit="1",
    )

    meter.create_observable_gauge(
        "weather_temperature_median_celsius",
        callbacks=[observe_temperature_median],
        unit="Cel",
    )

    meter.create_observable_gauge(
        "weather_humidity_median_percent",
        callbacks=[observe_humidity_median],
        unit="%",
    )

    meter.create_observable_gauge(
        "weather_pressure_median_hpa",
        callbacks=[observe_pressure_median],
        unit="hPa",
    )

    meter.create_observable_gauge(
        "weather_sensor_anomaly",
        callbacks=[observe_sensor_anomaly],
        unit="1",
    )

    return provider


def main():
    meter_provider = setup_metrics()

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=f"weather-aggregator-{uuid.uuid4().hex[:8]}",
    )

    client.on_connect = on_connect
    client.on_message = on_message

    client.reconnect_delay_set(
        min_delay=1,
        max_delay=30,
    )

    print(f"Connecting to {MQTT_BROKER}:{MQTT_PORT}...")

    client.connect(
        MQTT_BROKER,
        MQTT_PORT,
        keepalive=60,
    )

    client.loop_start()

    try:
        while True:
            time.sleep(5)
            if SUMMARY_TOPIC:
                active = get_active_devices()
                summary = {"active_devices": len(active), **(calculate_medians(active) or {})}
                client.publish(SUMMARY_TOPIC, json.dumps(summary), qos=0, retain=False)
            print_status()

    except KeyboardInterrupt:
        print()
        print("Stopping aggregator...")

    finally:
        client.loop_stop()
        client.disconnect()
        meter_provider.shutdown()


if __name__ == "__main__":
    main()
