"""Zapis historii predykcji w bazie PostgreSQL."""

import json
import os

import psycopg2
from psycopg2.extras import RealDictCursor

SQL_UTWORZ_TABELE = """
CREATE TABLE IF NOT EXISTS predykcje (
    id SERIAL PRIMARY KEY,
    utworzono TIMESTAMPTZ NOT NULL DEFAULT now(),
    cechy JSONB NOT NULL,
    wynik INTEGER NOT NULL
)
"""

SQL_ZAPISZ = "INSERT INTO predykcje (cechy, wynik) VALUES (%s, %s)"

SQL_HISTORIA = """
SELECT id, utworzono, cechy, wynik
FROM predykcje
ORDER BY id DESC
LIMIT %s
"""


def pobierz_dsn() -> str | None:
    """Adres bazy ze zmiennej srodowiskowej DATABASE_URL (None, gdy brak)."""
    return os.getenv("DATABASE_URL")


def inicjalizuj_baze(dsn: str) -> None:
    """Tworzy tabele predykcje, jesli jeszcze nie istnieje."""
    with psycopg2.connect(dsn) as polaczenie:
        with polaczenie.cursor() as kursor:
            kursor.execute(SQL_UTWORZ_TABELE)
    polaczenie.close()


def zapisz_predykcje(dsn: str, cechy: list[float], wynik: int) -> None:
    """Zapisuje jedna predykcje: wektor cech i przewidziana klase."""
    with psycopg2.connect(dsn) as polaczenie:
        with polaczenie.cursor() as kursor:
            kursor.execute(SQL_ZAPISZ, (json.dumps(cechy), wynik))
    polaczenie.close()


def pobierz_historie(dsn: str, limit: int = 10) -> list[dict]:
    """Zwraca ostatnie predykcje, od najnowszej."""
    with psycopg2.connect(dsn) as polaczenie:
        with polaczenie.cursor(cursor_factory=RealDictCursor) as kursor:
            kursor.execute(SQL_HISTORIA, (limit,))
            wiersze = kursor.fetchall()
    polaczenie.close()
    return [
        {
            "id": w["id"],
            "utworzono": w["utworzono"].isoformat(),
            "cechy": w["cechy"],
            "wynik": w["wynik"],
        }
        for w in wiersze
    ]
