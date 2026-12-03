"""Sprawdza scenariusze działającego dashboardu przez HTTP."""

import argparse
import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


# Oczekiwane urządzenia podajemy wprost, niezależnie od implementacji reguł.
CASES = (
    ("Wilgotno i gorąco", 70, 65, 31, True, {"dehumidifier", "purifier", "ac"}),
    ("Wyjście domownika", 70, 65, 31, False, {"dehumidifier", "purifier"}),
    ("Suche powietrze", 40, 12, 24, True, {"humidifier"}),
    ("Granice dolne", 50, 35, 28, True, set()),
    ("Granica górna wilgotności", 60, 35, 28, True, set()),
    ("Komfort", 55, 12, 24, True, set()),
)
DEVICE_NAMES = ("dehumidifier", "humidifier", "purifier", "ac")


def request(url, data=None):
    headers = {"Content-Type": "application/json"} if data is not None else {}
    try:
        with urlopen(Request(url, data=data, headers=headers), timeout=3) as response:
            return response.status, response.read()
    except HTTPError as error:
        with error:
            return error.code, error.read()


def wait_for_state(url, timeout, matches):
    deadline = time.monotonic() + timeout
    last = "brak odpowiedzi"
    while time.monotonic() < deadline:
        try:
            status, body = request(url)
            last = f"HTTP {status}"
            if status == 200:
                state = json.loads(body)
                last = repr(state)
                if isinstance(state, dict) and matches(state):
                    return
        except (URLError, TimeoutError, ValueError) as error:
            last = str(error)
        time.sleep(0.25)
    raise RuntimeError(f"Brak oczekiwanego stanu. Ostatnia odpowiedź: {last}")


def ready(state):
    return state.get("ready", state.get("connected")) is True and bool(state.get("updated"))


def check_demo(base_url, timeout):
    state_url = base_url + "/api/state"
    command_url = base_url + "/api/command"
    wait_for_state(state_url, timeout, ready)

    status, _ = request(command_url, b'{"humidity":-1,"pm25":12,"temperature":24,"presence":true}')
    if status not in (400, 415):
        raise RuntimeError(f"Nieprawidłowe dane: oczekiwano HTTP 400 lub 415, otrzymano {status}")
    print("OK - odrzucenie nieprawidłowych danych")

    for name, humidity, pm25, temperature, presence, active in CASES:
        readings = dict(humidity=humidity, pm25=pm25, temperature=temperature, presence=presence)
        devices = {device: device in active for device in DEVICE_NAMES}
        status, _ = request(command_url, json.dumps(readings).encode())
        if status != 202:
            raise RuntimeError(f"{name}: oczekiwano HTTP 202, otrzymano {status}")

        def matches(state):
            return ready(state) and state.get("sensors") == readings and state.get("devices") == devices

        try:
            wait_for_state(state_url, timeout, matches)
        except RuntimeError as error:
            raise RuntimeError(f"{name}: {error}") from error
        print(f"OK - {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8080", help="Adres dashboardu")
    parser.add_argument("--timeout", type=int, default=15, help="Limit sekund na jeden scenariusz")
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout musi być większy od zera")
    try:
        check_demo(args.url.rstrip("/"), args.timeout)
    except (RuntimeError, URLError, TimeoutError, ValueError) as error:
        parser.exit(1, f"Błąd testu: {error}\n")


if __name__ == "__main__":
    main()
