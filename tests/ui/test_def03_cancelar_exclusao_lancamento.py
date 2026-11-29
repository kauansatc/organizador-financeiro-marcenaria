from tests.ui.conftest import FINANCEIRO, abrir

PAGINA = "paginas/lancamentos.py"


def excluir(at):
    at.menu_button(key="menu_lanc_1").click("Excluir").run()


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


def test_lista_mostra_lancamento_formatado(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    textos = [m.value for m in at.markdown]
    assert "**Aluguel**" in textos
    assert "**R$ 2.500,00**" in textos
    assert "Custo fixo" in [c.value for c in at.caption]  # sem repetir o mês


def test_obrigatorios_vazios_listados_sem_chamar_api(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.text_input(key="novo_descricao").input("Cola")
    next(b for b in at.button if b.label == "Salvar").click().run()
    assert "Preencha: Categoria, Valor (R$)." in [e.value for e in at.error]
    api_falsa.criar_lancamento.assert_not_called()


def test_editar_abre_dialogo_preenchido_e_fechar_nao_altera(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.menu_button(key="menu_lanc_1").click("Editar").run()
    assert at.text_input(key="editar_1_valor").value == "2500,00"
    at.text_input(key="editar_1_valor").input("1,00")
    # AppTest não fecha diálogos; fechar = on_dismiss=encerrar_edicao, que remove o pedido
    del at.session_state["_edicao_pendente"]
    at.run()
    api_falsa.editar_lancamento.assert_not_called()
    assert not any(t.key == "editar_1_valor" for t in at.text_input)


def test_salvar_edicao_chama_api(api_falsa):
    at = abrir(FINANCEIRO, PAGINA)
    at.menu_button(key="menu_lanc_1").click("Editar").run()
    at.text_input(key="editar_1_valor").input("2600,00")
    next(b for b in at.button if b.label == "Salvar alterações").click().run()
    api_falsa.editar_lancamento.assert_called_once()
    assert api_falsa.editar_lancamento.call_args.args[1]["valor"] == "2600,00"
    assert "_edicao_pendente" not in at.session_state
