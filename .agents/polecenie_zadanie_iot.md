
Zadanie 1/3

Utworzyć i uruchomić wirtualny system IoT, który monitoruje wybrane parametry (np. temperaturę, wilgotność, ruch, oświetlenie) i wysyła dane do chmury w celu ich wizualizacji.
Wymagania
1. Symulacja urządzenia IoT

   Student tworzy wirtualny czujnik w Pythonie (np. generowanie losowych danych w zadanym zakresie, np. temp = randint(20, 30)) albo korzysta z darmowych narzędzi symulacyjnych (np. IoTIFY w wersji darmowej, Wokwi).
   Symulowane urządzenie wysyła dane protokołem MQTT lub HTTP.
   Darmowe brokery MQTT: mqtt.eclipseprojects.io, test.mosquitto.org.

2. Wysyłanie danych do chmury

Dane należy wysłać na darmową platformę wizualizacji, np.:

    ThingSpeak (plan darmowy),
    Node-RED w wersji online (np. IBM Cloud Lite),
    albo darmowy dashboard, np. Grafana Cloud (Free Tier).

3. Wizualizacja i analiza

   Student konfiguruje dashboard tak, aby dane były widoczne w postaci wykresu (np. temperatura w czasie).
   Dodatkowo należy zdefiniować alert lub prostą logikę — np. jeśli temperatura > 28 °C, system wysyła komunikat (np. e-mail z darmowej usługi IFTTT albo webhook).

4. Dokumentacja

Krótki raport (maks. 2 strony) zawierający:

    opis użytych narzędzi i architektury systemu,
    fragment kodu symulującego urządzenie,
    zrzuty ekranu dashboardu oraz działania alertu.

Warianty trudności

    Łatwiejszy: tylko 1 czujnik i 1 wykres w ThingSpeak.
    Średni: kilka czujników (np. temperatura + wilgotność), dashboard w Grafanie.
    Trudniejszy: automatyczna reakcja (np. wysłanie e-maila przez IFTTT lub webhook).

Zadanie 2/3

Zaprojektować i zademonstrować koncepcję inteligentnego domu, w którym urządzenia reagują na warunki otoczenia oraz decyzje użytkownika.
Wymagania
1. Symulacja urządzeń

Student tworzy wirtualne urządzenia (np. czujnik światła, czujnik temperatury, przycisk użytkownika). Może to być:

    własny program w Pythonie (losowe dane w zadanych zakresach),
    symulator Wokwi (Arduino/ESP32 online),
    albo broker MQTT z wirtualnymi klientami.

2. Logika systemu

Należy zdefiniować co najmniej 2 reguły automatyzacji, np.:

    jeśli czujnik światła < 30, włącz „lampę” (symulowana dioda w Wokwi albo komunikat w konsoli),
    jeśli temperatura > 28 °C i użytkownik „jest w domu” → włącz klimatyzację (np. wyślij wiadomość MQTT do wirtualnego aktuatora).

3. Komunikacja i integracja

   Wszystkie urządzenia komunikują się przez MQTT lub HTTP.
   Można użyć darmowych narzędzi, takich jak:
   test.mosquitto.org (broker MQTT),
   Node-RED (lokalnie albo w darmowej chmurze IBM Cloud Lite),
   IFTTT (reakcje, np. e-mail lub powiadomienie).

4. Wizualizacja i prezentacja

Student przygotowuje dashboard, plan domu albo prostą wizualizację w Node-RED, Grafanie lub ThingSpeak, na której widać stan urządzeń.
5. Dokumentacja

   opis architektury (schemat + krótkie wyjaśnienie reguł),
   zrzuty ekranu działającej symulacji,
   ewentualnie krótki film (opcjonalnie).

Kryteria oceny

    Poprawna symulacja kilku urządzeń IoT — 40%
    Logika automatyzacji (min. 2 reguły) — 30%
    Integracja systemu i wizualizacja — 20%
    Dokumentacja — 10%

Rozszerzenia (dla chętnych)

    tryb „użytkownik poza domem” z inną logiką,
    integracja z darmową mapą GUI (np. prosty HTML/JavaScript).

Zadanie 3/3

Pobrać istniejący, publiczny zbiór danych IoT (np. temperatura, zużycie energii, jakość powietrza) oraz wykonać analizę i proste prognozy.
Wymagania
1. Dane wejściowe

Student korzysta z otwartego źródła danych, np.:

    UCI Machine Learning Repository — zbiory IoT,
    Kaggle — dane IoT,
    OpenWeatherMap API — darmowe dane pogodowe (plan Free),
    publiczne kanały ThingSpeak.

2. Analiza danych

W Pythonie (Jupyter Notebook / Google Colab — darmowo) student:

    wczytuje dane (CSV albo API),
    przedstawia podstawowe wykresy (matplotlib, plotly, seaborn),
    oblicza statystyki (średnia, minimum, maksimum, trendy).

3. Prognozowanie

Student buduje prostą prognozę wartości (np. temperatura na kilka najbliższych godzin, zużycie energii na kilka najbliższych dni) przy użyciu darmowych bibliotek uczenia maszynowego:

    scikit-learn (np. regresja liniowa, drzewa decyzyjne),
    statsmodels (prosta analiza szeregów czasowych).

4. Prezentacja wyników

   Wyniki przedstawione na wykresach (np. dane historyczne i prognoza na jednej linii).
   Opis wniosków: co to oznacza dla systemu IoT (np. czy klimatyzację można włączyć, zanim zrobi się zbyt gorąco).

5. Dokumentacja

Raport w Jupyter Notebook albo PDF zawierający:

    źródło danych,
    kod analizy,
    wizualizacje,
    krótki opis wniosków.

Rozszerzenia (opcjonalnie)

    porównanie kilku metod prognozowania (np. regresja vs drzewo decyzyjne),
    analiza kilku różnych źródeł danych IoT,
    przygotowanie dashboardu (np. w Plotly Dash albo Google Data Studio).
