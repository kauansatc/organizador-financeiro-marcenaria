from tests.ui.conftest import FINANCEIRO, abrir

PAGINA = "paginas/clientes_debitos.py"


def test_def03_cancelar_exclusao_de_debito(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.button(key="excluir_debito_3").click().run()
    assert at.button(key="exclusao_cancelar")
    at.button(key="exclusao_cancelar").click().run()
    api_falsa.excluir_debito.assert_not_called()


def test_confirmar_exclusao_de_debito(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.button(key="excluir_debito_3").click().run()
    at.button(key="exclusao_confirmar").click().run()
    api_falsa.excluir_debito.assert_called_once_with(3)


def test_atraso_destacado(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    assert "1 débito(s) em atraso" in at.warning[0].value
