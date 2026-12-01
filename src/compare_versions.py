from mlflow import MlflowClient

MODEL_NAME = "klasyfikator-nowotworu"
ALIAS = "champion"

client = MlflowClient(tracking_uri="http://127.0.0.1:5000")

# Pobranie wszystkich wersji modelu z rejestru
wersje = client.search_model_versions(f"name='{MODEL_NAME}'")
wersje = sorted(wersje, key=lambda v: int(v.version))

wyniki = []
for v in wersje:
    mv = client.get_model_version(MODEL_NAME, v.version)
    run = client.get_run(mv.run_id)
    metryki = run.data.metrics
    wyniki.append({
        "wersja": mv.version,
        "run": run.info.run_name,
        "accuracy": metryki.get("accuracy", 0.0),
        "f1_macro": metryki.get("f1_macro", 0.0),
    })

print(f"\nPorownanie wersji modelu {MODEL_NAME}:\n")
print(f"{'Wersja':<8}{'Uruchomienie':<30}{'Accuracy':<12}{'F1 macro':<12}")
print("-" * 62)
for w in wyniki:
    print(f"{w['wersja']:<8}{w['run']:<30}{w['accuracy']:<12.4f}{w['f1_macro']:<12.4f}")

najlepsza = max(wyniki, key=lambda w: w["f1_macro"])
client.set_registered_model_alias(MODEL_NAME, ALIAS, najlepsza["wersja"])

print(f"\nNajwyzsze F1 macro: wersja {najlepsza['wersja']} ({najlepsza['f1_macro']:.4f})")
print(f"Alias '{ALIAS}' wskazuje teraz na wersje {najlepsza['wersja']}")