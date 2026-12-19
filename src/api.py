from contextlib import asynccontextmanager
from typing import Annotated

import mlflow.sklearn
import numpy as np
from fastapi import FastAPI, HTTPException, Query
from mlflow.tracking import MlflowClient
from pydantic import BaseModel, Field

from src import db
from src.config import ALIAS_MODELU, LICZBA_CECH, MLFLOW_URI, NAZWA_MODELU
from src.wersja import WERSJA_API

# Wektor cech jednej obserwacji - dokladnie LICZBA_CECH liczb
WektorCech = Annotated[
    list[float], Field(min_length=LICZBA_CECH, max_length=LICZBA_CECH)
]


class ZadaniePredykcji(BaseModel):
    cechy: list[float] = Field(
        ...,
        min_length=LICZBA_CECH,
        max_length=LICZBA_CECH,
        description="Wektor cech pojedynczej obserwacji",
    )


class OdpowiedzPredykcji(BaseModel):
    klasa: int = Field(description="Przewidziana etykieta klasy")
    prawdopodobienstwo: float = Field(
        ge=0.0,
        le=1.0,
        description="Prawdopodobienstwo przewidzianej klasy",
    )


class ZadaniePredykcjiPaczki(BaseModel):
    obserwacje: list[WektorCech] = Field(
        ...,
        min_length=1,
        description="Lista wektorow cech (kazdy po 30 wartosci)",
    )


class OdpowiedzPredykcjiPaczki(BaseModel):
    predykcje: list[OdpowiedzPredykcji]


class InformacjeOModelu(BaseModel):
    nazwa: str = Field(description="Nazwa modelu w rejestrze MLflow")
    alias: str = Field(description="Alias wskazujacy serwowana wersje")
    wersja: str = Field(description="Numer wersji wskazywanej przez alias")
    run_id: str = Field(description="Uruchomienie, z ktorego pochodzi model")
    metryki: dict[str, float] = Field(description="Metryki zapisane w uruchomieniu")


def pobierz_informacje_o_modelu() -> InformacjeOModelu:
    """Odczyt wersji wskazywanej przez alias oraz metryk jej uruchomienia."""
    klient = MlflowClient(tracking_uri=MLFLOW_URI)
    wersja = klient.get_model_version_by_alias(NAZWA_MODELU, ALIAS_MODELU)
    run = klient.get_run(wersja.run_id)
    return InformacjeOModelu(
        nazwa=NAZWA_MODELU,
        alias=ALIAS_MODELU,
        wersja=str(wersja.version),
        run_id=wersja.run_id,
        metryki=run.data.metrics,
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Ladowanie modelu przy starcie aplikacji i sprzatanie przy zamknieciu."""
    mlflow.set_tracking_uri(MLFLOW_URI)
    app.state.model = mlflow.sklearn.load_model(
        f"models:/{NAZWA_MODELU}@{ALIAS_MODELU}"
    )
    app.state.model_info = pobierz_informacje_o_modelu()
    app.state.db_dsn = db.pobierz_dsn()
    if app.state.db_dsn:
        db.inicjalizuj_baze(app.state.db_dsn)
    else:
        print("UWAGA: brak DATABASE_URL - historia predykcji nie bedzie zapisywana")
    yield
    app.state.model = None
    app.state.model_info = None
    app.state.db_dsn = None


app = FastAPI(
    title="API projektu semestralnego",
    description="Serwowanie modelu klasyfikacyjnego z rejestru MLflow",
    version=WERSJA_API,
    lifespan=lifespan,
)


def pobierz_model():
    model = getattr(app.state, "model", None)
    if model is None:
        raise HTTPException(status_code=503, detail="Model nie jest zaladowany")
    return model


@app.get("/health")
def health():
    model_zaladowany = getattr(app.state, "model", None) is not None
    return {"status": "ok", "model_zaladowany": model_zaladowany}


@app.get("/model-info", response_model=InformacjeOModelu)
def model_info():
    informacje = getattr(app.state, "model_info", None)
    if informacje is None:
        raise HTTPException(status_code=503, detail="Brak informacji o modelu")
    return informacje


@app.post("/predict", response_model=OdpowiedzPredykcji)
def predict(zadanie: ZadaniePredykcji):
    model = pobierz_model()
    obserwacja = np.array(zadanie.cechy).reshape(1, -1)
    klasa = int(model.predict(obserwacja)[0])
    prawdopodobienstwa = model.predict_proba(obserwacja)[0]
    dsn = getattr(app.state, "db_dsn", None)
    if dsn:
        db.zapisz_predykcje(dsn, zadanie.cechy, klasa)
    return OdpowiedzPredykcji(
        klasa=klasa,
        prawdopodobienstwo=float(prawdopodobienstwa[klasa]),
    )


@app.post("/predict-batch", response_model=OdpowiedzPredykcjiPaczki)
def predict_batch(zadanie: ZadaniePredykcjiPaczki):
    model = pobierz_model()
    # Macierz: liczba obserwacji x liczba cech
    macierz = np.array(zadanie.obserwacje)
    # Jedno wywolanie predict i predict_proba dla calej paczki (bez petli)
    klasy = model.predict(macierz).astype(int)
    prawdopodobienstwa = model.predict_proba(macierz)
    wybrane = prawdopodobienstwa[np.arange(len(klasy)), klasy]
    return OdpowiedzPredykcjiPaczki(
        predykcje=[
            OdpowiedzPredykcji(klasa=int(k), prawdopodobienstwo=float(p))
            for k, p in zip(klasy, wybrane)
        ]
    )


@app.get("/history")
def history(limit: int = Query(default=10, ge=1, le=100)):
    dsn = getattr(app.state, "db_dsn", None)
    if not dsn:
        raise HTTPException(
            status_code=503, detail="Baza danych nie jest skonfigurowana"
        )
    return db.pobierz_historie(dsn, limit)
