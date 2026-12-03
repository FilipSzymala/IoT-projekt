# Zadanie 3 · Jakość powietrza i prognoza

Otwórz [raport w laboratorium](http://localhost:8080/analiza/) albo [lokalny HTML](../raport.html). [Notebook](../analiza_powietrza.ipynb) zawiera kod i wykonane komórki. Pierwsze dwa wykresy pokazują historię i sezonowość, kolejne błąd metod, przebieg prognozy na teście i sześć godzin po ostatnim pomiarze.

W zbiorze jest 43 824 godzin z lat 2010–2014 i 2 067 brakujących odczytów PM2.5. Uczenie obejmuje lata 2010–2012. Walidacja na roku 2013 wybiera metodę, a ocena na roku 2014 porównuje ją z powtórzeniem ostatniego pomiaru. Średni MAE po horyzontach 1–6 h wyniósł 26,82 µg/m³ dla drzewa i 26,89 µg/m³ dla ostatniej wartości. Tak mała różnica ogranicza korzyść z bardziej złożonego modelu. [Źródło i licencja](../data/SOURCE.md) · [Metryki dla każdego horyzontu](../outputs/metryki.csv).

Prognoza dotyczy godzin 00:00–05:00 dnia 1 stycznia 2015 r. Wspólnym pomiarem z zadaniem 2 jest PM2.5. Wynik historyczny służy do oceny metody, a oczyszczaczem steruje pomiar z pokoju.

## Ponowne wykonanie

Z katalogu głównego laboratorium `docker compose --profile analiza up --build` uruchamia oba systemy i wykonuje notebook na lokalnym CSV. Gdy panel już działa, `docker compose run --rm --build analiza` przelicza sam raport. Obraz zawiera interpreter i zależności według `requirements-lock.txt`.

Przygotowane wykresy i raport można oglądać bez Pythona. Aby powtórzyć obliczenia w środowisku użytym do weryfikacji, w katalogu `zadanie3-iot` uruchom w PowerShellu:

```powershell
py -3.14 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-lock.txt
.venv\Scripts\python run_report.py
```

Skrypt odczytuje CSV z katalogu `data`, wykonuje komórki, odświeża `outputs/`, notebook oraz HTML z osadzonymi wykresami. Odśwież stronę raportu w przeglądarce. [Pozostałe sposoby uruchomienia](../README.md).
