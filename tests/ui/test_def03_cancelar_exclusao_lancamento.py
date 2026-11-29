from tests.ui.conftest import FINANCEIRO, abrir

PAGINA = "paginas/lancamentos.py"


def test_def03_cancelar_nao_exclui(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.button(key="excluir_1").click().run()
    assert at.button(key="exclusao_cancelar")  # diálogo aberto
    api_falsa.excluir_lancamento.assert_not_called()

    at.button(key="exclusao_cancelar").click().run()
    api_falsa.excluir_lancamento.assert_not_called()
    assert "_exclusao_pendente" not in at.session_state


def test_confirmar_exclui(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.button(key="excluir_1").click().run()
    at.button(key="exclusao_confirmar").click().run()
    api_falsa.excluir_lancamento.assert_called_once_with(1)


def test_lista_mostra_lancamento_formatado(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    textos = [m.value for m in at.markdown]
    assert "**Aluguel**" in textos
    assert "**R$ 2.500,00**" in textos
