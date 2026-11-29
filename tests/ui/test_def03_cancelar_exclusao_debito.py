from tests.ui.conftest import FINANCEIRO, abrir

PAGINA = "paginas/clientes_debitos.py"


def test_def03_cancelar_exclusao_de_debito(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.menu_button(key="menu_debito_3").click("Excluir").run()
    assert at.button(key="exclusao_cancelar")
    at.button(key="exclusao_cancelar").click().run()
    api_falsa.excluir_debito.assert_not_called()


def test_confirmar_exclusao_de_debito(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.menu_button(key="menu_debito_3").click("Excluir").run()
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
    assert "**Mesa de outubro**" in [m.value for m in at.markdown]
    api_falsa.listar_atrasados.assert_called_with(None)


def test_marcar_recebido_e_acao_principal_da_linha(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.button(key="receber_3").click().run()
    api_falsa.alterar_situacao.assert_called_once_with(3, "RECEBIDO")


def test_editar_debito_em_dialogo(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.menu_button(key="menu_debito_3").click("Editar").run()
    assert at.text_input(key="editar_debito_3_descricao").value == "Armário planejado"
    next(b for b in at.button if b.label == "Salvar alterações").click().run()
    api_falsa.editar_debito.assert_called_once()


def test_exclusao_de_cliente_avisa_a_regra(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.segmented_control(key="cd_visao").set_value("Clientes").run()
    at.menu_button(key="menu_cliente_7").click("Excluir").run()
    assert any("Clientes com débitos cadastrados não podem ser excluídos." in i.value for i in at.info)
    at.button(key="exclusao_cancelar").click().run()
    api_falsa.excluir_cliente.assert_not_called()


def test_cliente_sem_nome_nao_chama_api(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.segmented_control(key="cd_visao").set_value("Clientes").run()
    next(b for b in at.button if b.label == "Adicionar").click().run()
    assert "Preencha: Nome do cliente." in [e.value for e in at.error]
    api_falsa.criar_cliente.assert_not_called()
