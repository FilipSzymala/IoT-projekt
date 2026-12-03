# Kontekst projektu IoT

Źródłem wymagań jest [polecenie trzech zadań](polecenie_zadanie_iot.md). Miejsce startu i nawigacji to [główny README](../README.md). Wyniki prób i otwarte wymaganie dydaktyczne opisuje [audyt](../docs/weryfikacja.md).

## Zadanie 1 · zewnętrzna pogoda

Kod w `zadanie1-iot/weather-simulator/` generuje dane ESP1–ESP3, a `zadanie1-iot/agregator.py` wyznacza mediany, dostępność i odchylenia. Agregator wysyła metryki OTLP do Prometheusa. W integracji publikuje też `iot/fszymala/weather/summary`. Własny Compose pogodynki umożliwia samodzielny pokaz. Reguła OFFLINE w Grafanie ma okres oceny 10 s i okres oczekiwania 30 s. Przy zmianach sprawdzić status HEALTHY, anomalię ESP3, utratę pomiarów, FIRING i RESOLVED. [Dokumentacja zadania](../zadanie1-iot/docs/README.md).

## Zadanie 2 · pokój

Właściwy katalog to `zadanie2-iot/zadanie2-iot/`. Python obsługuje pomiary, MQTT, reguły i HTTP, Angular pokazuje stan, Nginx udostępnia API i Grafanę. Cztery reguły dotyczą nawilżacza, osuszacza, oczyszczacza i klimatyzacji. Użytkownik wybrał rzeczywisty wpływ pogody na symulację. Temperatura i wilgotność reagują na świeżą medianę, a zadany ręcznie scenariusz zachowuje pierwszeństwo przez 60 s. Sprawdzaj progi, utratę zewnętrznych danych i powrót po scenariuszu. [Kontrakt i architektura](../docs/architektura.md).

## Zadanie 3 · analiza historyczna

W `zadanie3-iot/` są oryginalny CSV UCI, notebook, skrypt wykonujący i raport HTML. Raport dotyczy Pekinu z lat 2010–2014 oraz pierwszych sześciu godzin 2015 r. Model oceniamy na podziale czasowym i porównujemy z ostatnim odczytem. W domyślnym starcie Nginx podaje gotowy HTML. Pełne przeliczenie wykonuje `run_report.py`. Profil Compose `analiza` uruchamia je razem z symulacjami. Nginx czyta raport udostępniony atomowo po zakończeniu obliczeń. [Dane i odtworzenie](../zadanie3-iot/docs/README.md).

## Decyzje wspólne

Główny `compose.yaml` uruchamia projekt `iot-lab` z pojedynczym brokerem, Prometheusem i Grafaną. Wspólne ustawienia monitoringu są w `infra/`. Zachować osobne źródła pomiarów wewnętrznych i zewnętrznych, samodzielne punkty startu modułów oraz jedno wejście na localhost:8080. Publiczne dane archiwalne służą do oceny prognozy. Domyślny pokaz ma działać lokalnie. Użytkownik wybrał demonstrację w swoim stosie Grafana Cloud. Opcjonalny `compose.cloud.yaml` uruchamia agenta Remote Write tylko dla metryk pogodynki. [Instrukcja, dashboard i sposób potwierdzenia](../zadanie1-iot/docs/grafana-cloud.md). Test HTTPS z lokalnym odbiornikiem przeszedł. Przed uznaniem wymagania za spełnione trzeba potwierdzić świeże serie w docelowym stosie. Prywatne ustawienia użytkownik wpisuje do głównego `.env.cloud`.
