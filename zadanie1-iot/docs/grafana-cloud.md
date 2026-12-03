# Zadanie 1 · Pokaz w Grafana Cloud

Wariant chmurowy dodaje do laboratorium jedną usługę, `weather-cloud`. Co 15 sekund pobiera z lokalnego Prometheusa metryki `weather_*` agregatora, dodaje etykietę `iot_project="pogodynka"` i wysyła próbki do Grafana Cloud Metrics przez HTTPS. Dzięki etykiecie wykres pokazuje dane z tej demonstracji. Lokalny panel, automatyka pokoju i alerty Mailpit działają także po zatrzymaniu wysyłki. [Federacja Prometheusa](https://prometheus.io/docs/prometheus/latest/federation/) · [Remote Write w Grafana Cloud](https://grafana.com/docs/grafana-cloud/send-data/metrics/metrics-prometheus/).

## Podłączenie własnego stosu

1. W Grafana Cloud Portal otwórz swój stos. Na karcie **Prometheus** wybierz **Details**. Skopiuj nazwę hosta z adresu Remote Write oraz numeryczny identyfikator instancji Metrics. Adres panelu `nazwastacku.grafana.net` służy do oglądania dashboardów. Adres Remote Write znajdziesz osobno w szczegółach usługi.
2. Użyj tokenu Cloud Access Policy dla tego stosu z zakresem `metrics:write`. W głównym katalogu projektu uzupełnij lokalny plik `.env.cloud`. W nowej kopii projektu utwórz go z [.env.cloud.example](../../.env.cloud.example). Token jest przekazywany agentowi jako plik Docker Compose pod `/run/secrets/`. [Poświadczenia Grafana Cloud](https://grafana.com/docs/grafana-cloud/platform/security-and-account-management/security-and-access/authentication-and-permissions/access-policies/manage-cloud-data-source-credentials/).
3. Gdy [lokalne laboratorium](../../README.md) działa, uruchom wysyłkę z katalogu głównego projektu:

   ```powershell
   wsl -d Ubuntu -- docker compose --env-file .env.cloud -f compose.yaml -f compose.cloud.yaml up -d --no-deps weather-cloud
   ```

   Aby od razu uruchomić symulacje, wysyłkę i pełne przeliczenie notebooka, użyj:

   ```powershell
   wsl -d Ubuntu -- docker compose --env-file .env.cloud -f compose.yaml -f compose.cloud.yaml --profile analiza up --build
   ```

   W terminalu z natywnym Dockerem zacznij polecenie od `docker compose`. Jeśli konfigurację portów lub SMTP przechowujesz we własnym głównym `.env`, dodaj `--env-file .env` przed `--env-file .env.cloud` w poleceniu uruchamiającym całość.

## Wykres w chmurze

W swoim stosie wybierz **Dashboards → New → Import**, wczytaj [dashboard pogodynki](../monitoring/grafana/pogodynka-cloud.json), wskaż źródło Prometheus odpowiadające instancji Cloud Metrics i zatwierdź import. Dashboard pokazuje temperatury ESP1, ESP2 i ESP3 oraz liczbę aktywnych stacji. Na pierwsze punkty poczekaj kilka cykli. [Import dashboardu](https://grafana.com/docs/grafana/latest/visualizations/dashboards/build-dashboards/import-dashboards/).

W **Explore** tego samego stosu możesz odczytać wiek ostatniej próbki w sekundach:

```promql
time() - timestamp(weather_active_devices{iot_project="pogodynka"})
```

Świeża próbka ma wiek rzędu sekund lub dziesiątek sekund. Do zaliczenia wykonaj zrzut dashboardu na Twoim stosie z widocznym adresem panelu, aktualnym zakresem czasu i wartościami trzech stacji. W dwustronicowym raporcie taki zrzut może zastąpić lokalny wykres na stronie 1. Strona 2 dokumentuje faktyczne dostarczenie alertu do Mailpit.

## Diagnostyka i zakończenie

Jeśli wykres pozostaje pusty, sprawdź lokalny panel pogodynki i log wysyłki:

```powershell
wsl -d Ubuntu -- docker compose --env-file .env.cloud -f compose.yaml -f compose.cloud.yaml logs --tail 30 weather-cloud
```

Przy odpowiedzi 401 lub 403 sprawdź, czy host i identyfikator pochodzą z tej samej instancji, a token ma zakres `metrics:write`. Po zmianie tokenu wykonaj polecenie startu usługi z opcją `--force-recreate`. Jeśli wysyłka działa, a w Explore brakuje serii, sprawdź wybór źródła Prometheus i przedział ostatnich 15 minut.

Wysyłkę zakończysz poleceniem:

```powershell
wsl -d Ubuntu -- docker compose --env-file .env.cloud -f compose.yaml -f compose.cloud.yaml stop weather-cloud
```
