"""Componentes de linha, edição e campos obrigatórios (spec interface-registros)."""

from streamlit.testing.v1 import AppTest

from ui.componentes import faltando


def test_faltando_lista_todos_os_vazios_na_ordem():
    rotulos = {"categoria": "Categoria", "descricao": "Descrição", "valor": "Valor (R$)"}
    assert faltando({"categoria": None, "descricao": "Cola", "valor": "  "}, rotulos) == ["Categoria", "Valor (R$)"]
    assert faltando({"categoria": "CUSTO_FIXO", "descricao": "x", "valor": "0"}, rotulos) == []


def _pagina():
    import streamlit as st

    from ui import componentes

    excluidos = st.session_state.setdefault("excluidos", [])
    componentes.confirmar_exclusao()
    if componentes.linha_registro(
        "r1",
        "Aluguel",
        "Custo fixo",
        (excluidos.append, 1),
        valor="2500.00",
        situacao=("PENDENTE", True),
        aviso_exclusao="Regra de exclusão.",
    ):
        st.session_state["editou"] = True
    if componentes.conferir_obrigatorios({"a": "", "b": None}, {"a": "Campo A", "b": "Campo B"}):
        st.write("ok")


def _abrir():
    at = AppTest.from_function(_pagina, default_timeout=15)
    at.run()
    assert not at.exception, at.exception
    return at


def test_linha_mostra_informacoes_e_menu():
    at = _abrir()
    textos = [m.value for m in at.markdown]
    assert "**Aluguel**" in textos
    assert "**R$ 2.500,00**" in textos
    assert at.caption[0].value == "Custo fixo"
    menu = at.menu_button(key="menu_r1")
    assert menu.label == "Mais ações"
    assert menu.options == [":material/edit: Editar", ":material/delete: Excluir"]


def test_menu_editar_devolve_true():
    at = _abrir()
    at.menu_button(key="menu_r1").click("Editar").run()
    assert at.session_state["editou"] is True


def test_menu_excluir_abre_dialogo_com_aviso_e_cancelar_nao_exclui():
    at = _abrir()
    at.menu_button(key="menu_r1").click("Excluir").run()
    assert at.button(key="exclusao_cancelar")
    assert any("Regra de exclusão." in i.value for i in at.info)
    at.button(key="exclusao_cancelar").click().run()
    assert at.session_state["excluidos"] == []


def test_conferir_obrigatorios_mostra_todos():
    at = _abrir()
    assert at.error[0].value == "Preencha: Campo A, Campo B."
