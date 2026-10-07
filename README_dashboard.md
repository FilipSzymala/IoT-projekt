# Grafana Dashboard

Dashboard dostępny pod adresem (https://dashingbandicoot3168.grafana.net/goto/shzvkb) służy do wizualizacji bieżącego stanu systemu, historii pomiarów oraz dostępności i anomalii poszczególnych urządzeń.


## Spis treści

- [Struktura dashboardu](#struktura-dashboardu)
- [Overall](#overall)
- [Widok urządzenia](#widok-urządzenia)
- [Temperatura, wilgotność i ciśnienie](#temperatura-wilgotność-i-ciśnienie)
- [Offline ratio](#offline-ratio)
- [Historia niedostępności](#historia-niedostępności)
- [Anomaly ratio](#anomaly-ratio)
- [Historia anomalii](#historia-anomalii)
- [Zakres czasu](#zakres-czasu)
- [Uwagi dotyczące danych](#uwagi-dotyczące-danych)

## Struktura dashboardu

Dashboard składa się z czterech zakładek:

```text
Overall
ESP1
ESP2
ESP3
```

`Overall` pokazuje stan całego systemu i wartości zagregowane.

Zakładki `ESP1`, `ESP2` i `ESP3` pokazują szczegóły pojedynczego urządzenia.

## Overall

Widok `Overall` zawiera najważniejsze informacje o całym systemie.

### Status systemu

Źródłem jest liczba aktywnych urządzeń:

```promql
max(weather_active_devices_ratio)
```

Mapowanie:

```text
3 -> HEALTHY
2 -> DEGRADED
1 -> CRITICAL
0 -> DOWN
```

### Aktywne urządzenia

```promql
max(weather_active_devices_ratio)
```

Panel pokazuje aktualną liczbę aktywnych urządzeń w zakresie `0-3`.

### Temperatura

```promql
max(weather_temperature_median_celsius)
```

Pokazywana jest bieżąca mediana temperatury aktywnych urządzeń.

### Wilgotność

```promql
max(weather_humidity_median_percent)
```

Pokazywana jest bieżąca mediana wilgotności aktywnych urządzeń.

### Ciśnienie

```promql
max(weather_pressure_median_hpa_hPa)
```

Pokazywana jest bieżąca mediana ciśnienia aktywnych urządzeń.

### Stan anomalii

```promql
max(weather_sensor_anomaly_ratio)
```

Mapowanie:

```text
0 -> OK
1 -> ANOMALY
```

Jeżeli dowolne urządzenie ma aktywną anomalię, panel pokazuje `ANOMALY`.

## Widok urządzenia

Każda zakładka urządzenia ma taki sam układ.

Różni się wyłącznie filtrem:

```promql
{device_id="esp1"}
```

lub odpowiednio:

```promql
{device_id="esp2"}
{device_id="esp3"}
```

Widok zawiera:

```text
temperaturę
wilgotność
ciśnienie
% czasu OFFLINE
historię dostępności
% czasu z anomalią
historię anomalii
```

## Temperatura, wilgotność i ciśnienie

Dla `esp1`:

```promql
max by (device_id) (
  weather_temperature_celsius{device_id="esp1"}
)
```

```promql
max by (device_id) (
  weather_humidity_percent{device_id="esp1"}
)
```

```promql
max by (device_id) (
  weather_pressure_hpa_hPa{device_id="esp1"}
)
```

`max by (device_id)` scala serie powstałe przez różne instancje aggregatora i pozostawia jedną logiczną serię urządzenia.

## Offline ratio

Metryka dostępności ma wartości:

```text
1 -> ONLINE
0 -> OFFLINE
```

Dlatego przed obliczeniem udziału czasu jest odwracana:

```text
ONLINE  -> 0
OFFLINE -> 1
```

Dla `esp1`:

```promql
avg_over_time(
  (
    1 - max by (device_id) (
      weather_device_online_ratio{device_id="esp1"}
    )
  )[$__range:]
) * 100
```

Wynik oznacza procent czasu OFFLINE w aktualnie wybranym zakresie dashboardu.

Przykład:

```text
zakres: 1 godzina
czas OFFLINE: 15 minut

offline ratio = 25%
```

## Historia niedostępności

Panel typu `State timeline`.

Dla `esp1`:

```promql
1 - max by (device_id) (
  weather_device_online_ratio{device_id="esp1"}
)
```

Mapowanie:

```text
0 -> ONLINE
1 -> OFFLINE
```

Kolory:

```text
ONLINE  -> zielony
OFFLINE -> czerwony
```

Panel pokazuje, w których przedziałach czasu urządzenie było dostępne lub niedostępne.

## Anomaly ratio

Metryka anomalii ma wartości:

```text
0 -> brak anomalii
1 -> anomalia
```

Dla `esp1`:

```promql
avg_over_time(
  (
    max by (device_id) (
      weather_sensor_anomaly_ratio{device_id="esp1"}
    )
  )[$__range:]
) * 100
```

Wynik oznacza procent czasu, w którym urządzenie było oznaczone jako anomalne w aktualnie wybranym zakresie.

## Historia anomalii

Panel typu `State timeline`.

Dla `esp1`:

```promql
max by (device_id) (
  weather_sensor_anomaly_ratio{device_id="esp1"}
)
```

Mapowanie:

```text
0 -> OK
1 -> ANOMALY
```

Kolory:

```text
OK       -> zielony
ANOMALY  -> czerwony
```

Panel pokazuje momenty występowania anomalii oraz ich czas trwania.

## Zakres czasu

Zakres czasu jest ustawiany globalnie dla całego dashboardu.

Najczęściej używane zakresy:

```text
Last 1 hour
Today
Last 3 days
Last 7 days
```

Zapytania wykorzystujące:

```text
$__range
```

automatycznie przeliczają wynik dla aktualnie wybranego zakresu.

Dotyczy to przede wszystkim:

```text
Offline ratio
Anomaly ratio
```

## Uwagi dotyczące danych

### Brak danych nie zawsze oznacza OFFLINE

Jeżeli aggregator nie działa albo nie eksportuje metryk, Grafana może pokazać brak danych.

Nie jest to to samo co:

```text
weather_device_online_ratio = 0
```

które oznacza, że aggregator działa i uznał urządzenie za niedostępne.

### Metryki z suffixem `_ratio`

Nazwy:

```text
weather_device_online_ratio
weather_sensor_anomaly_ratio
weather_active_devices_ratio
```

pochodzą z translacji OpenTelemetry do formatu Prometheus.

Suffix `_ratio` nie oznacza automatycznie wartości procentowej.

Przykładowo:

```text
weather_device_online_ratio = 1
```

oznacza stan ONLINE.

Procent czasu jest wyliczany dopiero w zapytaniu dashboardu przy użyciu `avg_over_time(...)`.
