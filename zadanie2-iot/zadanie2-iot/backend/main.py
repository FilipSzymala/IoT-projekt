import json
import os
import random
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import paho.mqtt.client as mqtt

from rules import automate

SENSORS = 'room/sensors'
COMMAND = 'room/command'
ACTUATORS = 'room/actuators'
WEATHER_TOPIC = os.getenv('WEATHER_SUMMARY_TOPIC')
WEATHER_TIMEOUT = 12
MAX_PAYLOAD = 2048
SAMPLE_INTERVAL = 2
SCENARIO_SECONDS = 60
STALE_AFTER = 8
RANGES = {'humidity': (0, 100), 'pm25': (0, 500), 'temperature': (-10, 50)}

lock = threading.Lock()
state = {'humidity': 55.0, 'pm25': 12.0, 'temperature': 24.0, 'presence': True}
view = {'connected': False, 'updated': 0, 'sensors': {}, 'devices': {}}
manual_until = 0.0
last_sample = None
outdoor = None
weather_received = 0.0


def parse_payload(payload):
    if not 0 < len(payload) <= MAX_PAYLOAD:
        raise ValueError('Invalid payload length')
    try:
        data = json.loads(payload)
    except RecursionError as exc:
        raise ValueError('Invalid JSON') from exc
    if not isinstance(data, dict) or data.keys() != {*RANGES, 'presence'}:
        raise ValueError('Invalid sensor fields')
    if type(data['presence']) is not bool:
        raise ValueError('Invalid presence value')
    for key, (low, high) in RANGES.items():
        value = data[key]
        if type(value) not in (int, float) or not low <= value <= high:
            raise ValueError(f'Invalid {key}')
    return data


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        topics = [(SENSORS, 1), (COMMAND, 1)]
        if WEATHER_TOPIC:
            topics.append((WEATHER_TOPIC, 0))
        client.subscribe(topics)
        with lock:
            view['connected'] = True


def on_disconnect(client, userdata, flags, reason_code, properties):
    global last_sample, outdoor
    with lock:
        view.update(connected=False, updated=0, sensors={}, devices={})
        last_sample = None
        outdoor = None


def receive_weather(payload):
    global outdoor, weather_received
    if len(payload) > MAX_PAYLOAD:
        return
    try:
        data = json.loads(payload)
    except (ValueError, RecursionError):
        return
    if not isinstance(data, dict):
        return
    count = data.get('active_devices')
    if type(count) is not int or not 0 <= count <= 3:
        return
    reading = None
    if count:
        for key, bounds in [('temperature', (-90, 65)), ('humidity', (0, 100))]:
            value = data.get(key)
            if type(value) not in (int, float) or not bounds[0] <= value <= bounds[1]:
                return
        reading = {key: data[key] for key in ('temperature', 'humidity', 'active_devices')}
    with lock:
        outdoor = reading
        weather_received = time.monotonic()


def fresh_weather(now):
    return outdoor if now - weather_received < WEATHER_TIMEOUT else None


def on_message(client, userdata, msg):
    global manual_until, last_sample
    # The previous retained reading is for observers. Wait for a live reading at startup.
    if msg.retain:
        return
    if WEATHER_TOPIC and msg.topic == WEATHER_TOPIC:
        receive_weather(msg.payload)
        return
    if msg.topic not in (COMMAND, SENSORS):
        return
    try:
        values = parse_payload(msg.payload)
    except ValueError:
        return
    if msg.topic == COMMAND:
        with lock:
            state.update(values)
            manual_until = time.monotonic() + SCENARIO_SECONDS
        return

    devices = automate(values)
    published = client.publish(ACTUATORS, json.dumps(devices), qos=1, retain=True)
    if published.rc == mqtt.MQTT_ERR_SUCCESS:
        with lock:
            view.update(sensors=values, devices=devices, updated=time.time())
            last_sample = time.monotonic()


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id='room-python')
client.max_queued_messages_set(12)
client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.on_message = on_message


