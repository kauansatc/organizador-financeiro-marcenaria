"""Resumo mensal: totais por categoria, recebimentos e lucro esperado (RF08, RF09)."""

from datetime import date
from decimal import Decimal

import pandas as pd
import streamlit as st

from ui import cliente_api, componentes, formatos

api = cliente_api.conectar()
MESES = formatos.opcoes_de_mes(date.today())
MES_ATUAL = formatos.mes_iso(date.today())

st.title("Resumo mensal", anchor=False)
mes = st.selectbox("Mês", MESES, index=MESES.index(MES_ATUAL), format_func=formatos.mes, key="resumo_mes", width=200)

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
st.caption(f"Lucro esperado = {r['formula_lucro']}. Fórmula provisória, pendente de validação.")  # RN02

if r["quantidade_atrasados"]:
    st.warning(
        f"{r['quantidade_atrasados']} débito(s) em atraso neste mês, somando {formatos.moeda(r['total_atrasado'])}.",
    )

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
