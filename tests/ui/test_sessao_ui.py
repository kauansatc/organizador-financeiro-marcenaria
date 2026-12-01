"""Sessão na interface: validação do token e sessão expirada (spec sessao-interface)."""

from unittest import mock

from streamlit.testing.v1 import AppTest

from tests.ui.conftest import APP, FINANCEIRO, abrir
from ui.cliente_api import ErroAPI


def _abrir_so_com_token(eu):
    """Simula a chegada com o cookie: só o token, usuário ainda não validado."""
    with mock.patch("ui.cliente_api.ClienteAPI") as classe:
        classe.return_value.eu.side_effect = eu
        at = AppTest.from_file(APP, default_timeout=15)
        at.session_state["token"] = "tok-cookie"
        at.run()
    assert not at.exception, at.exception
    return at, classe


def test_token_valido_abre_menu_do_perfil(api_falsa):
    at, classe = _abrir_so_com_token(lambda: FINANCEIRO)
    classe.assert_called_once_with("tok-cookie")
    assert at.title[0].value == "Lançamentos"
    assert at.session_state["usuario"] == FINANCEIRO


def test_token_expirado_pede_novo_login(api_falsa):
    def expirado():
        raise ErroAPI(401, "Sessão inválida ou expirada.")

    at, _ = _abrir_so_com_token(expirado)
    assert "expirou" in at.warning[0].value
    assert at.button[0].label == "Entrar novamente"
    api_falsa.listar_lancamentos.assert_not_called()


def test_sem_token_pede_login(api_falsa):
    at = AppTest.from_file(APP, default_timeout=15)
    at.run()
    assert "expirou ou não foi iniciada" in at.warning[0].value


def test_entrar_novamente_vai_para_sair():
    at = AppTest.from_file(APP, default_timeout=15)
    at.run()
    at.button[0].click().run()
    assert any("/sair" in h.proto.body for h in at.get("html"))


def test_401_durante_o_uso_interrompe_a_pagina(api_falsa):
    api_falsa.listar_lancamentos.side_effect = ErroAPI(401, "Sessão inválida ou expirada.")
    at = abrir(FINANCEIRO)
    assert any("expirou" in w.value for w in at.warning)
    assert "usuario" not in at.session_state


def test_401_em_dialogo_de_edicao_encerra_e_bloqueia_pagina(api_falsa):
    api_falsa.editar_lancamento.side_effect = ErroAPI(401, "Sessão inválida ou expirada.")
    at = abrir(FINANCEIRO)
    at.session_state["tabela_lanc_0"] = {"selection": {"rows": [0], "columns": [], "cells": []}}
    at.run()
    at.button(key="editar_lanc").click().run()
    next(b for b in at.button if b.label == "Salvar alterações").click().run()
    assert not at.exception, at.exception
    assert "usuario" not in at.session_state
    assert any("expirou" in w.value for w in at.warning)
    assert not at.dataframe


def test_401_em_dialogo_de_exclusao_encerra_e_bloqueia_pagina(api_falsa):
    api_falsa.excluir_lancamento.side_effect = ErroAPI(401, "Sessão inválida ou expirada.")
    at = abrir(FINANCEIRO)
    at.session_state["tabela_lanc_0"] = {"selection": {"rows": [0], "columns": [], "cells": []}}
    at.run()
    at.button(key="excluir_lanc").click().run()
    at.button(key="exclusao_confirmar").click().run()
    assert not at.exception, at.exception
    assert "usuario" not in at.session_state
    assert any("expirou" in w.value for w in at.warning)
    assert not at.dataframe
