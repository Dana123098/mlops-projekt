# MLOps Projekt

Numer albumu: 99789

## Porównanie narzędzi do zarządzania środowiskiem i danymi

| Narzędzie | Zmierzony czas instalacji | Plik definicji | Sposób odtworzenia środowiska | Kiedy stosować / Różnice |
| --- | --- | --- | --- | --- |
| venv | ~10-20 s | requirements.txt | python -m venv .venv && .venv\Scripts\activate && pip install -r requirements.txt | Standardowe, lekkie projekty w Pythonie. |
| uv | ~4-8 s | pyproject.toml / requirements.txt | uv venv && uv pip install -r requirements.txt | Szybka, codzienna praca w Pythonie. |
| conda | ~30-60 s | environment.yml | conda env create -f environment.yml | Złożone projekty, pakiety C/C++ i CUDA. |
| DVC | N/A | .dvc (np. housing.csv.dvc) | dvc pull | Wersjonuje duże dane i modele. Git odpowiada za kod, DVC za pliki danych. |


## Ćwiczenie nr 3 - Odtworzenie repozytorium partnera

Sklonowano repozytorium: `https://github.com/Nela-cat/mlops-projekt`

### Wymagane komendy:
1. `git clone https://github.com/Nela-cat/mlops-projekt`
2. `uv venv`
3. `.venv\Scripts\activate`
4. `uv pip install -r requirements.txt`
5. `dvc pull`

### Napotkane problemy:
- Odtworzenie środowiska za pomocą `uv` przebiegło bezproblemowo dzięki plikowi `requirements.txt`.
- W przypadku DVC, pobranie danych zależy od konfiguracji remote (wymagany dostęp do lokalnego storage lub chmury).






## Pre-commit (laboratorium 4)

Przed kazdym commitem automatycznie uruchamiane sa hooki ruff-check i ruff-format
(plik `.pre-commit-config.yaml`, aktywacja: `pre-commit install`).

Proba zatwierdzenia kodu z bledem jakosci (nieuzywany import i niezdefiniowana zmienna)
zostala odrzucona przez hook:

```
> git commit -m "Test pre-commit"
ruff check...............................................................Failed
- hook id: ruff-check
- exit code: 1
- files were modified by this hook

F821 Undefined name `niezdefiniowana_zmienna`
 --> src\zly_kod.py:4:12
  |
3 | def funkcja():
4 |     return niezdefiniowana_zmienna
  |            ^^^^^^^^^^^^^^^^^^^^^^^

Found 2 errors (1 fixed, 1 remaining).

ruff format..............................................................Failed
- hook id: ruff-format
- files were modified by this hook

1 file reformatted
```

Hook automatycznie usunal nieuzywany import, ale bledu F821 nie da sie naprawic
automatycznie, dlatego commit nie zostal utworzony.










## Rozmiary obrazu Docker (laboratorium 6)

| Wariant | Znacznik | Rozmiar |
| --- | --- | --- |
| Jednoetapowy | projekt-api:0.1 | 1,69 GB |
| Wieloetapowy | projekt-api:0.2 | 1,26 GB |

Obraz wieloetapowy jest mniejszy o okolo 430 MB (ok. 25%). Pakiety instalowane sa
w osobnym etapie (builder) z opcja --no-cache-dir, a do finalnego obrazu kopiowany
jest wylacznie katalog z gotowymi pakietami. Pamiec podreczna pip i pliki
tymczasowe instalacji pozostaja w porzuconym etapie budowania.

Wersja projekt-api:0.3 dodatkowo uruchamia aplikacje jako uzytkownik
nieuprzywilejowany `aplikacja` zamiast root.








make lint
make test
git add tests/test_wersja.py README.md
git commit -m "Test formatu wersji i opis przeplywu GitFlow"
git push -u origin feature/test-wersji
