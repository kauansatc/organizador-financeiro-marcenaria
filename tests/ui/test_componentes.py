"""Tabela de registros, edição e campos obrigatórios (spec interface-registros)."""

from streamlit.testing.v1 import AppTest

from ui.componentes import descrever, faltando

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

    from ui.cliente_api import ErroAPI

    excluidos = st.session_state.setdefault("excluidos", [])

    def excluir(id_: int) -> None:
        if id_ in st.session_state.get("recusar", ()):
            raise ErroAPI(409, "Tem débitos cadastrados.")
        excluidos.append(id_)
    componentes.confirmar_exclusao()
    editado = componentes.tabela_registros(
        "r",
        REGISTROS,
        lambda r: {"Descrição": r["descricao"], "Valor": r["valor"], "Situação": r["status"].title()},
        titulo=lambda r: r["descricao"],
        excluir=excluir,
        aviso_exclusao="Regra de exclusão.",
        total="Total R$ 3.320,45",
    )
    if editado is not None:
        st.session_state["editou"] = editado["id"]
    if componentes.conferir_obrigatorios({"a": "", "b": None}, {"a": "Campo A", "b": "Campo B"}):
        st.write("ok")


def _abrir():
    at = AppTest.from_function(_pagina, default_timeout=15)
    at.run()
    assert not at.exception, at.exception
    return at


def selecionar(at, linha: int | list[int], chave: str = "tabela_r_0"):
    """AppTest não clica no canvas da tabela; a seleção entra pelo estado do widget."""
    linhas = linha if isinstance(linha, list) else [linha]
    at.session_state[chave] = {"selection": {"rows": linhas, "columns": [], "cells": []}}
    at.run()


def test_tabela_valor_numerico_exibido_em_reais():
    at = _abrir()
    df = at.dataframe[0].value
    assert list(df.columns) == ["Descrição", "Valor", "Situação"]
    assert df["Valor"].tolist() == [2500.0, 820.45]  # número: ordena certo pelo cabeçalho
    estilo = at.dataframe[0].proto.arrow_data.styler.display_values  # texto exibido (Styler)
    assert b"R$ 2.500,00" in estilo and b"R$ 820,45" in estilo
    assert "Total R$ 3.320,45" in [m.value for m in at.markdown]


def test_acoes_desabilitadas_sem_selecao():
    at = _abrir()
    assert at.button(key="editar_r").disabled
    assert at.button(key="excluir_r").disabled


def test_selecionar_e_editar_devolve_o_registro():
    at = _abrir()
    selecionar(at, 1)
    assert not at.button(key="editar_r").disabled
    at.button(key="editar_r").click().run()
    assert at.session_state["editou"] == 2


def test_excluir_abre_dialogo_com_aviso_e_cancelar_nao_exclui():
    at = _abrir()
    selecionar(at, 0)
    at.button(key="excluir_r").click().run()
    assert at.button(key="exclusao_cancelar")
    assert any("Regra de exclusão." in i.value for i in at.info)
    at.button(key="exclusao_cancelar").click().run()
    assert at.session_state["excluidos"] == []


def test_confirmar_exclui_e_limpa_a_selecao():
    at = _abrir()
    selecionar(at, 0)
    at.button(key="excluir_r").click().run()
    at.button(key="exclusao_confirmar").click().run()
    assert at.session_state["excluidos"] == [1]
    assert at.button(key="editar_r").disabled  # a tabela ganhou chave nova, sem seleção


def test_conferir_obrigatorios_mostra_todos():
    at = _abrir()
    assert at.error[0].value == "Preencha: Campo A, Campo B."


def test_descrever_um_e_varios():
    assert descrever(["Aluguel"]) == "Aluguel"
    assert descrever(["A", "B"], "lançamentos") == "2 lançamentos (A, B)"
    assert descrever([str(i) for i in range(7)]) == "7 registros (0, 1, 2, 3, 4 e mais 2)"


def test_varias_linhas_desabilitam_editar():
    at = _abrir()
    selecionar(at, [0, 1])
    assert at.button(key="editar_r").disabled
    assert not at.button(key="excluir_r").disabled


def test_excluir_varios_uma_confirmacao_e_cancelar_nao_exclui():
    at = _abrir()
    selecionar(at, [0, 1])
    at.button(key="excluir_r").click().run()
    assert any("2 registros (Aluguel, Cola)" in m.value for m in at.markdown)
    at.button(key="exclusao_cancelar").click().run()
    assert at.session_state["excluidos"] == []


def test_confirmar_exclui_todos_os_selecionados():
    at = _abrir()
    selecionar(at, [0, 1])
    at.button(key="excluir_r").click().run()
    at.button(key="exclusao_confirmar").click().run()
    assert at.session_state["excluidos"] == [1, 2]
    assert at.button(key="excluir_r").disabled  # seleção limpa


def test_recusa_parcial_informa_qual_nao_foi_excluido():
    at = _abrir()
    at.session_state["recusar"] = [2]
    selecionar(at, [0, 1])
    at.button(key="excluir_r").click().run()
    at.button(key="exclusao_confirmar").click().run()
    assert at.session_state["excluidos"] == [1]
    assert at.session_state["_aviso"] == (
        "erro",
        "Não foi possível concluir para: Cola (Tem débitos cadastrados.). O outro foi concluído.",
    )
