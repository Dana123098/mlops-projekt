from pathlib import Path

import optuna
from optuna.trial import TrialState
from optuna.visualization import plot_optimization_history, plot_param_importances
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import cross_val_score, train_test_split

SEED = 42
N_TRIALS = 50
WYNIKI = Path("wyniki")
WYNIKI.mkdir(exist_ok=True)


# Cwiczenie 2: zbior danych i model bazowy

X, y = load_breast_cancer(return_X_y=True)

# Podzial 80/20; stratify zachowuje proporcje klas
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=SEED, stratify=y
)

baseline = RandomForestClassifier(random_state=SEED)
baseline_cv = cross_val_score(baseline, X_train, y_train, cv=5, scoring="accuracy")
baseline.fit(X_train, y_train)
baseline_test_acc = baseline.score(X_test, y_test)

print("\n2: model bazowy")
print(f"Baseline, dokladnosc CV: {baseline_cv.mean():.4f} (odch. std. {baseline_cv.std():.4f})")
print(f"Baseline, dokladnosc na zbiorze testowym: {baseline_test_acc:.4f}")



# Cwiczenie 3 + cwiczenie samodzielne 1: funkcja celu
# Do 3 hiperparametrow z instrukcji dodano 4 nowe:
# min_samples_leaf (int), max_features, criterion, bootstrap (categorical)

def objective(trial):
    params = {
        # hiperparametry z instrukcji
        "n_estimators": trial.suggest_int("n_estimators", 50, 400),
        "max_depth": trial.suggest_int("max_depth", 2, 20),
        "min_samples_split": trial.suggest_int("min_samples_split", 2, 20),
        # rozszerzenie przestrzeni (cwiczenie samodzielne 1)
        "min_samples_leaf": trial.suggest_int("min_samples_leaf", 1, 10),
        "max_features": trial.suggest_categorical("max_features", ["sqrt", "log2", None]),
        "criterion": trial.suggest_categorical("criterion", ["gini", "entropy"]),
        "bootstrap": trial.suggest_categorical("bootstrap", [True, False]),
    }
    model = RandomForestClassifier(**params, random_state=SEED, n_jobs=-1)
    # Ocena tylko na czesci treningowej - zbior testowy nie bierze udzialu w strojeniu
    return cross_val_score(model, X_train, y_train, cv=5, scoring="accuracy").mean()



# Cwiczenie 4 + cwiczenie samodzielne 2: optymalizacja i porownanie

print(f"\n 4: optymalizacja RandomForest ({N_TRIALS} prob) ")
study = optuna.create_study(
    direction="maximize",
    study_name="rf_tuning",
    sampler=optuna.samplers.TPESampler(seed=SEED),  # seed = powtarzalne wyniki
)
study.optimize(objective, n_trials=N_TRIALS)

print("Najlepsza wartosc funkcji celu (dokladnosc CV):", round(study.best_value, 4))
print("Najlepsza konfiguracja hiperparametrow:", study.best_params)

best_model = RandomForestClassifier(**study.best_params, random_state=SEED, n_jobs=-1)
best_model.fit(X_train, y_train)
tuned_test_acc = best_model.score(X_test, y_test)

print(f"Model strojony, dokladnosc na zbiorze testowym: {tuned_test_acc:.4f}")
print(f"Model bazowy, dokladnosc na zbiorze testowym: {baseline_test_acc:.4f}")

tabela = f"""| Model | Dokladnosc CV | Dokladnosc testowa |
| --- | --- | --- |
| Bazowy (domyslne hiperparametry) | {baseline_cv.mean():.4f} | {baseline_test_acc:.4f} |
| Strojony (Optuna, {N_TRIALS} prob) | {study.best_value:.4f} | {tuned_test_acc:.4f} |
"""
print("\n 2: porownanie ")
print(tabela)

with open(WYNIKI / "porownanie.md", "w", encoding="utf-8") as f:
    f.write("## Porownanie modelu bazowego i strojonego\n\n")
    f.write(tabela)
    f.write(f"\nNajlepsze hiperparametry: `{study.best_params}`\n")



# Cwiczenie 5: przycinanie prob (MedianPruner)

X_tr, X_val, y_tr, y_val = train_test_split(
    X_train, y_train, test_size=0.25, random_state=SEED, stratify=y_train
)


def objective_pruning(trial):
    params = {
        "n_estimators": 300,  # celowo duzo etapow - o przerwaniu decyduje pruner
        "learning_rate": trial.suggest_float("learning_rate", 1e-3, 0.3, log=True),
        "max_depth": trial.suggest_int("max_depth", 2, 8),
    }
    model = GradientBoostingClassifier(**params, random_state=SEED)
    model.fit(X_tr, y_tr)

    acc = 0.0
    for step, y_pred in enumerate(model.staged_predict(X_val)):
        acc = accuracy_score(y_val, y_pred)
        trial.report(acc, step)          # raportowanie wyniku posredniego
        if trial.should_prune():         # decyzja prunera
            raise optuna.TrialPruned()
    return acc


print("\n5: przycinanie prob (MedianPruner, 40 prob) ")
study_pruned = optuna.create_study(
    direction="maximize",
    sampler=optuna.samplers.TPESampler(seed=SEED),
    pruner=optuna.pruners.MedianPruner(n_startup_trials=5, n_warmup_steps=20),
)
study_pruned.optimize(objective_pruning, n_trials=40)

pruned = [t for t in study_pruned.trials if t.state == TrialState.PRUNED]
complete = [t for t in study_pruned.trials if t.state == TrialState.COMPLETE]
print(f"Proby ukonczone: {len(complete)}, proby przyciete: {len(pruned)}")



# Cwiczenie 6 + cwiczenie samodzielne 3: wizualizacje (zapis do HTML)

fig1 = plot_optimization_history(study)
fig1.write_html(str(WYNIKI / "historia_optymalizacji.html"), include_plotlyjs="cdn")

fig2 = plot_param_importances(study)
fig2.write_html(str(WYNIKI / "waznosc_hiperparametrow.html"), include_plotlyjs="cdn")

print("\n 6: wykresy zapisane w katalogu wyniki/")
print("historia_optymalizacji.html, waznosc_hiperparametrow.html, porownanie.md")