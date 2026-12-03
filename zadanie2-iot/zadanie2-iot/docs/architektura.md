# Architektura

```mermaid
flowchart LR
    A[Angular przez Nginx] -->|HTTP GET: odczyt stanu| P[Python: API]
    A -->|HTTP POST: wybór scenariusza| P
    P -->|room/command| M[Mosquitto]
    M -->|room/command| S[Python: symulator]
    S -->|room/sensors| M
    M -->|room/sensors| R[Python: automatyka]
    R -->|room/actuators| M
    R -->|aktualny stan| P
    A -->|/grafana/| G[Grafana]
    G -->|PromQL| T[Prometheus]
    T -->|GET /metrics co 2 s| P
```

Compose uruchamia pięć kontenerów. W jednym procesie Python działają symulator, reguły i API. Nginx podaje pliki Angulara, kieruje żądania `/api/` do Pythona, a `/grafana/` do Grafany. Na komputerze dostępny jest port dashboardu. Broker działa w prywatnej sieci Compose i w tym środowisku demonstracyjnym przyjmuje klientów bez logowania.

| Temat MQTT | Wiadomość |
| --- | --- |
| `room/sensors` | `humidity` w %, `pm25` w µg/m³, `temperature` w °C i `presence` jako wartość logiczna |
| `room/actuators` | Wartości logiczne `dehumidifier`, `humidifier`, `purifier` i `ac` |
| `room/command` | Cztery pola pomiaru wybranego w dashboardzie scenariusza |

Każdy pomiar przechodzi przez brokera przed obliczeniem stanu urządzeń. Pomiary i stany są publikowane z QoS 1 oraz flagą `retain`, dzięki której nowy subskrybent może odczytać ostatnią wiadomość. Komendy mają QoS 1 i wygasają w symulatorze po 60 sekundach. Broker nie przechowuje ich dla nowych subskrybentów ani nie zapisuje danych na dysku.

Panel odpytuje API mniej więcej co 2 sekundy. API oznacza odczyt jako niedostępny po rozłączeniu z brokerem lub po 8 sekundach bez nowego pomiaru. Po przywróceniu połączenia Python automatycznie wznawia publikowanie. Panel czeka wtedy na nowy pomiar.

## Połączenie z pogodynką we wspólnym projekcie

W głównym Compose backend subskrybuje także `iot/fszymala/weather/summary`. Co 2 s świeża mediana zewnętrzna przesuwa temperaturę i wilgotność pokoju w kierunku warunków na zewnątrz. PM2.5 i obecność nadal zmieniają się w pokoju. Scenariusz użytkownika ma pierwszeństwo przez 60 s. Po zaniku pogody backend kontynuuje symulację samodzielnie. Panel pokazuje, który tryb jest aktywny. [Schemat i kontrakt MQTT](../../../docs/architektura.md).

