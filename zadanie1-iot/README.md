# Pogodynka

Lokalny system monitorowania trzech urządzeń pogodowych. Symulator i aggregator zachowują dotychczasową logikę; MQTT, przechowywanie metryk, dashboard i alerting działają w Docker Compose.

## Spis treści

- [Uruchomienie](#uruchomienie)
- [Scenariusze testowe](#scenariusze-testowe)
- [Alerty mailowe](#alerty-mailowe)
- [Dane i konfiguracja](#dane-i-konfiguracja)
- [Dokumentacja](#dokumentacja)

## Uruchomienie

Wymagany Docker z Compose v2. Z katalogu głównego projektu:

```bash
docker compose up -d --build
```

Nie trzeba tworzyć `.env`, aby uruchomić wersję demonstracyjną. Przy pierwszym uruchomieniu Docker pobiera obrazy i zależności. Grafana automatycznie wczytuje źródło danych, dashboard i regułę alertu.

| Usługa | Adres lokalny |
| --- | --- |
| Grafana | http://localhost:3000 |
| Prometheus | http://localhost:9090 |
| Mailpit | http://localhost:8025 |
| Mosquitto | localhost:1883 |

Domyślne logowanie do Grafany: `admin` / `admin` (Grafana może poprosić o zmianę hasła). Dashboard `Pogodynka` znajduje się w menu Dashboards. Można też otworzyć http://localhost:3000/d/fiphwsj/pogodynka.

Status i logi:

```bash
docker compose ps
docker compose logs -f aggregator simulator
docker compose logs grafana prometheus
```

## Scenariusze testowe

### HEALTHY

```bash
docker compose up -d simulator aggregator
```

### DEGRADED

Zatrzymaj domyślny symulator przed uruchomieniem drugiego klienta z tymi samymi urządzeniami:

```bash
docker compose stop simulator
docker compose run --rm simulator python __main__.py --offline esp2
```

Po przekroczeniu 15 sekund od ostatniego pomiaru ESP2 system ma dwa aktywne urządzenia. Zakończ scenariusz przez Ctrl+C.

### Anomalia

```bash
docker compose stop simulator
docker compose run --rm simulator python __main__.py --anomaly esp3
```

ESP3 raportuje temperaturę zawyżoną o 10°C. System nadal jest HEALTHY pod względem dostępności, a panel anomalii wskazuje problem. Zakończ scenariusz przez Ctrl+C.

### OFFLINE i powrót systemu

```bash
docker compose stop simulator
```

Po upływie timeoutu urządzeń agregator wyśle liczbę aktywnych urządzeń równą 0. Grafana ocenia alert co 10 sekund. Po 30 sekundach utrzymywania się awarii i 10 sekundach grupowania powiadomienie pojawi się w Mailpit.

Można również zatrzymać sam aggregator:

```bash
docker compose stop aggregator
```

Reguła wykryje brak świeżych metryk po 20 sekundach, o ile Grafana działa. Przywrócenie systemu:

```bash
docker compose up -d simulator aggregator
```

Po rozwiązaniu alertu Grafana wysyła powiadomienie RESOLVED. Czas dostarczenia zależy też od grupowania powiadomień (1 minuta).

## Alerty mailowe

### Mailpit (domyślnie)

Alerty trafiają do lokalnej skrzynki http://localhost:8025. Nie wymagają konta pocztowego ani internetu. Adres `operator@example.test` jest przykładowym odbiorcą lokalnym.

Test SMTP: Grafana → Alerting → Contact points → Weather Email → Test (jeśli provisionowany kontakt jest tylko do odczytu, użyj scenariusza OFFLINE powyżej).

### Rzeczywisty email (opcjonalnie)

Skopiuj `.env.example` do `.env` i zmień ustawienia SMTP. Przykład Gmail:

```env
SMTP_HOST=smtp.gmail.com:587
SMTP_USER=twoj-adres@gmail.com
SMTP_PASSWORD=haslo_aplikacji
SMTP_FROM_ADDRESS=twoj-adres@gmail.com
SMTP_STARTTLS_POLICY=MandatoryStartTLS
ALERT_EMAIL=adres-odbiorcy@example.com
```

W Gmail potrzebne jest hasło aplikacji (jeżeli konto umożliwia jego wygenerowanie) i włączona weryfikacja dwuetapowa. Nie wpisuj zwykłego hasła konta. Dla innego dostawcy użyj jego parametrów SMTP. Nie commituj `.env`.

Po zmianie konfiguracji:

```bash
docker compose up -d --force-recreate grafana
```

Grafana musi działać, aby ocenić alert i wysłać mail. Wyłączenie całego komputera wymaga zewnętrznego monitoringu; lokalny system nie może zgłosić własnego wyłączenia.

## Dane i konfiguracja

- `monitoring/grafana/dashboards/pogodynka.json` – eksport V2 dashboardu, 27 paneli, 4 zakładki. Zachowano layout i konfigurację wizualizacji, zmieniono datasource, nazwy metryk, ustawiono odświeżanie co 5 s i zapytania Instant dla bieżącego statusu oraz procentu anomalii.
- `monitoring/grafana/provisioning/alerting/weather.yml` – reguła OFFLINE, kontakt mailowy i routing. To nowa konfiguracja, nie eksport reguły z chmury.
- `monitoring/prometheus/prometheus.yml` – lokalny OTLP i nazwy metryk zgodne z kodem aggregatora.

Dane historyczne pozostają w wolumenie Prometheusa przez maksymalnie 30 dni. Grafana i Mailpit również mają własne wolumeny. Nie przeniesiono historii z Grafana Cloud.

```bash
docker compose down
```

Zatrzymuje środowisko bez usuwania danych. `docker compose down -v` usuwa również lokalną historię, konfigurację zapisaną w bazie Grafany i wiadomości Mailpit.

Dashboard jest zarządzany z pliku; zmiany w GUI mogą zostać nadpisane przy aktualizacji pliku. Wyeksportuj zmieniony dashboard V2 i zastąp plik w repozytorium, jeśli chcesz utrwalić zmiany. Adresy usług są dostępne wyłącznie na localhost; broker pozwala na anonimowy dostęp w środowisku demonstracyjnym. Nie wystawiaj tych usług publicznie bez zabezpieczeń.

## Dokumentacja

- [Weather Simulator](weather-simulator/README.md)
- [Weather Aggregator](README_aggregator.md)
- [Grafana Dashboard](README_dashboard.md)

Wyniki uruchomienia w laboratorium, w tym sprawdzenie importu V2 i eksportu OTLP, zawiera [audyt trzech zadań](../docs/weryfikacja.md). [Instrukcja wspólnego startu](../README.md).
