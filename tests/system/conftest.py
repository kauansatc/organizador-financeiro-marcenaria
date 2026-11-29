"""Fixtures dos testes de sistema: API completa sobre SQLite em memória."""

from datetime import date

import bcrypt
import pytest
from fastapi.testclient import TestClient

from app.api import deps
from app.api.main import criar_app
from app.persistencia.db import fabrica_sessoes
from scripts import seed

HOJE = date(2026, 11, 28)


@pytest.fixture(autouse=True)
def bcrypt_rapido(monkeypatch):
    """bcrypt com custo mínimo só nos testes, para a suíte rodar rápido."""
    original = bcrypt.gensalt
    monkeypatch.setattr(bcrypt, "gensalt", lambda rounds=4, prefix=b"2b": original(4, prefix))


@pytest.fixture
def api(engine):
    seed.executar(engine)
    app = criar_app(engine)
    app.dependency_overrides[deps.hoje] = lambda: HOJE
    app.state.fabrica_teste = fabrica_sessoes(engine)
    return TestClient(app)


def _cabecalho(api, login, senha):
    resposta = api.post("/auth/login", json={"login": login, "senha": senha})
    assert resposta.status_code == 200, resposta.text
    return {"Authorization": f"Bearer {resposta.json()['token']}"}


@pytest.fixture
def financeiro(api):
    return _cabecalho(api, "financeiro", seed.SENHA_DEMO_FINANCEIRO)


@pytest.fixture
def ceo(api):
    return _cabecalho(api, "ceo", seed.SENHA_DEMO_CEO)
