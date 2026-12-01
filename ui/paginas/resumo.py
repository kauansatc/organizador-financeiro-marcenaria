"""Resumo mensal: totais por categoria, recebimentos e lucro esperado (RF08, RF09)."""

from decimal import Decimal

import pandas as pd
import streamlit as st

from ui import cliente_api, componentes, formatos

api = cliente_api.conectar()

st.title("Resumo mensal", anchor=False)
mes = componentes.seletor_mes("Mês", "resumo_mes")

r = componentes.chamar(api.resumo, mes)
if r is None:
    st.stop()

despesas = sum(
    (Decimal(r[k]) for k in ("total_custos_fixos", "total_custos_variaveis", "total_despesas_variadas")), Decimal("0")
)

anterior = formatos.mes_anterior(mes)
r_anterior = componentes.chamar(api.resumo, anterior)  # mesma fórmula, calculada pela API

# Três indicadores principais (design V5); o detalhamento fica na tabela abaixo
with st.grid(3, gap="small"):  # larguras iguais
    componentes.metrica_lucro(
        r["lucro_esperado"],
        None if r_anterior is None else r_anterior["lucro_esperado"],
        anterior,
    )
    st.metric(
        "Recebimentos previstos",
        formatos.moeda(r["total_recebimentos_previstos"]),
        help="Todos os débitos com previsão no mês, recebidos ou não.",
        border=True,
        height="stretch",
    )
    st.metric("Total de despesas", formatos.moeda(despesas), border=True, height="stretch")
st.caption(f"Lucro esperado = {r['formula_lucro']}. Fórmula aprovada pelo Financeiro e pelo CEO.")  # RN02

if r["quantidade_atrasados"]:
    st.warning(
        f"{r['quantidade_atrasados']} débito(s) em atraso neste mês, somando {formatos.moeda(r['total_atrasado'])}.",
    )
    # Atalho só para o Financeiro: o CEO não tem a página de débitos (V6)
    if st.session_state["usuario"]["perfil"] == "FINANCEIRO" and st.button("Ver atrasados", key="resumo_ver_atrasados"):
        st.session_state["deb_filtro_situacao"] = "ATRASADO"
        st.switch_page("paginas/clientes_debitos.py")

st.subheader("Detalhamento", anchor=False)
DETALHE = {
    "Custos fixos": "total_custos_fixos",
    "Custos variáveis": "total_custos_variaveis",
    "Despesas variadas": "total_despesas_variadas",
    "Recebido": "total_recebido",
    "Pendente": "total_pendente",
    "Atrasado": "total_atrasado",
}
detalhe = pd.DataFrame(
    {"Item": list(DETALHE), "Valor": [float(Decimal(r[k])) for k in DETALHE.values()]}  # float só para exibir
)
st.dataframe(
    detalhe.style.format(formatos.moeda, subset=["Valor"]),
    hide_index=True,
    width=480,
    column_config={"Valor": st.column_config.NumberColumn(alignment="right")},
    alt="Detalhamento do resumo mensal",
)
