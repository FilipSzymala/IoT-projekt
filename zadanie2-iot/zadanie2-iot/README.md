# Zadanie 2 - inteligentny pokój

Python symuluje wilgotność, PM2.5, temperaturę i obecność domownika. Mosquitto przekazuje pomiary i stany urządzeń przez MQTT. Panel Angular pokazuje bieżące odczyty i pozwala sprawdzić cztery scenariusze.

## Uruchomienie

Rozpakuj ZIP i otwórz terminal w folderze `zadanie2-iot`. Uruchom Docker Desktop albo Docker Engine z Compose, a następnie wykonaj:

```sh
docker compose up --build --wait
```

Otwórz [panel](http://localhost:8080). Pierwszy start pobiera obrazy i zależności. Jeśli port 8080 jest zajęty, ustaw `DASHBOARD_PORT=8081` w pliku `.env` obok `compose.yaml` i otwórz `http://localhost:8081`.

Zatrzymanie: `docker compose down`. Logi: `docker compose logs -f`.

## Reguły

| Urządzenie | Kiedy pracuje |
| --- | --- |
| Osuszacz | Wilgotność > 60% |
| Nawilżacz | Wilgotność < 50% |
| Oczyszczacz | PM2.5 > 35 µg/m³ |
| Klimatyzacja | Temperatura > 28°C i domownik jest w domu |

Urządzenie wyłącza się, gdy jego warunek przestaje być spełniony. W przedziale 50-60% oba urządzenia regulujące wilgotność są wyłączone. 35 µg/m³ to umowny próg demonstracyjny.

## Demonstracja

Kliknij scenariusz i poczekaj na potwierdzenie. Symulator utrzymuje wybrane warunki przez 60 sekund.

| Scenariusz | Oczekiwana reakcja |
| --- | --- |
| [Wilgotno i gorąco](docs/zrzuty/01-wilgotno-i-goraco.png) | Pracują osuszacz, oczyszczacz i klimatyzacja. |
| [Sucho](docs/zrzuty/02-sucho.png) | Pracuje nawilżacz. |
| [Wychodzę](docs/zrzuty/03-wyjscie.png) | Klimatyzacja gaśnie mimo 31°C. |
| [Komfort](docs/zrzuty/04-komfort.png) | Wszystkie urządzenia są wyłączone. |

### Grafana

Kliknij **Grafana** w panelu Angular lub otwórz [dashboard Inteligentny pokój](http://localhost:8080/grafana/d/inteligentny-pokoj/inteligentny-pokoj). Przy zmianie portu odnośnik w Angularze zadziała pod nowym adresem. Lokalny podgląd działa bez logowania.

Żeby zobaczyć działanie klimatyzacji, wybierz **Wilgotno i gorąco**, odczekaj kilka sekund, a następnie wybierz **Wychodzę**. Na osi czasu zobaczysz, że po wyjściu domownika klimatyzacja się wyłączyła, choć temperatura nadal wynosiła 31°C.

Prometheus pobiera pomiary co 2 sekundy. Historia zaczyna się od uruchomienia zbierania danych i jest zapisywana w wolumenie Dockera. Compose automatycznie wczytuje źródło danych i [definicję dashboardu](monitoring/dashboards/room.json).

## Testy

Testy wszystkich modułów wymagają Pythona 3.11+ i zależności z `backend/requirements.txt`. Po starcie Compose można je też wykonać poleceniem `docker compose exec backend python -m unittest discover -v`. Polecenia poniżej dotyczą samodzielnego projektu. [Uruchomienie trzech zadań](../../README.md).

```sh
python -m unittest discover -s backend -v
python scripts/check_demo.py
```

Druga komenda wymaga uruchomionego projektu i zmienia scenariusze podczas testu. Przy innym porcie podaj `--url http://127.0.0.1:8081`.

[Schemat architektury](docs/architektura.md) · [Weryfikacja](docs/weryfikacja.md) · [Źródła](docs/research.md)
