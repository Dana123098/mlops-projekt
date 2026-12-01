PYTHON = python
KATALOGI = src/ tests/

.PHONY: install data lint format test tune train all clean serve

install:
	uv pip install -r requirements.txt

data:
	dvc pull

lint:
	ruff check $(KATALOGI)

format:
	ruff format $(KATALOGI)
	ruff check --fix $(KATALOGI)

test:
	pytest tests/ -v

tune: data
	$(PYTHON) -m src.tune

train: data
	$(PYTHON) -m src.train

all: lint test train

clean:
	$(PYTHON) -c "import pathlib, shutil; [shutil.rmtree(p, ignore_errors=True) for p in pathlib.Path('.').rglob('__pycache__') if '.venv' not in p.parts]; [shutil.rmtree(p, ignore_errors=True) for p in ['.pytest_cache', '.ruff_cache']]"

serve:
	$(PYTHON) -m uvicorn src.api:app --host 127.0.0.1 --port 8000 --reload
