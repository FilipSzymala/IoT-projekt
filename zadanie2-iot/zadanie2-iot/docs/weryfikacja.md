# Weryfikacja

Sprawdzono 20.11.2026 w Docker Desktop z Docker Compose i w Chrome.

| Sprawdzenie | Wynik |
| --- | --- |
| Budowa obrazów i start | Mosquitto, Python i dashboard uruchomione. Angular skompilowany przez `npm ci` i `npm run build`. |
| Reguły Python | 4 testy, w tym progi 50%, 60%, 35 µg/m³ i 28°C. Wszystkie przeszły. |
| Test HTTP | 6 scenariuszy i odrzucenie błędnego pomiaru. Przy identycznej temperaturze i jakości powietrza wyjście domownika wyłączyło samą klimatyzację. |
| MQTT | `mosquitto_sub` potwierdził pomiar w `room/sensors` i stany urządzeń w `room/actuators`. |
| Dashboard | 4 scenariusze uruchomione przyciskami. Sprawdzono widok o szerokości 390 px i odnośnik Grafana. |
| Czas scenariusza | Po 60 sekundach wróciły pomiary losowe. |
| Przerwa w działaniu MQTT | Po zatrzymaniu brokera panel ukrył pomiary i zablokował scenariusze. Po jego ponownym starcie odczyty i sterowanie wróciły bez przeładowania strony. |

Zrzuty w `docs/zrzuty/` pochodzą z uruchomionego panelu, po potwierdzeniu każdego scenariusza.

## Grafana

21.11.2026 uruchomiono projekt przez Docker Compose i otwarto Grafanę z panelu Angular jako anonimowy użytkownik. Wszystkie 12 zapytań składających się na osiem paneli zwróciło próbki przez API Grafany. W przeglądarce sprawdzono bieżące odczyty, linie progów i oś czasu pracy urządzeń. [Podgląd działającej Grafany](zrzuty/05-grafana.jpg).
