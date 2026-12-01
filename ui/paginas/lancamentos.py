"""Lançamentos de despesa: custos fixos, custos variáveis e despesas variadas."""

from datetime import date
from decimal import Decimal

import streamlit as st

from ui import cliente_api, componentes, formatos
from ui.formatos import ROTULOS_CATEGORIA

api = cliente_api.conectar()
componentes.confirmar_exclusao("lancamentos")
CATEGORIAS = list(ROTULOS_CATEGORIA)
OBRIGATORIOS = {
    "categoria": "Categoria",
    "descricao": "Descrição",
    "valor": "Valor (R$)",
    "mes_referencia": "Mês de referência",
}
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


@st.dialog("Editar lançamento", on_dismiss=componentes.encerrar_edicao)
def dialogo_editar(l: dict) -> None:
    with st.form(f"form_editar_{l['id']}", border=False):
        novos = campos_do_lancamento(f"editar_{l['id']}", l)
        if st.form_submit_button("Salvar alterações", type="primary"):
            if componentes.conferir_obrigatorios(novos, OBRIGATORIOS) and componentes.chamar(
                api.editar_lancamento, l["id"], novos, sucesso="Lançamento atualizado.", em_dialogo=True
            ):
                componentes.encerrar_edicao()
                componentes.limpar_selecoes()
                st.rerun()


if (editando := componentes.edicao_pendente("lancamento")) is not None:
    dialogo_editar(editando)

st.title("Lançamentos", anchor=False)

with st.container(horizontal=True, vertical_alignment="top"):
    mes = componentes.seletor_mes("Mês", "lanc_mes")
    categoria = st.segmented_control(
        "Categoria", CATEGORIAS, format_func=ROTULOS_CATEGORIA.get, key="lanc_filtro_categoria"
    )

with st.expander("Novo lançamento"):
    with st.form("novo_lancamento"):
        dados = campos_do_lancamento("novo")
        if st.form_submit_button("Salvar", type="primary"):
            if componentes.conferir_obrigatorios(dados, OBRIGATORIOS) and componentes.chamar(
                api.criar_lancamento, dados, sucesso="Lançamento cadastrado."
            ):
                st.rerun()

lancamentos = componentes.chamar(api.listar_lancamentos, mes, categoria) or []
total = sum((Decimal(l["valor"]) for l in lancamentos), Decimal("0"))
editar = componentes.tabela_registros(
    "lanc",
    lancamentos,
    lambda l: {"Descrição": l["descricao"], "Categoria": ROTULOS_CATEGORIA[l["categoria"]], "Valor": l["valor"]},
    titulo=lambda l: l["descricao"],
    excluir=api.excluir_lancamento,
    escopo="lancamentos",
    plural="lançamentos",
    total=f"Total {formatos.moeda(total)}",
    vazio="Nenhum lançamento para o filtro selecionado.",
)
if editar is not None:
    componentes.pedir_edicao({**editar, "_tipo": "lancamento"})
