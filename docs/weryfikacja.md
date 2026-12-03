# Audyt trzech zadań · 26 listopada 2026

Podstawą porównania jest [polecenie](../.agents/polecenie_zadanie_iot.md). Próby wykonano na Windows z lokalnym Docker Engine w Ubuntu/WSL 2, Compose 5.8.0 i Chrome. Notebook wykonano na Windows z Pythonem 3.14.5 oraz w kontenerze z Pythonem 3.14.10.

| Zadanie | Zakres z polecenia | Wynik |
| --- | --- | --- |
| 1. Pogodynka | Wirtualny czujnik, MQTT, wizualizacja, alert, raport do dwóch stron, wysyłka do chmury | Trzy stacje, wykresy, rzeczywisty e-mail w Mailpit i [raport ze zrzutami](../zadanie1-iot/docs/raport-pogodynka.pdf). [Wysyłka do Grafana Cloud](../zadanie1-iot/docs/grafana-cloud.md) przeszła próbę z lokalnym odbiornikiem. Potwierdzenie na docelowym stosie pozostaje otwarte. |
| 2. Inteligentny pokój | Kilka urządzeń, co najmniej dwie reguły, sterowanie użytkownika, wizualizacja, schemat i zrzuty | Cztery reguły, cztery wirtualne urządzenia wykonawcze, MQTT, panel Angular oraz Grafana. [Schemat](../zadanie2-iot/zadanie2-iot/docs/architektura.md) i [zrzuty scenariuszy](../zadanie2-iot/zadanie2-iot/README.md#demonstracja) są dostępne. |
| 3. Prognozowanie | Publiczny zbiór, statystyki i trend, model, wykresy, wnioski w notebooku lub PDF | [Wykonany notebook](../zadanie3-iot/analiza_powietrza.ipynb) obejmuje wszystkie wymagane części. Model oceniono względem ostatniego pomiaru. |

## Co sprawdzono

| Próba | Obserwacja |
| --- | --- |
| Start wspólnego Compose | Osiem usług uruchomionych. Podczas pierwszej próby Grafana odrzuciła ocenę alertu co 15 s. Po zmianie na 10 s i dodaniu healthchecku wspólny start z `--wait` zakończył się powodzeniem. |
| Tor danych pogodynki | Symulator opublikował pomiary trzech stacji, Prometheus przez OTLP otrzymał `weather_active_devices=3`. Wszystkie 27 zapytań dashboardu zwróciło próbki przez źródło danych Grafany. Sprawdzono też start samodzielnego Compose pogodynki z osobnymi wolumenami i portami testowymi. |
| Ścieżka wysyłki do chmury | Agent z `compose.cloud.yaml` pobrał metryki z działającego laboratorium. Osobny testowy odbiornik w lokalnym Dockerze przyjął Remote Write po HTTPS z Basic Auth i zapisał dziewięć nazw metryk, wszystkie z prefiksem `weather_`. Zapytania z pliku dashboardu zwróciły trzy serie temperatur i jedną serię liczby stacji z etykietą `iot_project="pogodynka"`. |
| Pogoda i pokój | API pokoju zwróciło gotowość, medianę temperatury i wilgotności oraz trzy aktywne stacje. Po zatrzymaniu symulatora pozostało gotowe, a pole `outdoor` przyjęło wartość `null`. Po restarcie pomiary zewnętrzne wróciły. |
| Awaria i anomalia | Przy wszystkich stacjach offline Prometheus raportował 0. Operator odebrał FIRING przez lokalne SMTP. W osobnych próbach potwierdzono 2 aktywne stacje przy wyłączonym ESP2 oraz wskaźnik anomalii ESP3 przy zawyżeniu o 10 °C. Po powrocie zwykłego symulatora liczba stacji wyniosła 3, wskaźnik anomalii 0, a Mailpit odebrał RESOLVED. |
| Reguły i wpływ pogody | Przeszło osiem testów jednostkowych. Cztery pokrywają dotychczasową automatykę, cztery sprawdzają reakcję na świeżą medianę, wygaśnięcie danych, pierwszeństwo scenariusza i odrzucenie wadliwej wiadomości. |
| Pokój przez HTTP | Istniejący `check_demo.py` przeszedł na wspólnym panelu. API odrzuciło błędny pomiar i potwierdziło oczekiwane urządzenia we wszystkich sześciu scenariuszach, w tym na progach i po wyjściu domownika. Wszystkie 12 zapytań dashboardu pokoju zwróciło próbki. |
| Nawigacja | Chrome otworzył stronę startową, oba dashboardy oraz raport na porcie 8080. Raport zawierał pięć obrazów. Przy jego otwieraniu przeglądarka pobierała zasoby wyłącznie lokalnie. |
| Analiza | Ponownie wykonano sześć komórek kodu na dołączonym CSV. Weryfikator potwierdził pięć wykresów i brak błędów wykonania. SHA-256 pliku zgadza się z [manifestem](../zadanie3-iot/outputs/manifest.json). Wynik na teście to MAE 26,82 µg/m³ dla drzewa, wobec 26,89 dla ostatniego pomiaru. |
| Jeden start z przeliczeniem | Profil `analiza` zbudował środowisko i wykonał notebook w Dockerze. Kontener obliczeniowy zakończył się kodem 0. Pod adresem `/analiza/` Nginx zwrócił HTTP 200 i dokładnie ten plik HTML, który opublikował notebook. Potwierdzono sześć prognoz, pięć wykresów, oba dashboardy i aktualne dane trzech stacji. |

## Zakres samodzielnej próby zadania 2

Samodzielny Compose uruchomiono na testowym porcie 18080. Pierwszą próbę przerwał brak miejsca na dysku hosta i błąd I/O. Po odzyskaniu miejsca i restarcie WSL lokalny obraz Grafany 13.3.1 zwracał błąd wykonania `/run.sh`. Ujednolicono wersję Grafany z działającym laboratorium do 13.3.2 i dodano healthcheck. Po ponowieniu wszystkie sześć scenariuszy HTTP przeszło, dashboard załadował się, a jego własny Prometheus zwrócił `room_ready=1`. Samodzielny pokój pracował bez źródła pogody. [Wcześniejsza weryfikacja modułu](../zadanie2-iot/zadanie2-iot/docs/weryfikacja.md).

## Powtórzenie najważniejszych prób

W katalogu głównym uruchom laboratorium, a następnie:

```sh
docker compose exec backend python -m unittest discover -v
python zadanie2-iot/zadanie2-iot/scripts/check_demo.py
```

Test HTTP zmienia warunki w pokoju i kończy scenariuszem Komfort. Kroki próby alarmowej opisuje [instrukcja pogodynki](../zadanie1-iot/docs/README.md). Pełne przeliczenie danych opisuje [instrukcja notebooka](../zadanie3-iot/docs/README.md).
