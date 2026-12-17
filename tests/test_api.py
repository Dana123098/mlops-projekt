"""Testy API.

Sposob uzyskania modelu: testy NIE uruchamiaja mechanizmu lifespan
(TestClient(app) jest tworzony bez konstrukcji "with"), wiec aplikacja nie laczy
sie z serwerem MLflow. Zamiast tego do app.state podstawiany jest obiekt zastepczy
(ModelZastepczy) oraz przykladowe informacje o modelu. Dzieki temu testy sa szybkie
i niezalezne od uslug zewnetrznych - dzialaja takze bez Dockera i MLflow.
"""

import numpy as np
import pytest
from fastapi.testclient import TestClient

from src import api
from src.api import LICZBA_CECH, InformacjeOModelu, app


class ModelZastepczy:
    """Udaje model sklearn: zawsze klasa 0 z prawdopodobienstwem 0.9."""

    def __init__(self):
        self.liczba_wywolan_predict = 0

    def predict(self, X):
        self.liczba_wywolan_predict += 1
        return np.zeros(len(X), dtype=int)

    def predict_proba(self, X):
        return np.tile([0.9, 0.1], (len(X), 1))


@pytest.fixture
def klient():
    app.state.model = ModelZastepczy()
    app.state.model_info = InformacjeOModelu(
        nazwa="klasyfikator-nowotworu",
        alias="champion",
        wersja="2",
        run_id="test-run",
        metryki={"accuracy": 0.986, "f1_macro": 0.985},
    )
    yield TestClient(app)
    app.state.model = None
    app.state.model_info = None


def test_health(klient):
    odpowiedz = klient.get("/health")
    assert odpowiedz.status_code == 200
    assert odpowiedz.json() == {"status": "ok", "model_zaladowany": True}


def test_poprawna_predykcja(klient):
    odpowiedz = klient.post("/predict", json={"cechy": [1.0] * LICZBA_CECH})
    assert odpowiedz.status_code == 200
    dane = odpowiedz.json()
    assert dane["klasa"] == 0
    assert 0.0 <= dane["prawdopodobienstwo"] <= 1.0


def test_odrzucenie_niepoprawnych_danych(klient):
    # Zbyt krotki wektor cech - Pydantic zwraca 422, model nie jest wywolywany
    odpowiedz = klient.post("/predict", json={"cechy": [1.0, 2.0, 3.0]})
    assert odpowiedz.status_code == 422
    assert app.state.model.liczba_wywolan_predict == 0


def test_tekst_zamiast_liczby(klient):
    cechy = ["abc"] + [1.0] * (LICZBA_CECH - 1)
    odpowiedz = klient.post("/predict", json={"cechy": cechy})
    assert odpowiedz.status_code == 422


def test_model_info(klient):
    odpowiedz = klient.get("/model-info")
    assert odpowiedz.status_code == 200
    dane = odpowiedz.json()
    assert dane["nazwa"] == "klasyfikator-nowotworu"
    assert dane["wersja"] == "2"
    assert "f1_macro" in dane["metryki"]


def test_predict_batch(klient):
    obserwacje = [[1.0] * LICZBA_CECH for _ in range(5)]
    odpowiedz = klient.post("/predict-batch", json={"obserwacje": obserwacje})
    assert odpowiedz.status_code == 200
    assert len(odpowiedz.json()["predykcje"]) == 5
    # Cala paczka obsluzona jednym wywolaniem predict (bez petli)
    assert app.state.model.liczba_wywolan_predict == 1


def test_predict_batch_zla_dlugosc(klient):
    obserwacje = [[1.0] * LICZBA_CECH, [1.0, 2.0]]
    odpowiedz = klient.post("/predict-batch", json={"obserwacje": obserwacje})
    assert odpowiedz.status_code == 422


def test_historia_bez_bazy(klient):
    app.state.db_dsn = None
    odpowiedz = klient.get("/history")
    assert odpowiedz.status_code == 503


def test_historia_z_baza(klient, monkeypatch):
    wpis = {
        "id": 1,
        "utworzono": "2026-12-17T10:00:00+00:00",
        "cechy": [1.0],
        "wynik": 0,
    }
    monkeypatch.setattr(api.db, "pobierz_historie", lambda dsn, limit: [wpis])
    app.state.db_dsn = "postgresql://test"
    odpowiedz = klient.get("/history?limit=5")
    app.state.db_dsn = None
    assert odpowiedz.status_code == 200
    assert odpowiedz.json() == [wpis]
