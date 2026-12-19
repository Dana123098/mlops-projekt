from src.api import app
from src.wersja import pobierz_wersje


def test_wersja_api_zgodna_z_modulem():
    """Wersja w dokumentacji API musi byc taka sama jak w src/wersja.py."""
    assert app.version == pobierz_wersje()


def test_wersja_po_poprawce():
    assert pobierz_wersje() == "1.0.1"