def current_snapshot():
    with lock:
        ready = (view['connected'] and last_sample is not None
                 and time.monotonic() - last_sample < STALE_AFTER)
        snapshot = dict(view, ready=ready)
        if WEATHER_TOPIC:
            now = time.monotonic()
            snapshot['outdoor'] = fresh_weather(now)
            snapshot['manual'] = now < manual_until
        if not ready:
            snapshot.update(sensors={}, devices={}, updated=0)
        return snapshot


def prometheus_metrics(snapshot):
    lines = ['# TYPE room_ready gauge', f"room_ready {int(snapshot['ready'])}"]
    if snapshot['ready']:
        sensors = snapshot['sensors']
        gauges = {
            'room_temperature_celsius': sensors['temperature'],
            'room_humidity_percent': sensors['humidity'],
            'room_pm25_micrograms_per_cubic_meter': sensors['pm25'],
            'room_presence': int(sensors['presence']),
        }
        for name, value in gauges.items():
            lines.extend((f'# TYPE {name} gauge', f'{name} {value}'))
        lines.append('# TYPE room_device_on gauge')
        for device, on in snapshot['devices'].items():
            lines.append(f'room_device_on{{device="{device}"}} {int(on)}')
    return '\n'.join(lines) + '\n'


class Handler(BaseHTTPRequestHandler):
    def send_body(self, status, content_type, body):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, payload):
        self.send_body(status, 'application/json', json.dumps(payload).encode('utf-8'))

    def do_GET(self):
        if self.path == '/api/state':
            self.send_json(200, current_snapshot())
        elif self.path == '/metrics':
            body = prometheus_metrics(current_snapshot()).encode('utf-8')
            self.send_body(200, 'text/plain; version=0.0.4; charset=utf-8', body)
        else:
            self.send_json(404, {'error': 'unknown_endpoint'})

    def do_POST(self):
        if self.path != '/api/command':
            self.send_json(404, {'error': 'unknown_endpoint'})
            return
        if self.headers.get_content_type() != 'application/json':
            self.send_json(415, {'error': 'expected_json'})
            return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= MAX_PAYLOAD:
                raise ValueError('Invalid content length')
            values = parse_payload(self.rfile.read(size))
        except ValueError:
            self.send_json(400, {'error': 'invalid_sensor_data'})
            return

        if client.is_connected():
            result = client.publish(COMMAND, json.dumps(values), qos=1)
            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                self.send_json(202, {'accepted': True})
                return
        self.send_json(503, {'error': 'mqtt_unavailable'})

    def log_request(self, code='-', size='-'):
        if self.path not in ('/api/state', '/metrics') or code != 200:
            super().log_request(code, size)


def advance_room(now):
    # Called under lock. A manual scenario holds all four inputs for 60 seconds.
    if now < manual_until:
        return
    weather = fresh_weather(now)
    steps = {'humidity': (4, 30, 80), 'pm25': (8, 0, 90), 'temperature': (1, 18, 34)}
    for key, (step, low, high) in steps.items():
        value = state[key] + random.uniform(-step, step)
        if weather and key in ('temperature', 'humidity'):
            value += 0.06 * (weather[key] - state[key])
        state[key] = round(max(low, min(high, value)), 1)
    if random.random() < 0.08:
        state['presence'] = not state['presence']


def simulate():
    while True:
        if client.is_connected():
            with lock:
                advance_room(time.monotonic())
                reading = json.dumps(state)
            client.publish(SENSORS, reading, qos=1, retain=True)
        time.sleep(SAMPLE_INTERVAL)


if __name__ == '__main__':
    client.connect_async(os.getenv('MQTT_HOST', 'localhost'), 1883, 20)
    client.loop_start()
    threading.Thread(target=simulate, daemon=True).start()
    with ThreadingHTTPServer(('0.0.0.0', 8000), Handler) as server:
        server.serve_forever()
