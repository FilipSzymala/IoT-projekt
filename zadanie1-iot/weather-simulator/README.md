# Weather Simulator

Zadaniem aplikacji jest symulowanie napływania realnych danych z 3 mikrokontrolerów udostępniających regularny heartbeat w postaci danych pogodowych: temperatury, ciśnienia i wilgotności.

## Spis treści

- [Działanie](#działanie)
- [Uruchomienie](#uruchomienie)
  - [Linux](#linux)
  - [Windows](#windows)
- [Konfiguracja](#konfiguracja)
- [Dostępne flagi](#dostępne-flagi)
- [Model generowania danych](#model-generowania-danych)

## Działanie

Każde urządzenie działa jako osobny klient MQTT i publikuje dane na dedykowanym ustawionym w [konfiguracji](#konfiguracja) topicu:

```text
iot/fszymala/weather/esp1/telemetry
iot/fszymala/weather/esp2/telemetry
iot/fszymala/weather/esp3/telemetry
```

Przykładowa wiadomość:

```json
{
  "device_id": "esp1",
  "temperature": 21.34,
  "humidity": 58.21,
  "pressure": 1012.87
}
```

Symulowane urządzenia znajdują się w tym samym środowisku, dlatego generowane przez nie wartości są do siebie zbliżone. Każdy sensor posiada jednak własny niewielki błąd pomiarowy oraz losowy szum.

Domyślnie każde urządzenie publikuje nowy pomiar co 5 sekund.

## Uruchomienie

W Docker Compose symulator uruchamia się automatycznie. Scenariusze testowe opisano w głównym [README](../README.md). Przy ręcznym uruchomieniu przejdź do katalogu `weather-simulator` i upewnij się, że broker działa.

### Linux

Uruchom:

```bash
./run.sh
```

Argumenty można przekazać bezpośrednio do skryptu:

```bash
./run.sh --anomaly esp3
```

### Windows

PowerShell:

```powershell
.\run.ps1
```

Argumenty można przekazać bezpośrednio do skryptu:

```powershell
.\run.ps1 --offline esp2
```

## Konfiguracja

Konfigurację można ustawić za pomocą pliku `.env`:

```env
MQTT_BROKER=localhost
MQTT_PORT=1883
MQTT_TOPIC_PREFIX=iot/fszymala/weather
SIMULATOR_INTERVAL=5
```

## Dostępne flagi

### `--interval`

Częstotliwość generowania danych w sekundach:

```bash
python __main__.py --interval 2
```

### `--offline`

Symuluje niedostępność wybranego urządzenia:

```bash
python __main__.py --offline esp2
```

Dostępne wartości:

```text
esp1
esp2
esp3
```

### `--anomaly`

Symuluje uszkodzony sensor temperatury. Wskazane urządzenie raportuje temperaturę zawyżoną o 10°C:

```bash
python __main__.py --anomaly esp3
```

Dostępne wartości:

```text
esp1
esp2
esp3
```

Flagi oczywiście można ze sobą łączyć:

```bash
python __main__.py --interval 2 --anomaly esp3
```

## Model generowania danych

Symulator generuje wspólne środowisko pogodowe dla wszystkich urządzeń. Temperatura i wilgotność zmieniają się płynnie w zależności od aktualnej pory dnia, natomiast ciśnienie zmienia się wolniej.

Każdy sensor dodaje do wspólnej wartości własny niewielki bias oraz szum pomiarowy. Dzięki temu trzy urządzenia mierzą te same warunki, ale zwracają lekko różniące się wyniki.

Symulator działa w czasie rzeczywistym i publikuje wygenerowane dane przez MQTT do skonfigurowanego brokera.
