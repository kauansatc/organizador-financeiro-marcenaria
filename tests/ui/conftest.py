"""AppTest da interface com a API simulada (nada de HTTP nem banco)."""

from pathlib import Path
from unittest import mock

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[2] / "ui" / "app.py")

FINANCEIRO = {"id": 1, "nome": "Responsável financeiro", "login": "financeiro", "perfil": "FINANCEIRO"}
CEO = {"id": 2, "nome": "CEO", "login": "ceo", "perfil": "CEO"}


@pytest.fixture
def api_falsa():
    falsa = mock.Mock()
    falsa.listar_lancamentos.return_value = [
        {"id": 1, "categoria": "CUSTO_FIXO", "descricao": "Aluguel", "valor": "2500.00", "mes_referencia": "2026-11"}
    ]
    falsa.listar_clientes.return_value = [{"id": 7, "nome": "Móveis Silva"}]
    falsa.listar_debitos.return_value = [
        {
            "id": 3,
            "cliente_id": 7,
            "cliente_nome": "Móveis Silva",
            "descricao": "Armário planejado",
            "valor": "4000.00",
            "previsao_pagamento": "2026-11-10",
            "mes_referencia": "2026-11",
            "status": "PENDENTE",
            "atrasado": True,
        }
    ]
    falsa.listar_atrasados.return_value = [
        {
            "id": 9,
            "cliente_id": 7,
            "cliente_nome": "Móveis Silva",
            "descricao": "Mesa de outubro",
            "valor": "750.00",
            "previsao_pagamento": "2026-10-10",
            "mes_referencia": "2026-10",
            "status": "PENDENTE",
            "atrasado": True,
        }
    ]
    falsa.resumo.return_value = {
        "mes_referencia": "2026-11",
        "total_custos_fixos": "2800.00",
        "total_custos_variaveis": "820.45",
        "total_despesas_variadas": "150.00",
        "total_recebimentos_previstos": "5000.00",
        "total_recebido": "1000.00",
        "total_pendente": "4000.00",
        "total_atrasado": "0.00",
        "quantidade_atrasados": 0,
        "lucro_esperado": "1229.55",
        "formula_lucro": "recebimentos previstos − custos fixos − custos variáveis − despesas variadas",
        "formula_provisoria": True,
    }
    with mock.patch("ui.cliente_api.conectar", return_value=falsa):
        yield falsa


def abrir(usuario: dict, pagina: str | None = None) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=15)
    at.session_state["token"] = "token-teste"
    at.session_state["usuario"] = usuario
    at.run()
    if pagina:
        at.switch_page(pagina).run()
    assert not at.exception, at.exception
    return at
