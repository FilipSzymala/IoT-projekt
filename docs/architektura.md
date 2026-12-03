# Jak współpracują zadania

```mermaid
flowchart LR
    ESP["1 · Trzy stacje pogodowe"] -->|telemetria MQTT| M[Mosquitto]
    M --> A[Agregator]
    A -->|mediany MQTT| M
    M <-->|pogoda, pomiary, polecenia, stany| R["2 · Inteligentny pokój"]
    A -->|OTLP HTTP co 5 s| P[Prometheus]
    R -->|/metrics co 2 s| P
    P --> G[Grafana]
    G -->|alarm SMTP| E[Mailpit]
    UI["Panel na localhost:8080"] <-->|/api| R
    UI -->|/grafana/| G
    CSV["3 · CSV z Pekinu"] --> N[Notebook]
    N --> HTML[raport.html]
    UI -->|/analiza/| HTML
```

Jeden broker, Prometheus i Grafana wystarczają do obu symulacji. Pogodynka wysyła metryki OTLP, a Prometheus pobiera metryki pokoju przez HTTP. Oba dashboardy korzystają z tej samej bazy szeregów czasowych. Identyfikatory źródeł `prometheus` i `room-prometheus` zachowują zgodność z zapisanymi panelami. Nginx obsługuje panel Angular, API, ścieżkę Grafany i raport HTML. Wspólny Compose korzysta z definicji pojedynczych zadań przez `extends`.

## Umowa między pogodynką a pokojem

Stacje publikują JSON na `iot/fszymala/weather/<esp1|esp2|esp3>/telemetry`. Agregator co 5 s wysyła mediany aktywnych stacji do `iot/fszymala/weather/summary`. Oba końce połączenia pobierają nazwę tematu ze zmiennej `WEATHER_SUMMARY_TOPIC`. Publikacja ma QoS 0 i wyłączone `retain`. Przykładowy komunikat przy trzech stacjach:

```json
{"active_devices":3,"temperature":18.2,"humidity":66.5,"pressure":1013.1}
```

Po 15 s bez odczytu agregator pomija daną stację. Przy braku wszystkich stacji wysyła `{"active_devices":0}`. Pokój odrzuca także medianę starszą niż 12 s od odbioru i zapomina ją po utracie połączenia MQTT. Przy utracie wyłącznie pogodynki działa dalej ze swoim symulatorem.

W cyklu dwusekundowym pokój dodaje do swojej temperatury i wilgotności 6% różnicy między odczytem zewnętrznym a bieżącą wartością wewnętrzną oraz dotychczasowe losowe zakłócenie. Przykładowo przy 24 °C w środku i 14 °C na zewnątrz sam wpływ pogody wynosi −0,6 °C w jednym kroku. Zakres modelu to 18–34 °C i 30–80% wilgotności. PM2.5 oraz obecność mają własne źródła w pokoju. Ciśnienie służy do monitoringu pogodynki.

Komenda z panelu trafia przez HTTP na `room/command`. Przez 60 s wybrany scenariusz ustala pomiary i obecność. Następnie symulacja podejmuje obliczenia od tych wartości. Backend publikuje pomiary na `room/sensors`, a wyliczone stany urządzeń na `room/actuators`. Panel pokazuje medianę zewnętrzną, liczbę stacji i tryb pracy.

## Miejsce analizy historycznej

Raport jest dostępny od startu z lokalnego pliku. Modele można ponownie dopasować osobno, uruchamiając notebook. Dane z Pekinu kończą się w grudniu 2014 r., więc wynik opisuje styczeń 2015 r. Automatyka oczyszczacza korzysta z bieżącego czujnika pokoju. Dzięki temu można omówić prognozowanie PM2.5 i jednocześnie pokazać działanie urządzenia na właściwych danych.
