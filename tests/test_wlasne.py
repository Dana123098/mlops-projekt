import numpy as np
import pytest

from src.data import load_data, split_data


@pytest.mark.parametrize("test_size", [0.2, 0.3])
def test_split_data(test_size):
    """Licznosci podzbiorow i proporcja podzialu zgodne z test_size."""
    X, y = load_data()
    X_train, X_test, y_train, y_test = split_data(X, y, test_size=test_size)
    # Zadna obserwacja nie moze zginac ani sie zdublowac
    assert X_train.shape[0] + X_test.shape[0] == X.shape[0]
    # X i y w kazdym podzbiorze maja te sama liczbe wierszy
    assert X_train.shape[0] == y_train.shape[0]
    assert X_test.shape[0] == y_test.shape[0]
    # Udzial zbioru testowego odpowiada parametrowi test_size (z dokladnoscia 1%)
    assert X_test.shape[0] / X.shape[0] == pytest.approx(test_size, abs=0.01)


def test_proporcje_klas_po_podziale():
    """Podzial stratyfikowany zachowuje proporcje klas w obu podzbiorach."""
    X, y = load_data()
    X_train, X_test, y_train, y_test = split_data(X, y)
    udzial_calosc = np.mean(y)
    # Udzial klasy 1 w kazdym podzbiorze rozni sie od calosci o mniej niz 2 p.p.
    assert np.mean(y_train) == pytest.approx(udzial_calosc, abs=0.02)
    assert np.mean(y_test) == pytest.approx(udzial_calosc, abs=0.02)
