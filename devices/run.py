import os
import shutil
import subprocess
import time

from pathlib import Path

from dotenv import load_dotenv


DEVICES_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = DEVICES_DIR.parent

DEVICES = [
    DEVICES_DIR / "esp1",
    DEVICES_DIR / "esp2",
    DEVICES_DIR / "esp3",
]

load_dotenv(PROJECT_ROOT / ".env")

PIO = shutil.which("pio")

WOKWI_CLI = Path(
    r"C:\Users\filip\.wokwi\bin\wokwi-cli.exe"
)


def check_environment():
    if PIO is None:
        raise RuntimeError(
            "PlatformIO CLI not found."
        )

    if not WOKWI_CLI.exists():
        raise RuntimeError(
            f"Wokwi CLI not found: {WOKWI_CLI}"
        )

    if not os.getenv("WOKWI_CLI_TOKEN"):
        raise RuntimeError(
            f"WOKWI_CLI_TOKEN not found in {PROJECT_ROOT / '.env'}"
        )

    for device in DEVICES:
        if not (device / "platformio.ini").exists():
            raise RuntimeError(
                f"platformio.ini not found in {device}"
            )

        if not (device / "wokwi.toml").exists():
            raise RuntimeError(
                f"wokwi.toml not found in {device}"
            )

        if not (device / "diagram.json").exists():
            raise RuntimeError(
                f"diagram.json not found in {device}"
            )

    print(f"Project root: {PROJECT_ROOT}")
    print(f"Devices dir:  {DEVICES_DIR}")
    print(f"PlatformIO:   {PIO}")
    print(f"Wokwi CLI:    {WOKWI_CLI}")


def build_device(device: Path):
    print()
    print(f"Building {device.name}...")

    subprocess.run(
        [
            PIO,
            "run",
            "-d",
            str(device),
        ],
        check=True,
    )


def start_device(device: Path):
    print(f"Starting {device.name}...")

    return subprocess.Popen(
        [
            str(WOKWI_CLI),
            str(device),
            "--timeout",
            "0",
        ],
        env=os.environ.copy(),
    )


def stop_devices(processes):
    print()
    print("Stopping simulations...")

    for process in processes:
        if process.poll() is None:
            process.terminate()

    for process in processes:
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()

    print("All simulations stopped.")


def main():
    check_environment()

    for device in DEVICES:
        build_device(device)

    processes = []

    try:
        for device in DEVICES:
            processes.append(
                start_device(device)
            )

            time.sleep(10)

        print()
        print("All devices started.")
        print("Press Ctrl+C to stop.")
        print()

        for process in processes:
            process.wait()

    except KeyboardInterrupt:
        stop_devices(processes)


if __name__ == "__main__":
    main()