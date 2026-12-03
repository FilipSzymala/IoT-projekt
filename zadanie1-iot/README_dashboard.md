# Grafana Dashboard

Dashboard dostępny pod adresem http://localhost:3000/d/fiphwsj/pogodynka służy do wizualizacji bieżącego stanu systemu, historii pomiarów oraz dostępności i anomalii poszczególnych urządzeń.


## Spis treści

- [Struktura dashboardu](#struktura-dashboardu)
- [Podsumowanie](#podsumowanie)
- [Widok urządzenia](#widok-urządzenia)
- [Temperatura, wilgotność i ciśnienie](#temperatura-wilgotność-i-ciśnienie)
- [Offline ratio](#offline-ratio)
- [Historia niedostępności](#historia-niedostępności)
- [Anomaly ratio](#anomaly-ratio)
- [Historia anomalii](#historia-anomalii)
- [Zakres czasu](#zakres-czasu)
- [Uwagi dotyczące danych](#uwagi-dotyczące-danych)
- [Alerting](#alerting)

## Struktura dashboardu

Dashboard składa się z czterech zakładek:

```text
Podsumowanie
ESP 1
ESP 2
ESP 3
```

`Podsumowanie` pokazuje stan całego systemu i wartości zagregowane.

Zakładki `ESP 1`, `ESP 2` i `ESP 3` pokazują szczegóły pojedynczego urządzenia.

## Podsumowanie

Widok `Podsumowanie` zawiera najważniejsze informacje o całym systemie.

### Status systemu

Źródłem jest liczba aktywnych urządzeń:

```promql
max(weather_active_devices) or vector(0)
```

Mapowanie:

```text
3 -> HEALTHY
2 -> DEGRADED
1 -> CRITICAL
0 -> OFFLINE
```

### Aktywne urządzenia

```promql
max(weather_active_devices) or vector(0)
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
max(weather_pressure_median_hpa)
```

Pokazywana jest bieżąca mediana ciśnienia aktywnych urządzeń.

### Stan anomalii

```promql
max(weather_sensor_anomaly)
```

Mapowanie:

```text
0 -> Brak Anomali
1 -> Wykryto Anomalie Sprawdź Urządzenia!
```

Jeżeli dowolne urządzenie ma aktywną anomalię, panel pokazuje komunikat „Wykryto Anomalie Sprawdź Urządzenia!”. Wartość 0 jest wyświetlana jako „Brak Anomali”, również gdy detekcja jest niedostępna.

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
  weather_pressure_hpa{device_id="esp1"}
)
```

`max by (device_id)` pozostawia jedną serię na urządzenie, wybierając największą wartość przy nakładaniu się serii. Lokalnie zakładamy jedną instancję aggregatora ze stałym identyfikatorem.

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
    1 - (
      max(weather_device_online{device_id="esp1"})
      or vector(0)
    )
  )[$__range:]
) * 100
```

Wynik szacuje procent czasu OFFLINE w aktualnie wybranym zakresie dashboardu na podstawie próbkowania co 15 sekund. Brak danych, również przed pierwszym uruchomieniem, jest traktowany jako OFFLINE.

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
(1 - max by (device_id) (
  weather_device_online{device_id="esp1"}
)) or label_replace(vector(1), "device_id", "esp1", "", "")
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
      weather_sensor_anomaly{device_id="esp1"}
    )
  )[$__range:]
) * 100
```

Wynik szacuje procent czasu, w którym urządzenie było oznaczone jako anomalne, na podstawie dostępnych próbek. Brak próbek nie jest liczony jako 0. Przy mniej niż trzech aktywnych urządzeniach aggregator wysyła 0 mimo braku możliwości detekcji.

## Historia anomalii

Panel typu `State timeline`.

Dla `esp1`:

```promql
max by (device_id) (
  weather_sensor_anomaly{device_id="esp1"}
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
weather_device_online = 0
```

które oznacza, że aggregator działa i uznał urządzenie za niedostępne.

### Nazwy metryk i aktualność

Lokalny Prometheus zachowuje nazwy metryk z kodu aggregatora, bez dodatkowych suffixów jednostek. Wszystkie zapytania zostały do nich dostosowane.

Prometheus ma ustawiony lookback na 20 sekund. Po tym czasie bez nowej próbki bieżąca wartość nie jest już dostępna dla zwykłych selektorów PromQL. Panele niedostępności celowo traktują brak danych jako OFFLINE; panele pogody nie zastępują go zerem. Podsumowanie statusu i procentowe statystyki są wykonywane jako Instant na końcu wybranego zakresu czasu.

## Alerting

Reguła `Weather system offline` jest skonfigurowana w `monitoring/grafana/provisioning/alerting/weather.yml`.

```promql
max(last_over_time(weather_active_devices[20s])) or vector(0)
```

Alert uruchamia się, gdy wynik jest mniejszy niż 1 przez 30 sekund. Grafana ocenia go co 10 sekund. Obejmuje zarówno brak aktywnych urządzeń, jak i brak świeżych metryk agregatora. Błąd zapytania również uruchamia alert. Grafana wysyła przez SMTP wiadomość o awarii i o powrocie systemu.

Sposób konfiguracji SMTP i testowania opisano w głównym [README](README.md).
