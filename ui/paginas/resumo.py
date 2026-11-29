"""Resumo mensal: totais por categoria, recebimentos e lucro esperado (RF08, RF09)."""

from datetime import date
from decimal import Decimal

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
componentes.metrica_lucro(
    r["lucro_esperado"],
    r["formula_lucro"],
    None if r_anterior is None else r_anterior["lucro_esperado"],
    anterior,
)

st.subheader("Recebimentos previstos", anchor=False)
with st.grid(4, gap="small"):
    st.metric("Previsto no mês", formatos.moeda(r["total_recebimentos_previstos"]), border=True, height="stretch")
    st.metric("Recebido", formatos.moeda(r["total_recebido"]), border=True, height="stretch")
    st.metric("Pendente", formatos.moeda(r["total_pendente"]), border=True, height="stretch")
    st.metric(
        "Atrasado",
        formatos.moeda(r["total_atrasado"]),
        help="Débitos pendentes com previsão de pagamento anterior a hoje.",
        border=True,
        height="stretch",
    )
if r["quantidade_atrasados"]:
    st.warning(
        f"{r['quantidade_atrasados']} débito(s) em atraso neste mês, somando {formatos.moeda(r['total_atrasado'])}.",
        icon=":material/warning:",
    )

st.subheader("Despesas", anchor=False)
with st.grid(4, gap="small"):
    st.metric("Custos fixos", formatos.moeda(r["total_custos_fixos"]), border=True, height="stretch")
    st.metric("Custos variáveis", formatos.moeda(r["total_custos_variaveis"]), border=True, height="stretch")
    st.metric("Despesas variadas", formatos.moeda(r["total_despesas_variadas"]), border=True, height="stretch")
    st.metric("Total de despesas", formatos.moeda(despesas), border=True, height="stretch")
