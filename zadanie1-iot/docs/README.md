# Zadanie 1 · Pogodynka

Trzy wirtualne stacje publikują temperaturę, wilgotność i ciśnienie tego samego otoczenia. Agregator w Pythonie liczy medianę aktywnych stacji i sprawdza ich dostępność. Przy trzech aktywnych urządzeniach oznacza odchylenie od mediany większe niż 2 °C, 10 punktów procentowych wilgotności lub 5 hPa. Połączenie z pokojem wykorzystuje te same mediany. [Schemat całości](../../docs/architektura.md).

## Pokaz w laboratorium

1. Otwórz [dashboard pogodynki](http://localhost:8080/grafana/d/fiphwsj/pogodynka). W podsumowaniu odczytaj stan HEALTHY, liczbę stacji i mediany. Zakładki ESP pokazują też wykresy w czasie.
2. W katalogu głównym wykonaj `docker compose stop simulator`. Po wygaśnięciu pomiarów liczba aktywnych stacji spadnie do zera, a [panel pokoju](http://localhost:8080/) przejdzie na własny symulator.
3. Obserwuj [Mailpit](http://localhost:8025/). Ocena alertu odbywa się co 10 s, próg musi się utrzymać przez 30 s, a wysyłka uwzględnia grupowanie powiadomień. Wiadomość FIRING potwierdza przejście całej ścieżki SMTP.
4. Wykonaj `docker compose start simulator`. Wrócą trzy stacje i wpływ temperatury oraz wilgotności na pokój. Po aktualizacji grupy powiadomień w skrzynce pojawi się RESOLVED.

Scenariusze jednej niedostępnej stacji i uszkodzonego czujnika opisuje [instrukcja modułu](../README.md#scenariusze-testowe). Wspólny Compose udostępnia te same nazwy usług.

## Materiał do oddania

[Dwustronicowy raport](raport-pogodynka.pdf) zawiera architekturę, fragment kodu czujnika i zrzuty ekranu z działającej instalacji lokalnej. Wymaganą wysyłkę i wizualizację w chmurze przygotowuje [wariant Grafana Cloud](grafana-cloud.md). Potwierdzeniem tego etapu jest świeży wykres na docelowym stosie.
