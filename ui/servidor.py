"""Servidor da interface: o app Streamlit mais as rotas de login e saída (design U1).

Execução: `make ui` (ou `make run`), que roda `streamlit run ui/servidor.py`.
Rodar `streamlit run ui/app.py` direto também abre a interface, mas sem /entrar e /sair.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # permite `from ui import ...`

import streamlit as st
from starlette.middleware import Middleware

from ui.sessao_web import ROTAS, ExigeSessao

app = st.App("app.py", routes=ROTAS, middleware=[Middleware(ExigeSessao)])
