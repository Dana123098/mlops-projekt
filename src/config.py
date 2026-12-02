import os
from pathlib import Path

import yaml

# Sciezka do pliku konfiguracyjnego w katalogu glownym projektu
SCIEZKA_KONFIGURACJI = Path(__file__).resolve().parent.parent / "config.yaml"

with open(SCIEZKA_KONFIGURACJI, encoding="utf-8") as plik:
    KONFIGURACJA = yaml.safe_load(plik)

# Zmienna srodowiskowa ma pierwszenstwo przed wartoscia z pliku
MLFLOW_URI = os.getenv("MLFLOW_URI", KONFIGURACJA["mlflow"]["tracking_uri"])

# Model (API i trening)
NAZWA_MODELU = KONFIGURACJA["model"]["nazwa"]
ALIAS_MODELU = KONFIGURACJA["model"]["alias"]
LICZBA_CECH = KONFIGURACJA["model"]["liczba_cech"]

# Trening finalny (src/train.py)
EKSPERYMENT_TRENINGU = KONFIGURACJA["trening"]["eksperyment"]
DOMYSLNE_PARAMETRY = KONFIGURACJA["trening"]["domyslne_parametry"]

# Strojenie (src/tune.py)
STORAGE = KONFIGURACJA["strojenie"]["storage"]
STUDY_NAME = KONFIGURACJA["strojenie"]["nazwa_badania"]
LICZBA_PROB = KONFIGURACJA["strojenie"]["liczba_prob"]
