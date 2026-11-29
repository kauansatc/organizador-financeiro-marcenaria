from datetime import date

from tests.ui.conftest import CEO, FINANCEIRO, abrir
from ui import formatos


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
    textos = [m.value for m in at.markdown]
    assert not any("Risco de caixa" in t for t in textos)
    assert any("Lucro positivo" in t and ":green-badge" in t for t in textos)


def test_lucro_negativo_selo_vermelho(api_falsa):
    api_falsa.resumo.return_value = {**api_falsa.resumo.return_value, "lucro_esperado": "-200.00"}
    at = abrir(CEO)
    assert any("Risco de caixa" in m.value and ":red-badge" in m.value for m in at.markdown)


def test_lucro_zero_sem_selo(api_falsa):
    api_falsa.resumo.return_value = {**api_falsa.resumo.return_value, "lucro_esperado": "0.00"}
    at = abrir(CEO)
    assert not any("Lucro positivo" in m.value or "Risco de caixa" in m.value for m in at.markdown)


def test_variacao_contra_mes_anterior(api_falsa):
    base = api_falsa.resumo.return_value
    mes_atual = date.today().strftime("%Y-%m")
    api_falsa.resumo.side_effect = lambda mes: {
        **base,
        "lucro_esperado": "1729.55" if mes == mes_atual else "1000.00",
    }
    at = abrir(CEO)
    lucro = next(m for m in at.metric if m.label == "Lucro esperado")
    assert lucro.value == "R$ 1.729,55"
    assert lucro.delta == "+R$ 729,55"
    meses = [c.args[0] for c in api_falsa.resumo.call_args_list]
    assert formatos.mes_anterior(mes_atual) in meses


def test_ceo_so_tem_resumo(api_falsa):
    at = abrir(CEO)
    assert at.title[0].value == "Resumo mensal"
    api_falsa.listar_lancamentos.assert_not_called()
    api_falsa.listar_debitos.assert_not_called()


def test_financeiro_abre_em_lancamentos(api_falsa):
    at = abrir(FINANCEIRO)
    assert at.title[0].value == "Lançamentos"


def test_sidebar_nao_repete_perfil_igual_ao_nome(api_falsa):
    at = abrir(CEO)  # nome "CEO", perfil "CEO"
    assert [c.value for c in at.sidebar.caption] == []
    at = abrir(FINANCEIRO)
    assert [c.value for c in at.sidebar.caption] == ["Financeiro"]
