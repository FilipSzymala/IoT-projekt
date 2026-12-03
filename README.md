# Laboratorium IoT

Trzy zadania pokazują kolejne zastosowania pomiarów środowiskowych. Pogodynka mierzy warunki na zewnątrz, inteligentny pokój reaguje na pogodę i polecenia domownika, a notebook sprawdza, z jakim błędem można przewidzieć stężenie pyłu na podstawie publicznych pomiarów z Pekinu.

## Prezentacja trzech zadań

Na tym komputerze **kliknij dwukrotnie [Prezentacja.cmd](Prezentacja.cmd)**. Skrypt korzysta z Dockera w Ubuntu pod WSL. Uruchamia obie symulacje i przelicza notebook. Gdy trzy stacje raportują pogodę, pokój odbiera pomiary, a nowy raport i Grafana są dostępne, otwiera wspólny panel w przeglądarce. Na czas pokazu pozostaw okno skryptu otwarte. Po prezentacji naciśnij w nim **Enter**, aby zatrzymać usługi z zachowaniem ich danych.

1. W menu panelu otwórz **1. Pogodynka**. Pokaż trzy stacje i wykres temperatury jednej z nich.
2. Wróć do **2. Inteligentny pokój**. Pokaż odczyt zewnętrzny, kliknij **Wilgotno i gorąco**, a następnie **Wychodzę**. Przy 31 °C klimatyzacja wyłączy się po wyjściu domownika.
3. Otwórz **3. Prognoza PM2.5**. Pokaż wykres prognozy na sześć godzin i porównanie błędu z ostatnim pomiarem.

Ten sam start jest dostępny z PowerShella jako `.\Prezentacja.cmd`. Gdy uzupełnisz dane dostępu do [Grafana Cloud](zadanie1-iot/docs/grafana-cloud.md), możesz dołączyć wysyłkę pogodynki poleceniem `.\Prezentacja.cmd --cloud`.

## Uruchomienie przez Docker Compose

W katalogu zawierającym ten plik uruchom Docker z Compose 2.24.4 lub nowszym. Pierwsza budowa pobiera obrazy i biblioteki. Kolejne pokazy korzystają z lokalnych obrazów, dołączonego CSV i zapisanego raportu.

```sh
docker compose up -d --build --wait
```

Na tym komputerze Docker działa w Ubuntu pod WSL. Z PowerShella, w katalogu projektu, można uruchomić cały pokaz jednym poleceniem. Pozostaw terminal otwarty na czas prezentacji. Ctrl+C zatrzymuje usługi w tym trybie.

```powershell
wsl -d Ubuntu -- docker compose up --build
```

Otwórz **[panel laboratorium](http://localhost:8080/)**. Górne menu prowadzi do trzech zadań. Pierwsza mediana zewnętrzna pojawia się po kilku cyklach pomiarowych.

Aby w tym samym uruchomieniu także **przeliczyć notebook od początku**, użyj poniższej wersji polecenia. Profil `analiza` dołącza jednorazowe zadanie obliczeniowe. Panel udostępnia poprzedni raport podczas obliczeń, a po ich zakończeniu można odświeżyć stronę.

```sh
docker compose --profile analiza up --build
```

W PowerShellu z Dockerem w Ubuntu odpowiednikiem jest `wsl -d Ubuntu -- docker compose --profile analiza up --build`. Do zakończenia pracy i usunięcia także kontenera obliczeniowego służy `docker compose --profile analiza down`.

| Zadanie | Co zobaczysz | Dokumentacja |
| --- | --- | --- |
| 1. [Pogodynka](http://localhost:8080/grafana/d/fiphwsj/pogodynka) | Trzy stacje, mediana, historia i alarm utraty pomiarów w [Mailpit](http://localhost:8025/) | [Przebieg pokazu i raport](zadanie1-iot/docs/README.md) |
| 2. [Inteligentny pokój](http://localhost:8080/) | Wpływ pogody, obecność domownika, cztery urządzenia i [historia pracy](http://localhost:8080/grafana/d/inteligentny-pokoj/inteligentny-pokoj) | [Reguły i przepływ danych](zadanie2-iot/zadanie2-iot/docs/architektura.md) |
| 3. [Prognoza PM2.5](http://localhost:8080/analiza/) | Wykonany notebook z pięcioma wykresami i prognozą na sześć godzin | [Dane, wynik i powtórzenie analizy](zadanie3-iot/docs/README.md) |

## Obsługa

```sh
docker compose ps
docker compose logs --tail 30 aggregator backend grafana
docker compose down
```

Polecenia wykonuj w katalogu głównym, używając tej samej instalacji Dockera. W PowerShellu z silnikiem w Ubuntu poprzedź je `wsl -d Ubuntu --`. Zatrzymanie przez `down` zachowuje historię metryk i pocztę w wolumenach projektu `iot-lab`.

Panel nasłuchuje na porcie 8080, Mailpit na 8025, Prometheus na 9090, a MQTT na 1883. Wszystkie porty hosta są przypisane do pętli zwrotnej. Jeśli 8080 jest zajęty, wpisz `DASHBOARD_PORT=8081` do pliku `.env` obok głównego `compose.yaml`. Gdy działa samodzielna wersja zadania na tych samych portach, zatrzymaj ją poleceniem `docker compose stop` w jej własnym katalogu przed wspólnym pokazem.

Szczegóły połączeń i zachowania przy awarii opisuje [architektura](docs/architektura.md). Zakres sprawdzeń i zgodność z poleceniem zawiera [audyt](docs/weryfikacja.md).

Do zaliczenia zadania 1 można włączyć [wysyłkę pogodynki do Grafana Cloud](zadanie1-iot/docs/grafana-cloud.md). Osobny plik Compose dodaje ją do tego samego uruchomienia.
