import argparse
from pathlib import Path

from dotenv import load_dotenv


def load_environment():
    package_root = Path(__file__).resolve().parents[1]

    load_dotenv(package_root / ".env", override=False)
    load_dotenv(Path.cwd() / ".env", override=False)


load_environment()

from config import (
    DEVICES,
    MQTT_BROKER,
    MQTT_PORT,
    MQTT_TOPIC_PREFIX,
    SIMULATOR_INTERVAL,
)
from simulator import WeatherSimulator


def main():
    parser = argparse.ArgumentParser(
        description="Real-time MQTT simulator for three redundant weather sensors."
    )

    parser.add_argument(
        "--interval",
        type=float,
        default=SIMULATOR_INTERVAL,
        help="Measurement interval in seconds.",
    )

    parser.add_argument(
        "--offline",
        choices=DEVICES.keys(),
        default=None,
        help="Keep one device offline.",
    )

    parser.add_argument(
        "--anomaly",
        choices=DEVICES.keys(),
        default=None,
        help="Add +10 C error to one device.",
    )

    args = parser.parse_args()

    if args.interval <= 0:
        parser.error("--interval must be greater than 0")

    print("IoT Weather Simulator")
    print(f"Broker:   {MQTT_BROKER}:{MQTT_PORT}")
    print(f"Topic:    {MQTT_TOPIC_PREFIX}/<device>/telemetry")
    print(f"Interval: {args.interval}s")
    print("Devices:  esp1, esp2, esp3")
    print()

    simulator = WeatherSimulator(
        interval=args.interval,
        offline_device=args.offline,
        anomaly_device=args.anomaly,
    )

    simulator.start()


if __name__ == "__main__":
    main()
