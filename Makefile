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

# ------------------------------------------------------------ relatório (Etapa 8)
# make relatorio        rascunho .docx com as pendências como comentários do Word
# make relatorio-final  versão de entrega, sem comentários (.docx e .pdf)
RVENV := .venv-relatorio
RSTAMP := $(RVENV)/.instalado
RSRC := relatorio/relatorio_final.md
RDEPS := $(RSRC) relatorio/md2docx.py relatorio/graficos.py relatorio/modelo-artigo.docx

.PHONY: relatorio relatorio-final

relatorio: relatorio/rascunho.docx

relatorio-final: relatorio/relatorio_final.docx relatorio/relatorio_final.pdf

relatorio/rascunho.docx: $(RDEPS) | $(RSTAMP)
	$(RVENV)/bin/python relatorio/md2docx.py $(RSRC) -o $@

relatorio/relatorio_final.docx: $(RDEPS) | $(RSTAMP)
	$(RVENV)/bin/python relatorio/md2docx.py $(RSRC) -o $@ --sem-comentarios

relatorio/relatorio_final.pdf: relatorio/relatorio_final.docx
	soffice -env:UserInstallation=file://$(CURDIR)/$(RVENV)/lo-perfil --headless --convert-to pdf --outdir relatorio $<

$(RSTAMP): relatorio/requirements.txt
	test -x $(RVENV)/bin/python || python3 -m venv $(RVENV)
	$(RVENV)/bin/pip install -q -r relatorio/requirements.txt
	touch $@
