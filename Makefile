PY ?= python3
VENV := .venv
BIN := $(VENV)/bin

.PHONY: install seed seed-demo run api ui test

install:
	@$(PY) -c "import sys; assert sys.version_info >= (3, 14), 'Python >= 3.14 é necessário'"
	$(PY) -m venv $(VENV)
	$(BIN)/pip install -q -r requirements.txt

seed:
	$(BIN)/python -m scripts.seed

seed-demo:
	$(BIN)/python -m scripts.seed --demo

api:
	$(BIN)/uvicorn app.api.main:app --port 8000

ui:
	$(BIN)/streamlit run ui/servidor.py --server.port 8501

run:
	@echo "API em http://localhost:8000/docs | UI em http://localhost:8501"
	$(BIN)/uvicorn app.api.main:app --port 8000 & API_PID=$$!; \
	trap "kill $$API_PID" EXIT INT TERM; \
	$(BIN)/streamlit run ui/servidor.py --server.port 8501

test:
	$(BIN)/pytest -q
