"""Lançamentos de despesa: custos fixos, custos variáveis e despesas variadas."""

from datetime import date
from decimal import Decimal

import streamlit as st

from ui import cliente_api, componentes, formatos
from ui.formatos import ROTULOS_CATEGORIA

api = cliente_api.conectar()
componentes.confirmar_exclusao()
CATEGORIAS = list(ROTULOS_CATEGORIA)
MESES = formatos.opcoes_de_mes(date.today())
MES_ATUAL = formatos.mes_iso(date.today())


def campos_do_lancamento(prefixo: str, atual: dict | None = None) -> dict:
    """Campos do formulário de cadastro/edição; devolve o corpo para a API."""
    atual = atual or {"categoria": None, "descricao": "", "valor": "", "mes_referencia": MES_ATUAL}
    categoria = st.selectbox(
        "Categoria",
        CATEGORIAS,
        index=None if atual["categoria"] is None else CATEGORIAS.index(atual["categoria"]),
        format_func=ROTULOS_CATEGORIA.get,
        placeholder="Selecione",
        key=f"{prefixo}_categoria",
    )
    descricao = st.text_input("Descrição", value=atual["descricao"], max_chars=255, key=f"{prefixo}_descricao")
    valor = st.text_input(
        "Valor (R$)", value=str(atual["valor"]).replace(".", ","), placeholder="0,00", key=f"{prefixo}_valor"
    )
    mes = st.selectbox(
        "Mês de referência",
        MESES,
        index=MESES.index(atual["mes_referencia"]) if atual["mes_referencia"] in MESES else None,
        format_func=formatos.mes,
        key=f"{prefixo}_mes",
    )
    return {"categoria": categoria, "descricao": descricao, "valor": valor, "mes_referencia": mes}


st.title("Lançamentos")

with st.container(horizontal=True, vertical_alignment="bottom"):
    mes = st.selectbox("Mês", MESES, index=MESES.index(MES_ATUAL), format_func=formatos.mes, key="lanc_mes", width=200)
    categoria = st.segmented_control(
        "Categoria", CATEGORIAS, format_func=ROTULOS_CATEGORIA.get, key="lanc_filtro_categoria"
    )

with st.expander("Novo lançamento", icon=":material/add:"):
    with st.form("novo_lancamento"):
        dados = campos_do_lancamento("novo")
        if st.form_submit_button("Salvar", type="primary"):
            if componentes.chamar(api.criar_lancamento, dados, sucesso="Lançamento cadastrado."):
                st.rerun()

lancamentos = componentes.chamar(api.listar_lancamentos, mes, categoria) or []

if not lancamentos:
    st.info("Nenhum lançamento para o filtro selecionado.", icon=":material/info:")
else:
    total = sum((Decimal(l["valor"]) for l in lancamentos), Decimal("0"))
    st.caption(f"{len(lancamentos)} lançamento(s) · total {formatos.moeda(total)}")
    for l in lancamentos:
        with st.container(border=True, horizontal=True, vertical_alignment="center"):
            st.markdown(f"**{l['descricao']}**", width="stretch")
            st.caption(f"{ROTULOS_CATEGORIA[l['categoria']]} · {formatos.mes(l['mes_referencia'])}")
            st.markdown(f"**{formatos.moeda(l['valor'])}**")
            with st.popover("Editar", icon=":material/edit:", key=f"editar_{l['id']}"):
                with st.form(f"form_editar_{l['id']}"):
                    novos = campos_do_lancamento(f"editar_{l['id']}", l)
                    if st.form_submit_button("Salvar alterações", type="primary"):
                        if componentes.chamar(api.editar_lancamento, l["id"], novos, sucesso="Lançamento atualizado."):
                            st.rerun()
            st.button(
                "Excluir",
                icon=":material/delete:",
                key=f"excluir_{l['id']}",
                on_click=componentes.pedir_exclusao,
                args=(l["descricao"], api.excluir_lancamento, l["id"]),
            )
