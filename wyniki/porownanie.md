## Porownanie modelu bazowego i strojonego

| Model | Dokladnosc CV | Dokladnosc testowa |
| --- | --- | --- |
| Bazowy (domyslne hiperparametry) | 0.9538 | 0.9561 |
| Strojony (Optuna, 50 prob) | 0.9692 | 0.9649 |

Najlepsze hiperparametry: `{'n_estimators': 146, 'max_depth': 15, 'min_samples_split': 2, 'min_samples_leaf': 1, 'max_features': 'sqrt', 'criterion': 'entropy', 'bootstrap': False}`
