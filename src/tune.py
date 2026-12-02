import optuna
from optuna_integration.mlflow import MLflowCallback

from src.config import LICZBA_PROB, MLFLOW_URI, STORAGE, STUDY_NAME
from src.data import load_data, split_data
from src.evaluate import evaluate_model
from src.train import train_model


def objective(trial, X_train, X_test, y_train, y_test):
    # Przestrzen przeszukiwania z laboratorium 2
    params = {
        "n_estimators": trial.suggest_int("n_estimators", 50, 400),
        "max_depth": trial.suggest_int("max_depth", 2, 20),
        "min_samples_split": trial.suggest_int("min_samples_split", 2, 20),
        "min_samples_leaf": trial.suggest_int("min_samples_leaf", 1, 10),
        "max_features": trial.suggest_categorical(
            "max_features", ["sqrt", "log2", None]
        ),
        "criterion": trial.suggest_categorical("criterion", ["gini", "entropy"]),
        "bootstrap": trial.suggest_categorical("bootstrap", [True, False]),
    }
    model = train_model(X_train, y_train, params)
    return evaluate_model(model, X_test, y_test)


def main():
    X, y = load_data()
    X_train, X_test, y_train, y_test = split_data(X, y)

    mlflow_callback = MLflowCallback(
        tracking_uri=MLFLOW_URI,
        metric_name="accuracy",
    )

    study = optuna.create_study(
        study_name=STUDY_NAME,
        storage=STORAGE,
        direction="maximize",
        load_if_exists=True,
        pruner=optuna.pruners.MedianPruner(),
    )
    study.optimize(
        lambda trial: objective(trial, X_train, X_test, y_train, y_test),
        n_trials=LICZBA_PROB,
        callbacks=[mlflow_callback],
    )

    print(f"Najlepsze parametry: {study.best_params}")
    print(f"Najlepsza trafnosc: {study.best_value:.4f}")


if __name__ == "__main__":
    main()
