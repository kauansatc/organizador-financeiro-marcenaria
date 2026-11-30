"""Tabela de registros, edição e campos obrigatórios (spec interface-registros)."""

from streamlit.testing.v1 import AppTest

from ui.componentes import faltando

REGISTROS = [
    {"id": 1, "descricao": "Aluguel", "valor": "2500.00", "status": "PENDENTE"},
    {"id": 2, "descricao": "Cola", "valor": "820.45", "status": "RECEBIDO"},
]


def test_faltando_lista_todos_os_vazios_na_ordem():
    rotulos = {"categoria": "Categoria", "descricao": "Descrição", "valor": "Valor (R$)"}
    assert faltando({"categoria": None, "descricao": "Cola", "valor": "  "}, rotulos) == ["Categoria", "Valor (R$)"]
    assert faltando({"categoria": "CUSTO_FIXO", "descricao": "x", "valor": "0"}, rotulos) == []


def _pagina():
    import streamlit as st

    from tests.ui.test_componentes import REGISTROS
    from ui import componentes

    excluidos = st.session_state.setdefault("excluidos", [])
    salvos = st.session_state.setdefault("salvos", [])
    componentes.tabela_registros(
        "r",
        REGISTROS,
        lambda r: {"Descrição": r["descricao"], "Valor": r["valor"], "Situação": r["status"].title()},
        nome="Registro",
        titulo=lambda r: r["descricao"],
        formulario=lambda r: {"descricao": st.text_input("Descrição", value=r["descricao"], key=f"ed_{r['id']}")},
        salvar=lambda r, dados: salvos.append((r["id"], dados)) is None,
        excluir=excluidos.append,
        aviso_exclusao="Regra de exclusão.",
        total="Total R$ 3.320,45",
    )
    if componentes.conferir_obrigatorios({"a": "", "b": None}, {"a": "Campo A", "b": "Campo B"}):
        st.write("ok")


def _abrir():
    at = AppTest.from_function(_pagina, default_timeout=15)
    at.run()
    assert not at.exception, at.exception
    return at


def selecionar(at, linha: int, chave: str = "tabela_r_0"):
    """AppTest não clica no canvas da tabela; a seleção entra pelo estado do widget."""
    at.session_state[chave] = {"selection": {"rows": [linha], "columns": [], "cells": []}}
    at.run()


def test_tabela_valor_numerico_exibido_em_reais():
    at = _abrir()
    df = at.dataframe[0].value
    assert list(df.columns) == ["Descrição", "Valor", "Situação"]
    assert df["Valor"].tolist() == [2500.0, 820.45]  # número: ordena certo pelo cabeçalho
    estilo = at.dataframe[0].proto.arrow_data.styler.display_values  # texto exibido (Styler)
    assert b"R$ 2.500,00" in estilo and b"R$ 820,45" in estilo
    assert "Total R$ 3.320,45" in [m.value for m in at.markdown]


def test_sem_selecao_nao_ha_dialogo_nem_barra_de_acoes():
    at = _abrir()
    assert not any(b.key in ("excluir_r", "editar_r") for b in at.button)
    assert not any(t.key and t.key.startswith("ed_") for t in at.text_input)


def test_clicar_na_linha_abre_o_registro_preenchido():
    at = _abrir()
    selecionar(at, 1)
    assert at.text_input(key="ed_2").value == "Cola"
    at.text_input(key="ed_2").input("Cola branca")
    next(b for b in at.button if b.label == "Salvar alterações").click().run()
    assert at.session_state["salvos"] == [(2, {"descricao": "Cola branca"})]
    assert not any(t.key == "ed_2" for t in at.text_input)  # salvou: diálogo fechado, linha desmarcada


def test_excluir_pede_confirmacao_e_cancelar_volta_ao_formulario():
    at = _abrir()
    selecionar(at, 0)
    at.button(key="excluir_r").click().run()
    assert at.button(key="exclusao_cancelar")
    assert any("Regra de exclusão." in i.value for i in at.info)
    at.button(key="exclusao_cancelar").click().run()
    assert at.session_state["excluidos"] == []
    assert at.text_input(key="ed_1").value == "Aluguel"  # de volta ao formulário


def test_confirmar_exclui_e_desmarca_a_linha():
    at = _abrir()
    selecionar(at, 0)
    at.button(key="excluir_r").click().run()
    at.button(key="exclusao_confirmar").click().run()
    assert at.session_state["excluidos"] == [1]
    assert not any(t.key == "ed_1" for t in at.text_input)  # a tabela ganhou chave nova, sem seleção


def test_fechar_o_dialogo_desmarca_a_linha():
    at = _abrir()
    selecionar(at, 0)
    # AppTest não fecha diálogos; o X chama on_dismiss=fechar_registro, que troca a chave da tabela
    at.session_state["_versao_tabelas"] = 1
    at.run()
    assert not any(t.key == "ed_1" for t in at.text_input)
    assert at.session_state["salvos"] == []


def test_conferir_obrigatorios_mostra_todos():
    at = _abrir()
    assert at.error[0].value == "Preencha: Campo A, Campo B."
