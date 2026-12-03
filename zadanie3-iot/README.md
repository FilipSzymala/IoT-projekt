# Zadanie 3 - jakość powietrza

Analiza godzinowych pomiarów PM2.5 z Pekinu i prognoza na kolejne 6 godzin. Projekt zawiera rzeczywiste dane UCI, statystyki, wykresy oraz porównanie regresji liniowej, drzewa decyzyjnego i ostatniego pomiaru.

## Przegląd wyników

W [projekcie trzech zadań](../README.md) raport jest dostępny pod adresem [localhost:8080/analiza/](http://localhost:8080/analiza/). [Opis wyników i powtórzenie analizy lokalnie](docs/README.md).

Otwórz `raport.html` w przeglądarce. Kod, tabele i wykresy są już zapisane. Raport wymagany do zadania to `analiza_powietrza.ipynb`, również z wykonanymi komórkami.

## Uruchomienie

Najprościej: prześlij `analiza_powietrza.ipynb` do Google Colab i wybierz wykonanie wszystkich komórek. Jeśli nie prześlesz katalogu `data`, notebook sam pobierze CSV z UCI. Nie potrzeba konta w UCI ani klucza API.

Lokalnie, w katalogu projektu, Python 3.11 lub nowszy:

```sh
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python run_report.py
```

Linux / macOS:

```sh
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_report.py
```

Do interaktywnej edycji można użyć Jupyter lub VS Code z obsługą notebooków. `run_report.py` wykonuje analizę bez interfejsu Jupyter. CSV w paczce pozwala powtórzyć analizę bez pobierania danych. Internet jest potrzebny przy instalacji bibliotek. Wersje użyte do wykonania zapisano w `requirements-lock.txt`.

## Założenia

Trening obejmuje lata 2010-2012, walidacja 2013, test 2014. Wybrana na walidacji metoda jest oceniana na teście. Prognoza końcowa dotyczy 1 stycznia 2015, bezpośrednio po końcu danych. Nie jest prognozą na dzisiaj.

Braków nie zastępujemy zerami. Przykłady wymagają kompletnej historii i znanej wartości docelowej. Nie ma losowego podziału szeregu ani korzystania z przyszłej pogody. Parametry modeli są proste i ustalone z góry.

W nawiązaniu do zadania 2 prognoza może wspierać wcześniejsze powiadomienie o zanieczyszczeniu. Pomiary zewnętrzne nie zastępują czujnika w pokoju. Próg 35 µg/m³ jest wyłącznie przykładem reguły, nie normą zdrowotną.

## Pliki

- `analiza_powietrza.ipynb`: dokumentacja, kod i wyniki.
- `raport.html`: podgląd bez instalowania Pythona.
- `data/`: niezmieniony CSV oraz informacja o źródle.
- `outputs/`: pięć wykresów, statystyki, metryki i prognoza CSV.
- `run_report.py`: ponowne wykonanie notebooka i eksport HTML.
- `build_notebook.py`: odtworzenie treści notebooka; nadpisuje jego zapisane wyniki, więc potem uruchom `run_report.py`.

Nie jest potrzebny dashboard Angular ani broker MQTT. W tym zadaniu prezentacją wyników jest notebook. Zachowano prostą strukturę projektu i krótkie opisy.
