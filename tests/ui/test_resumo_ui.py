from datetime import date

from tests.ui.conftest import CEO, FINANCEIRO, abrir
from ui import formatos


def metricas(at):
    return {m.label: m.value for m in at.metric}


def test_resumo_formatado(api_falsa):
    at = abrir(CEO)
    m = metricas(at)
    assert m["Lucro esperado"] == "R$ 1.229,55"
    assert m["Recebimentos previstos"] == "R$ 5.000,00"
    assert m["Total de despesas"] == "R$ 3.770,45"
    assert any("Fórmula provisória" in c.value for c in at.caption)


def test_tres_indicadores_na_ordem(api_falsa):
    at = abrir(CEO)
    assert [m.label for m in at.metric] == ["Lucro esperado", "Recebimentos previstos", "Total de despesas"]


def test_detalhamento_com_os_valores_da_api(api_falsa):
    at = abrir(CEO)
    tabela = at.dataframe[0].value
    assert dict(zip(tabela["Item"], tabela["Valor"])) == {
        "Custos fixos": 2800.00,
        "Custos variáveis": 820.45,
        "Despesas variadas": 150.00,
        "Recebido": 1000.00,
        "Pendente": 4000.00,
        "Atrasado": 0.00,
    }
    exibidos = at.dataframe[0].proto.arrow_data.styler.display_values  # texto que aparece na tela
    for texto in ("R$ 2.800,00", "R$ 820,45", "R$ 0,00"):
        assert texto.encode() in exibidos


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


def _com_atraso(api_falsa):
    api_falsa.resumo.return_value = {**api_falsa.resumo.return_value, "quantidade_atrasados": 1, "total_atrasado": "750.00"}


def test_mes_atual_no_resumo(api_falsa):
    at = abrir(CEO)
    atual = at.selectbox(key="resumo_mes").value
    assert at.button(key="resumo_mes_atual").disabled
    at.selectbox(key="resumo_mes").set_value(formatos.mes_anterior(atual)).run()
    at.button(key="resumo_mes_atual").click().run()
    assert at.selectbox(key="resumo_mes").value == atual


def test_ver_atrasados_do_resumo_abre_debitos_filtrado(api_falsa):
    _com_atraso(api_falsa)
    at = abrir(FINANCEIRO, "paginas/resumo.py")
    at.button(key="resumo_ver_atrasados").click().run()
    assert not at.exception, at.exception
    assert at.title[0].value == "Clientes e débitos"
    assert at.segmented_control(key="deb_filtro_situacao").value == "ATRASADO"
    assert at.dataframe[0].value["Descrição"].tolist() == ["Mesa de outubro"]


def test_ceo_ve_aviso_sem_atalho(api_falsa):
    _com_atraso(api_falsa)
    at = abrir(CEO)
    assert "1 débito(s) em atraso" in at.warning[0].value
    assert not any(b.key == "resumo_ver_atrasados" for b in at.button)
