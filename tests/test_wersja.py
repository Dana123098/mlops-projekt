import re

from src.wersja import pobierz_wersje


def test_format_wersji():
    """Numer wersji musi miec postac X.Y.Z."""
    assert re.fullmatch(r"\d+\.\d+\.\d+", pobierz_wersje())
