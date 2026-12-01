from tests.ui.conftest import FINANCEIRO, abrir
from ui import formatos

PAGINA = "paginas/lancamentos.py"


def selecionar(at, linha: int = 0):
    """AppTest não clica no canvas da tabela; a seleção entra pelo estado do widget."""
    at.session_state["tabela_lanc_0"] = {"selection": {"rows": [linha], "columns": [], "cells": []}}
    at.run()


def excluir(at):
    selecionar(at)
    at.button(key="excluir_lanc").click().run()


def editar(at):
    selecionar(at)
    at.button(key="editar_lanc").click().run()


def test_def03_cancelar_nao_exclui(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    excluir(at)
    assert at.button(key="exclusao_cancelar")  # diálogo aberto
    api_falsa.excluir_lancamento.assert_not_called()

    at.button(key="exclusao_cancelar").click().run()
    api_falsa.excluir_lancamento.assert_not_called()
    assert "_exclusao_pendente" not in at.session_state


def test_confirmar_exclui(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    excluir(at)
    at.button(key="exclusao_confirmar").click().run()
    api_falsa.excluir_lancamento.assert_called_once_with(1)


def test_lista_mostra_lancamento_em_tabela(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    df = at.dataframe[0].value
    assert list(df.columns) == ["Descrição", "Categoria", "Valor"]  # sem repetir o mês
    assert df.iloc[0].tolist() == ["Aluguel", "Custo fixo", 2500.0]
    assert "Total R$ 2.500,00" in [m.value for m in at.markdown]
    assert at.button(key="excluir_lanc").disabled  # nada selecionado


def test_lista_vazia(api_falsa):
    api_falsa.listar_lancamentos.return_value = []
    at = abrir(FINANCEIRO, PAGINA)
    assert "Nenhum lançamento para o filtro selecionado." in [m.value for m in at.markdown]
    assert not at.dataframe


def test_obrigatorios_vazios_listados_sem_chamar_api(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.text_input(key="novo_descricao").input("Cola")
    next(b for b in at.button if b.label == "Salvar").click().run()
    assert "Preencha: Categoria, Valor (R$)." in [e.value for e in at.error]
    api_falsa.criar_lancamento.assert_not_called()


def test_editar_abre_dialogo_preenchido_e_fechar_nao_altera(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    editar(at)
    assert at.text_input(key="editar_1_valor").value == "2500,00"
    at.text_input(key="editar_1_valor").input("1,00")
    # AppTest não fecha diálogos; fechar = on_dismiss=encerrar_edicao, que remove o pedido
    del at.session_state["_edicao_pendente"]
    at.run()
    api_falsa.editar_lancamento.assert_not_called()
    assert not any(t.key == "editar_1_valor" for t in at.text_input)


def test_salvar_edicao_chama_api(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    editar(at)
    at.text_input(key="editar_1_valor").input("2600,00")
    next(b for b in at.button if b.label == "Salvar alterações").click().run()
    api_falsa.editar_lancamento.assert_called_once()
    assert api_falsa.editar_lancamento.call_args.args[1]["valor"] == "2600,00"
    assert "_edicao_pendente" not in at.session_state


def test_mes_atual_desabilitado_no_mes_corrente_e_volta_ao_mes(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    atual = at.selectbox(key="lanc_mes").value
    assert at.button(key="lanc_mes_atual").disabled
    at.selectbox(key="lanc_mes").set_value(formatos.mes_anterior(atual)).run()
    assert not at.button(key="lanc_mes_atual").disabled
    at.button(key="lanc_mes_atual").click().run()
    assert at.selectbox(key="lanc_mes").value == atual
    assert api_falsa.listar_lancamentos.call_args.args[0] == atual


def test_duas_linhas_editar_desabilitado_e_excluir_em_lote(api_falsa):
    api_falsa.listar_lancamentos.return_value = [
        *api_falsa.listar_lancamentos.return_value,
        {"id": 2, "categoria": "CUSTO_VARIAVEL", "descricao": "Cola", "valor": "80.00", "mes_referencia": "2026-11"},
    ]
    at = abrir(FINANCEIRO, PAGINA)
    at.session_state["tabela_lanc_0"] = {"selection": {"rows": [0, 1], "columns": [], "cells": []}}
    at.run()
    assert at.button(key="editar_lanc").disabled
    at.button(key="excluir_lanc").click().run()
    assert any("2 lançamentos (Aluguel, Cola)" in m.value for m in at.markdown)
    at.button(key="exclusao_cancelar").click().run()
    api_falsa.excluir_lancamento.assert_not_called()  # DEF-03 também em lote
    at.button(key="excluir_lanc").click().run()
    at.button(key="exclusao_confirmar").click().run()
    assert [c.args for c in api_falsa.excluir_lancamento.call_args_list] == [(1,), (2,)]


def test_trocar_de_pagina_com_edicao_aberta_nao_quebra(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    editar(at)
    at.switch_page("paginas/clientes_debitos.py").run()
    assert not at.exception, at.exception
    assert "_edicao_pendente" not in at.session_state


def test_salvar_edicao_limpa_selecao(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    editar(at)
    next(b for b in at.button if b.label == "Salvar alterações").click().run()
    assert at.button(key="editar_lanc").disabled
