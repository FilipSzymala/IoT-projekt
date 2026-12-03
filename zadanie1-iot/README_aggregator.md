# Weather Aggregator

Zadaniem aplikacji jest odbieranie pomiarów z trzech urządzeń, kontrolowanie ich dostępności, wyliczanie wartości zagregowanych, wykrywanie anomalii oraz eksportowanie metryk do lokalnego Prometheusa przez OTLP/HTTP.

## Spis treści

- [Działanie](#działanie)
- [Dostępność urządzeń](#dostępność-urządzeń)
- [Mediany](#mediany)
- [Wykrywanie anomalii](#wykrywanie-anomalii)
- [Status systemu](#status-systemu)
- [Eksportowane metryki](#eksportowane-metryki)
- [Istotne zachowania](#istotne-zachowania)
- [Konfiguracja](#konfiguracja)
- [Uruchomienie](#uruchomienie)

## Działanie

Aggregator odbiera wiadomości MQTT z urządzeń:

```text
esp1
esp2
esp3
```

Przykładowy payload:

```json
{
  "device_id": "esp1",
  "temperature": 21.34,
  "humidity": 58.21,
  "pressure": 1012.87
}
```

Dla każdego urządzenia przechowywany jest ostatni poprawny pomiar oraz czas jego odebrania:

```text
temperature
humidity
pressure
last_seen
```

Na tej podstawie wyliczane są:

```text
stan ONLINE/OFFLINE
liczba aktywnych urządzeń
mediana temperatury
mediana wilgotności
mediana ciśnienia
stan anomalii każdego urządzenia
```

## Dostępność urządzeń

Urządzenie jest uznawane za aktywne przez:

```python
OFFLINE_TIMEOUT = 15
```

sekund od odebrania ostatniego poprawnego pomiaru.

Przy heartbeat co 5 sekund pojedyncza utracona wiadomość nie powoduje natychmiastowego przejścia w stan OFFLINE.

Po przekroczeniu timeoutu urządzenie:

```text
- przestaje być uwzględniane w bieżących pomiarach,
- przestaje być uwzględniane przy liczeniu mediany,
- otrzymuje wartość 0 w metryce dostępności.
```

Ostatni odebrany pomiar nadal pozostaje w pamięci procesu, ale nie jest traktowany jako aktualny.

## Mediany

Mediana jest liczona osobno dla temperatury, wilgotności i ciśnienia na podstawie aktualnie aktywnych urządzeń.

### 3 aktywne urządzenia

Dla trzech urządzeń wybierana jest środkowa wartość po uporządkowaniu pomiarów.

```text
esp1 = 21.8°C
esp2 = 22.0°C
esp3 = 31.5°C

mediana = 22.0°C
```

Pozwala to ograniczyć wpływ pojedynczego odstającego sensora.

### 2 aktywne urządzenia

Dla dwóch urządzeń `statistics.median()` zwraca średnią z obu wartości.

```text
esp1 = 21.8°C
esp2 = 22.2°C

mediana = 22.0°C
```

W tym przypadku wartość nie jest już odporna na pojedynczy błędny sensor. Jest jedynie wartością pośrednią pomiędzy dwoma dostępnymi pomiarami.

### 1 aktywne urządzenie

Dla jednego urządzenia mediana jest równa jego pomiarowi.

```text
esp1 = 21.8°C

mediana = 21.8°C
```

Nie ma wtedy redundancji.

### 0 aktywnych urządzeń

Mediana nie jest wyliczana.

Metryki median nie emitują nowej próbki.

## Wykrywanie anomalii

Anomalie są wykrywane przez porównanie pomiaru urządzenia z aktualną medianą.

Progi:

```python
TEMPERATURE_THRESHOLD = 2.0
HUMIDITY_THRESHOLD = 10.0
PRESSURE_THRESHOLD = 5.0
```

Warunki:

```text
|temperature - temperature_median| > 2°C
|humidity - humidity_median| > 10 punktów procentowych
|pressure - pressure_median| > 5 hPa
```

Przykład:

```text
esp1 = 21.8°C
esp2 = 22.0°C
esp3 = 31.5°C

mediana = 22.0°C
```

Różnice:

```text
esp1 -> 0.2°C
esp2 -> 0.0°C
esp3 -> 9.5°C
```

Przy progu 2°C anomalne będzie tylko `esp3`. Próg musi zostać przekroczony (równość nie wystarcza). Detekcja mierzy rozbieżność między sensorami; nie wykryje wspólnego błędu wszystkich urządzeń.

Detekcja anomalii działa wyłącznie przy trzech aktywnych urządzeniach:

```python
if len(active_devices) < 3:
    return {}
```

Przy dwóch różnych pomiarach nie można wiarygodnie wskazać, który sensor jest błędny.

Jeżeli aktywne są mniej niż trzy urządzenia, metryka anomalii nadal emituje `0`. Oznacza to brak wykrytej anomalii, a nie potwierdzenie poprawności sensora.

## Status systemu

Status zależy wyłącznie od liczby aktywnych urządzeń, niezależnie od występujących anomalii:

```text
3 -> HEALTHY
2 -> DEGRADED
1 -> CRITICAL
0 -> DOWN
```

Status tekstowy jest wypisywany w terminalu. Do Prometheusa eksportowana jest liczba aktywnych urządzeń.

## Eksportowane metryki

Metryki są eksportowane co 5 sekund.

### Pomiary urządzeń

```text
weather_temperature_celsius
weather_humidity_percent
weather_pressure_hpa
```

Każda z nich posiada label:

```text
device_id
```

Próbki są emitowane wyłącznie dla aktywnych urządzeń.

### Dostępność

```text
weather_device_online
```

Wartości:

```text
1 -> ONLINE
0 -> OFFLINE
```

Metryka jest emitowana dla wszystkich trzech oczekiwanych urządzeń.

```text
weather_active_devices
```

Wartości:

```text
0
1
2
3
```

### Wartości zagregowane

```text
weather_temperature_median_celsius
weather_humidity_median_percent
weather_pressure_median_hpa
```

Metryki są emitowane tylko wtedy, gdy aktywne jest co najmniej jedno urządzenie.

### Anomalie

```text
weather_sensor_anomaly
```

Wartości:

```text
0 -> brak wykrytej anomalii
1 -> wykryta anomalia
```

Metryka posiada label `device_id`.

Jeżeli urządzenie przekroczy próg w kilku parametrach jednocześnie, nadal emitowana jest pojedyncza wartość `1`.

Szczegółowy typ anomalii jest wypisywany tylko w terminalu.

## Istotne zachowania

### Restart aggregatora

Stan urządzeń jest przechowywany wyłącznie w pamięci procesu.

Po restarcie wszystkie urządzenia są początkowo traktowane jako nieaktywne, dopóki nie nadejdą nowe wiadomości MQTT.

### Powrót urządzenia po OFFLINE

Po odebraniu kolejnego poprawnego pomiaru `last_seen` jest aktualizowane i urządzenie natychmiast wraca do zbioru aktywnych urządzeń.

### Brak danych a OFFLINE

`weather_device_online = 0` oznacza, że aggregator działa i nie otrzymał heartbeat urządzenia w wymaganym czasie.

Całkowity brak metryk może oznaczać również brak działania aggregatora albo problem z eksportem danych.

## Konfiguracja

Parametry MQTT można ustawić przez zmienne środowiskowe:

```env
MQTT_BROKER=localhost
MQTT_PORT=1883
MQTT_TOPIC_PREFIX=iot/fszymala/weather
```

Domyślny endpoint eksportu:

```env
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:9090/api/v1/otlp
```

W Docker Compose adresy są ustawione na `mosquitto` i `prometheus`. Eksport jest wykonywany co 5 sekund. Stały `service.instance.id` zapobiega tworzeniu nowej serii urządzenia po każdym restarcie jednej instancji aggregatora.

## Uruchomienie

W ramach projektu:

```bash
docker compose up -d aggregator
```

Alternatywnie na hoście, po uruchomieniu lokalnego Mosquitto i Prometheusa:

```bash
python -m pip install -r requirements.txt
python agregator.py
```

Nie uruchamiaj jednocześnie dwóch instancji aggregatora na tym samym zestawie urządzeń.
