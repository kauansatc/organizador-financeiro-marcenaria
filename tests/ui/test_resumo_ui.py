from tests.ui.conftest import CEO, FINANCEIRO, abrir


def metricas(at):
    return {m.label: m.value for m in at.metric}


def test_resumo_formatado(api_falsa):
    at = abrir(CEO)
    m = metricas(at)
    assert m["Lucro esperado"] == "R$ 1.229,55"
    assert m["Custos fixos"] == "R$ 2.800,00"
    assert m["Previsto no mês"] == "R$ 5.000,00"
    assert any("Fórmula provisória" in c.value for c in at.caption)


def test_lucro_negativo_mostra_risco(api_falsa):
    api_falsa.resumo.return_value = {**api_falsa.resumo.return_value, "lucro_esperado": "-100.00"}
    at = abrir(CEO)
    assert metricas(at)["Lucro esperado"] == "-R$ 100,00"
    assert any("Risco de caixa" in m.value for m in at.markdown)  # st.badge vira markdown


def test_lucro_positivo_sem_risco(api_falsa):
    at = abrir(CEO)
    assert not any("Risco de caixa" in m.value for m in at.markdown)


def test_ceo_so_tem_resumo(api_falsa):
    at = abrir(CEO)
    assert at.title[0].value == "Resumo mensal"
    api_falsa.listar_lancamentos.assert_not_called()
    api_falsa.listar_debitos.assert_not_called()


def test_financeiro_abre_em_lancamentos(api_falsa):
    at = abrir(FINANCEIRO)
    assert at.title[0].value == "Lançamentos"
