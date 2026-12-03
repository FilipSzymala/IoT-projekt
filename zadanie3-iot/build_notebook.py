"""Tworzy notebook. Analiza i jej opis znajdują się w komórkach poniżej."""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parent
cells = []
def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))
def code(text):
    cells.append(nbf.v4.new_code_cell(text.strip()))

md('''# Zadanie 3 - analiza i prognoza jakości powietrza

Celem jest sprawdzenie, czy na podstawie historii pomiarów można przewidzieć PM2.5 na kolejne 6 godzin. To rozwinięcie pomysłu oczyszczacza z zadania 2: oprócz reakcji na aktualny pomiar system może wcześniej zgłosić przewidywane pogorszenie warunków.

## 1. Źródło danych

Wykorzystano **Beijing PM2.5**, publiczny zbiór UCI. Zawiera godzinowe pomiary PM2.5 przy ambasadzie USA w Pekinie oraz dane meteorologiczne z lotniska Beijing Capital z lat 2010-2014. Są to rzeczywiste pomiary zewnętrzne, nie pomiary z mieszkania. Nie zakładamy, że stężenia w pokoju są takie same.

Źródło: [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/381/beijing+pm2+5+data).
Cytowanie: Chen, S. (2015). Beijing PM2.5 [Dataset]. DOI: [10.24432/C5JS49](https://doi.org/10.24432/C5JS49). Licencja danych: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Plik źródłowy w paczce jest niezmieniony.

PM2.5 podano w µg/m³, temperaturę w °C, ciśnienie w hPa. Dane pogodowe pochodzą z innego miejsca niż pomiary pyłu. Czas zachowujemy zgodnie z plikiem, bez konwersji na czas polski.

Notebook działa lokalnie i w Google Colab. W Colab wystarczy przesłać plik `.ipynb` i uruchomić wszystkie komórki. Gdy nie ma lokalnego CSV, notebook pobierze archiwum UCI. Biblioteki są darmowe. W razie ich braku uruchom `%pip install pandas numpy matplotlib scikit-learn`.
''')
code('''from pathlib import Path
from io import BytesIO
from urllib.request import urlopen
from zipfile import ZipFile
import hashlib
import json
import platform
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import sklearn
from IPython.display import display, Markdown
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

DATA = Path("data")
OUT = Path("outputs")
DATA.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)
CSV = DATA / "PRSA_data_2010.1.1-2014.12.31.csv"
URL = "https://archive.ics.uci.edu/static/public/381/beijing%2Bpm2%2B5%2Bdata.zip"
if not CSV.exists():
    with urlopen(URL, timeout=60) as response:
        archive = ZipFile(BytesIO(response.read()))
    CSV.write_bytes(archive.read(CSV.name))

raw = pd.read_csv(CSV)
dates = pd.to_datetime(raw[["year", "month", "day", "hour"]])
assert not dates.duplicated().any(), "Powtórzone znaczniki czasu"
df = raw.assign(time=dates).set_index("time").sort_index().asfreq("h")
pm = df["pm2.5"].rename("PM2.5")
assert len(df) == 43824
assert pm.dropna().ge(0).all()
manifest = {"url": URL, "sha256": hashlib.sha256(CSV.read_bytes()).hexdigest(),
            "rows": len(df), "python": platform.python_version(),
            "pandas": pd.__version__, "numpy": np.__version__, "sklearn": sklearn.__version__}
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(f"Okres: {df.index.min()} do {df.index.max()}")
print(f"Liczba godzin: {len(df)}, brakujące PM2.5: {pm.isna().sum()} ({pm.isna().mean():.2%})")
display(df.head())
plt.rcParams.update({"figure.figsize": (11, 4), "axes.grid": True,
                     "grid.alpha": 0.2, "font.size": 10})
def save_plot(name):
    plt.tight_layout()
    plt.savefig(OUT / name, dpi=150, bbox_inches="tight")
    plt.show()
    plt.close()
''')
md('''## 2. Jakość danych i statystyki

Braki `NA` pozostają brakami. Nie zastępujemy ich zerem ani interpolacją z przyszłości. Statystyki dotyczą dostępnych pomiarów. Średnia dobowa wymaga co najmniej 18 z 24 pomiarów, a miesięczna przynajmniej 75% godzin. To umowny warunek kompletności do tej analizy. Nie usuwamy wysokich stężeń tylko dlatego, że odbiegają od średniej.
''')
code('''stats = df[["pm2.5", "TEMP", "PRES"]].describe().T
display(stats.round(2))
stats.to_csv(OUT / "statystyki.csv")
coverage = pm.groupby(pm.index.year).agg(["count", "mean", "min", "max"])
coverage["braki_proc"] = pm.isna().groupby(pm.index.year).mean() * 100
display(coverage.round(2))
coverage.to_csv(OUT / "statystyki_roczne.csv")

daily = pm.resample("D").mean().where(pm.resample("D").count() >= 18)
monthly = pm.resample("MS").mean().where(pm.resample("MS").count() / pm.resample("MS").size() >= 0.75)
daily.plot(alpha=0.45, linewidth=0.7, label="Średnia dobowa (min. 18 pomiarów)")
monthly.plot(linewidth=2, label="Średnia miesięczna (min. 75% godzin)")
plt.ylabel("PM2.5 [µg/m³]")
plt.xlabel("Data")
plt.title("Zmiany stężenia PM2.5 w Pekinie")
plt.legend()
save_plot("01_historia.png")

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
pm.dropna().plot.hist(bins=60, ax=axes[0], color="#486a88")
axes[0].set(xlabel="PM2.5 [µg/m³]", ylabel="Liczba pomiarów", title="Rozkład stężeń")
pm.groupby(pm.index.month).mean().plot.bar(ax=axes[1], color="#486a88", rot=0)
axes[1].set(xlabel="Miesiąc", ylabel="Średnie PM2.5 [µg/m³]", title="Sezonowość: dostępne pomiary z 5 lat")
save_plot("02_rozklad_sezonowosc.png")

valid_months = monthly.dropna()
elapsed_years = (valid_months.index - monthly.index[0]).days.to_numpy() / 365.25
slope = np.polyfit(elapsed_years, valid_months.to_numpy(), 1)[0]
print(f"Opisowy trend liniowy średnich miesięcznych: {slope:.2f} µg/m³ na rok.")
print("Trend opisuje ten okres i nie dowodzi przyczyn zmian ani ich kontynuacji.")
''')
md('''## 3. Prognozowanie bez podglądania przyszłości

Prognozę wydajemy tuż po otrzymaniu pomiaru w godzinie t. Cechy to aktualne PM2.5, pomiary sprzed 1, 2, 3, 6, 12 i 24 godzin, średnia z ostatnich 24 godzin oraz cykliczne kodowanie godziny i miesiąca. Nie potrzebujemy przyszłej pogody. Średnia krocząca obejmuje wyłącznie godzinę t i wcześniejsze.

Dla każdego horyzontu od 1 do 6 godzin uczymy osobny model bezpośredni. Regresję liniową porównujemy z drzewem (głębokość 6, minimum 30 próbek w liściu) i metodą naiwną: przyszłe stężenie równe aktualnemu. Ujemne predykcje modeli obcinamy do zera.

- Trening: 2010-2012.
- Walidacja: 2013, wybór metody na podstawie średniego MAE dla sześciu horyzontów.
- Test: 2014, po ponownym dopasowaniu modeli na latach 2010-2013.

Podział uwzględnia zarówno godzinę wydania prognozy, jak i godzinę wartości docelowej. Przykłady przechodzące przez granicę zbiorów są pomijane. Usuwamy wiersze z brakującą cechą lub celem, bez wypełniania celu. Wszystkie metody oceniamy na tych samych wierszach danego horyzontu. To test kroczący: co godzinę otrzymujemy nowy rzeczywisty odczyt, ale nie douczamy modelu w trakcie roku testowego.

MAE to średni błąd bezwzględny, RMSE mocniej uwzględnia duże pomyłki. Obie miary są w µg/m³. Parametry drzewa są ustalone z góry, bez strojenia na teście.
''')
code('''X = pd.DataFrame({"pm_now": pm})
for lag in [1, 2, 3, 6, 12, 24]:
    X[f"pm_lag_{lag}"] = pm.shift(lag)
X["pm_mean_24"] = pm.rolling(24, min_periods=24).mean()
for name, values, period in [("hour", X.index.hour, 24), ("month", X.index.month - 1, 12)]:
    X[f"{name}_sin"] = np.sin(2 * np.pi * values / period)
    X[f"{name}_cos"] = np.cos(2 * np.pi * values / period)

def new_model(name):
    if name == "Regresja liniowa":
        return LinearRegression()
    return DecisionTreeRegressor(max_depth=6, min_samples_leaf=30, random_state=42)

names = ["Ostatni pomiar", "Regresja liniowa", "Drzewo decyzyjne"]
scores, predictions, splits = [], {}, []
for horizon in range(1, 7):
    table = X.assign(target=pm.shift(-horizon)).dropna()
    target_time = table.index + pd.Timedelta(hours=horizon)
    for stage, boundary, end in [("Walidacja", "2013-01-01", "2014-01-01"),
                                 ("Test", "2014-01-01", "2015-01-01")]:
        train = table.loc[target_time < pd.Timestamp(boundary)]
        evaluation = table.loc[(table.index >= pd.Timestamp(boundary)) & (target_time < pd.Timestamp(end))]
        assert train.index.max() + pd.Timedelta(hours=horizon) < evaluation.index.min()
        splits.append({"etap": stage, "h": horizon, "trening": len(train), "ocena": len(evaluation)})
        for name in names:
            if name == "Ostatni pomiar":
                predicted = evaluation["pm_now"].to_numpy()
            else:
                model = new_model(name)
                model.fit(train[X.columns], train["target"])
                predicted = np.maximum(0, model.predict(evaluation[X.columns]))
            actual = evaluation["target"]
            scores.append({"etap": stage, "h": horizon, "metoda": name, "n": len(actual),
                           "MAE": mean_absolute_error(actual, predicted),
                           "RMSE": np.sqrt(mean_squared_error(actual, predicted))})
            predictions[(stage, horizon, name)] = pd.DataFrame(
                {"actual": actual.to_numpy(), "forecast": predicted},
                index=evaluation.index + pd.Timedelta(hours=horizon))

scores = pd.DataFrame(scores)
scores.to_csv(OUT / "metryki.csv", index=False)
display(pd.DataFrame(splits))
ranking = scores.query("etap == 'Walidacja'").groupby("metoda")["MAE"].mean().sort_values()
winner = ranking.index[0]
display(ranking.round(2).to_frame("Średnie MAE walidacji"))
print("Metoda wybrana na walidacji:", winner)
display(scores.query("etap == 'Test'").round(2))
test_scores = scores.query("etap == 'Test'")
for name in names:
    rows = test_scores[test_scores.metoda == name]
    plt.plot(rows.h, rows.MAE, marker="o", label=name)
plt.xlabel("Horyzont prognozy [h]")
plt.ylabel("MAE [µg/m³]")
plt.title("Błąd prognoz na niezależnym zbiorze testowym: 2014")
plt.legend()
save_plot("03_bledy.png")
''')
md('''## 4. Historia i prognoza

Pierwszy wykres pokazuje ustalony wcześniej tydzień testowy dla horyzontu 6 godzin. Każdy punkt prognozy został wydany 6 godzin przed odpowiadającym mu pomiarem. Przerwy oznaczają brak kompletnych danych. To wiele kolejnych prognoz, nie jedna prognoza całego tygodnia.

Drugi wykres pokazuje jedną prognozę na 6 godzin po końcu zbioru. Model dopasowujemy ponownie na wszystkich dostępnych przykładach historycznych. Nie znamy rzeczywistych wartości z tego przyszłego okresu w użytym pliku. Jest to demonstracja dla stycznia 2015, nie prognoza bieżącej jakości powietrza.
''')
code('''week = pd.date_range("2014-12-01", "2014-12-07 23:00", freq="h")
pm.reindex(week).plot(label="Pomiar", color="black", linewidth=1)
for name in names:
    predictions[("Test", 6, name)]["forecast"].reindex(week).plot(label=name, alpha=0.8)
plt.ylabel("PM2.5 [µg/m³]")
plt.xlabel("Czas pomiaru docelowego")
plt.title("Prognozy wydawane z wyprzedzeniem 6 godzin")
plt.legend()
save_plot("04_test.png")

origin = X.dropna().index[-1]
assert origin == pm.index[-1], "Brak kompletnych danych na końcu szeregu"
future_rows = []
for horizon in range(1, 7):
    table = X.assign(target=pm.shift(-horizon)).dropna()
    if winner == "Ostatni pomiar":
        value = pm.loc[origin]
    else:
        model = new_model(winner)
        model.fit(table[X.columns], table["target"])
        value = max(0, model.predict(X.loc[[origin]])[0])
    future_rows.append({"time": origin + pd.Timedelta(hours=horizon), "PM2.5": value})
future = pd.DataFrame(future_rows).set_index("time")
future.to_csv(OUT / "prognoza_6h.csv")
display(future.round(2))
pm.loc[origin - pd.Timedelta(hours=48):origin].plot(label="Historia", color="black")
forecast_line = pd.concat([pm.loc[[origin]], future["PM2.5"]])
forecast_line.plot(marker="o", label=f"Prognoza: {winner}", color="#b35b21")
plt.axvline(origin, linestyle=":", color="grey", label="Wydanie prognozy")
plt.ylabel("PM2.5 [µg/m³]")
plt.xlabel("Data")
plt.title("Ostatnie 48 godzin i prognoza kolejnych 6 godzin")
plt.legend()
save_plot("05_prognoza.png")
''')
md('''## 5. Wyniki i zastosowanie w IoT''')
code('''test_avg = test_scores.groupby("metoda")["MAE"].mean()
improvement = (1 - test_avg[winner] / test_avg["Ostatni pomiar"]) * 100
season = pm.groupby(pm.index.month).mean()
summary = f"""Średnie stężenie wyniosło **{pm.mean():.2f} µg/m³**, minimum **{pm.min():.0f}**, a maksimum **{pm.max():.0f} µg/m³**. Brakowało **{pm.isna().sum()}** odczytów. Najwyższa średnia dla miesiąca roku wystąpiła w miesiącu **{season.idxmax()}**, a najniższa w miesiącu **{season.idxmin()}**. Opisowy trend miesięczny wyniósł **{slope:.2f} µg/m³ na rok**.

Walidacja wybrała metodę **{winner}**. Na teście średnie MAE po sześciu horyzontach wyniosło **{test_avg[winner]:.2f} µg/m³**, wobec **{test_avg['Ostatni pomiar']:.2f} µg/m³** dla ostatniego pomiaru. Zmiana błędu względem metody naiwnej to **{improvement:.1f}%** poprawy (wartość ujemna oznacza pogorszenie). Nie zakładamy z góry, że uczenie maszynowe musi być lepsze.

Prognoza po końcu zbioru mieści się w zakresie **{future['PM2.5'].min():.2f}-{future['PM2.5'].max():.2f} µg/m³**. To sześć wartości punktowych, bez oszacowanego przedziału niepewności.
"""
display(Markdown(summary))
(OUT / "wnioski.md").write_text(summary, encoding="utf-8")
''')
md('''W uzyskanych wynikach przewaga drzewa na teście jest niewielka: około 0,3% średniego MAE. Dla horyzontów 1-3 godzin drzewo ma nawet większy błąd niż ostatni pomiar. Nie badano istotności statystycznej różnicy, więc nie ma podstaw, aby uznać przewagę za pewną. Regresja ma niższe RMSE od drzewa dla wszystkich sześciu horyzontów testowych, co pokazuje, że wybór miary wpływa na ocenę modelu.

W systemie IoT prognoza zewnętrznego PM2.5 mogłaby wywołać wcześniejsze powiadomienie o pogorszeniu warunków lub sugestię przełożenia wietrzenia. Oczyszczacz z zadania 2 nadal powinien korzystać z pomiaru w pokoju. Dane z Pekinu nie pozwalają ocenić skuteczności oczyszczania konkretnego mieszkania.

Przykładowa reguła demonstracyjna: jeżeli którakolwiek prognoza na kolejne 6 godzin przekroczy 35 µg/m³, zgłoś przewidywane przekroczenie. Próg 35 pochodzi z przykładu w zadaniu 2 i jest umowny, nie jest tu normą zdrowotną. Nie dodajemy sterowania urządzeniami do notebooka.

Ograniczenia: jedna lokalizacja, historyczne dane, brak prognozy pogody i pomijanie niekompletnych okien. Wyniki mogą być zbyt optymistyczne dla okresów awarii czujnika, ponieważ te okresy nie trafiają do oceny. Duże skoki stężenia są trudniejsze do przewidzenia. Sąsiednie prognozy dzielą część informacji, więc błędy nie są niezależnymi próbami. Przed wdrożeniem trzeba sprawdzić model na danych lokalnych oraz zmierzyć liczbę fałszywych i pominiętych alarmów. Sam niski średni błąd nie wystarcza do oceny automatyki.
''')
code('''threshold = 35
exceedances = future[future["PM2.5"] > threshold]
if exceedances.empty:
    print("Prognoza nie wskazuje przekroczenia umownego progu. Nie jest to gwarancja braku przekroczeń.")
else:
    print("Powiadomienie demonstracyjne: przewidywane przekroczenie od", exceedances.index[0])

assert len(future) == 6 and np.isfinite(future["PM2.5"]).all()
assert future["PM2.5"].ge(0).all()
assert len(scores) == 36 and scores[["MAE", "RMSE"]].notna().all().all()
print("Kontrole danych, podziałów czasowych i wyników zakończone poprawnie.")
''')

notebook = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {
    "display_name": "Python 3", "language": "python", "name": "python3"}})
nbf.write(notebook, ROOT / "analiza_powietrza.ipynb")
print("Utworzono analiza_powietrza.ipynb")
