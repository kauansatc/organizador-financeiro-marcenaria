from tests.ui.conftest import FINANCEIRO, abrir

PAGINA = "paginas/clientes_debitos.py"


def selecionar(at, chave: str = "debito", linha: int = 0):
    """AppTest não clica no canvas da tabela; a seleção entra pelo estado do widget."""
    at.session_state[f"tabela_{chave}_0"] = {"selection": {"rows": [linha], "columns": [], "cells": []}}
    at.run()


def clicar(at, chave: str):
    at.button(key=chave).click().run()


def test_def03_cancelar_exclusao_de_debito(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    selecionar(at)
    clicar(at, "excluir_debito")
    assert at.button(key="exclusao_cancelar")
    at.button(key="exclusao_cancelar").click().run()
    api_falsa.excluir_debito.assert_not_called()


def test_confirmar_exclusao_de_debito(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    selecionar(at)
    clicar(at, "excluir_debito")
    at.button(key="exclusao_confirmar").click().run()
    api_falsa.excluir_debito.assert_called_once_with(3)


def test_aviso_geral_inclui_atraso_de_outro_mes(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.selectbox(key="deb_mes").set_value("2026-12").run()
    aviso = at.warning[0].value
    assert "1 débito(s) em atraso, somando R$ 750,00" in aviso
    assert "todos os meses" in aviso
    api_falsa.listar_atrasados.assert_called_with()


def test_filtro_atrasado_ignora_mes(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.segmented_control(key="deb_filtro_situacao").set_value("ATRASADO").run()
    assert at.selectbox(key="deb_mes").disabled
    assert at.dataframe[0].value["Descrição"].tolist() == ["Mesa de outubro"]
    api_falsa.listar_atrasados.assert_called_with(None)


def test_tabela_de_debitos(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    df = at.dataframe[0].value
    assert list(df.columns) == ["Descrição", "Cliente", "Previsão", "Valor", "Situação"]
    assert df.iloc[0].tolist() == ["Armário planejado", "Móveis Silva", "10/11/2026", 4000.0, "Atrasado"]
    assert at.button(key="receber_debito").disabled  # nada selecionado


def test_pendente_selecionado_oferece_so_marcar_recebido(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    selecionar(at)
    assert not at.button(key="receber_debito").disabled
    assert not any(b.key == "pendente_debito" for b in at.button)
    clicar(at, "receber_debito")
    api_falsa.alterar_situacao.assert_called_once_with(3, "RECEBIDO")


def test_recebido_selecionado_oferece_marcar_pendente(api_falsa):
    api_falsa.listar_debitos.return_value = [
        {**api_falsa.listar_debitos.return_value[0], "status": "RECEBIDO", "atrasado": False}
    ]
    at = abrir(FINANCEIRO, PAGINA)
    selecionar(at)
    assert not any(b.key == "receber_debito" for b in at.button)
    clicar(at, "pendente_debito")
    api_falsa.alterar_situacao.assert_called_once_with(3, "PENDENTE")


def test_editar_debito_em_dialogo(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    selecionar(at)
    clicar(at, "editar_debito")
    assert at.text_input(key="editar_debito_3_descricao").value == "Armário planejado"
    next(b for b in at.button if b.label == "Salvar alterações").click().run()
    api_falsa.editar_debito.assert_called_once()


def test_exclusao_de_cliente_avisa_a_regra(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.segmented_control(key="cd_visao").set_value("Clientes").run()
    selecionar(at, "cliente")
    clicar(at, "excluir_cliente")
    assert any("Clientes com débitos cadastrados não podem ser excluídos." in i.value for i in at.info)
    at.button(key="exclusao_cancelar").click().run()
    api_falsa.excluir_cliente.assert_not_called()


def test_cliente_sem_nome_nao_chama_api(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.segmented_control(key="cd_visao").set_value("Clientes").run()
    next(b for b in at.button if b.label == "Adicionar").click().run()
    assert "Preencha: Nome do cliente." in [e.value for e in at.error]
    api_falsa.criar_cliente.assert_not_called()
