"""Clientes e débitos a receber: cadastro, situação (recebido/pendente) e atrasos."""

from datetime import date
from decimal import Decimal

import streamlit as st

from ui import cliente_api, componentes, formatos

api = cliente_api.conectar()
OBRIGATORIOS_DEBITO = {
    "cliente_id": "Cliente",
    "descricao": "Descrição",
    "valor": "Valor (R$)",
    "previsao_pagamento": "Previsão de pagamento",
}
OBRIGATORIOS_CLIENTE = {"nome": "Nome do cliente"}
AVISO_EXCLUSAO_CLIENTE = "Clientes com débitos cadastrados não podem ser excluídos."

clientes = componentes.chamar(api.listar_clientes) or []
NOMES = {c["id"]: c["nome"] for c in clientes}


def campos_do_debito(prefixo: str, atual: dict | None = None) -> dict:
    """Campos do formulário de cadastro/edição de débito; devolve o corpo para a API."""
    atual = atual or {"cliente_id": None, "descricao": "", "valor": "", "previsao_pagamento": date.today().isoformat()}
    ids = list(NOMES)
    cliente_id = st.selectbox(
        "Cliente",
        ids,
        index=ids.index(atual["cliente_id"]) if atual["cliente_id"] in ids else None,
        format_func=NOMES.get,
        placeholder="Selecione",
        key=f"{prefixo}_cliente",
    )
    descricao = st.text_input("Descrição", value=atual["descricao"], max_chars=255, key=f"{prefixo}_descricao")
    valor = st.text_input(
        "Valor (R$)", value=str(atual["valor"]).replace(".", ","), placeholder="0,00", key=f"{prefixo}_valor"
    )
    previsao = st.date_input(
        "Previsão de pagamento",
        value=date.fromisoformat(atual["previsao_pagamento"]),
        format="DD/MM/YYYY",
        key=f"{prefixo}_previsao",
    )
    return {
        "cliente_id": cliente_id,
        "descricao": descricao,
        "valor": valor,
        "previsao_pagamento": previsao.isoformat() if previsao else None,
    }


# ------------------------------------------------ ações do diálogo do registro
def salvar_debito(d: dict, novos: dict) -> bool:
    return componentes.conferir_obrigatorios(novos, OBRIGATORIOS_DEBITO) and bool(
        componentes.chamar(api.editar_debito, d["id"], novos, sucesso="Débito atualizado.")
    )


def salvar_cliente(c: dict, novos: dict) -> bool:
    return componentes.conferir_obrigatorios(novos, OBRIGATORIOS_CLIENTE) and bool(
        componentes.chamar(api.editar_cliente, c["id"], novos["nome"], sucesso="Cliente atualizado.")
    )


def botao_situacao(d: dict) -> bool:
    """Ação extra dos débitos: alterna entre recebido e pendente. Devolve True se alterou."""
    if d["status"] == "PENDENTE":
        return st.button("Marcar recebido", icon=":material/check:", key="receber_debito") and bool(
            componentes.chamar(api.alterar_situacao, d["id"], "RECEBIDO", sucesso="Débito marcado como recebido.")
        )
    return st.button("Marcar pendente", icon=":material/undo:", key="pendente_debito") and bool(
        componentes.chamar(api.alterar_situacao, d["id"], "PENDENTE", sucesso="Débito voltou para pendente.")
    )


def ver_atrasados() -> None:
    st.session_state["deb_filtro_situacao"] = "ATRASADO"


def sair_de_atrasados() -> None:
    if st.session_state.get("deb_filtro_situacao") == "ATRASADO":
        st.session_state["deb_filtro_situacao"] = None


st.title("Clientes e débitos", anchor=False)
visao = st.segmented_control(
    "Visão", ["Débitos a receber", "Clientes"], default="Débitos a receber", required=True, key="cd_visao",
    label_visibility="collapsed",
)

# --------------------------------------------------------------- débitos
if visao == "Débitos a receber":
    # "Atrasado" lista os atrasos de todos os meses, então o mês deixa de valer
    so_atrasados = st.session_state.get("deb_filtro_situacao") == "ATRASADO"
    with st.container(horizontal=True, vertical_alignment="top"):
        mes = componentes.seletor_mes(
            "Mês da previsão",
            "deb_mes",
            ao_voltar=sair_de_atrasados,
            sempre_habilitado=so_atrasados,
            disabled=so_atrasados,
            help="Desabilitado com a situação Atrasado, que mostra todos os meses." if so_atrasados else None,
        )
        filtro_cliente = st.selectbox(
            "Cliente", list(NOMES), index=None, format_func=NOMES.get, placeholder="Todos", key="deb_filtro_cliente", width=260
        )
        filtro_situacao = st.segmented_control(
            "Situação", list(formatos.ROTULOS_SITUACAO), format_func=formatos.ROTULOS_SITUACAO.get, key="deb_filtro_situacao"
        )

    # Aviso geral: atrasos de qualquer mês, independente dos filtros
    todos_atrasados = componentes.chamar(api.listar_atrasados) or []
    if todos_atrasados:
        total_atrasado = sum((Decimal(d["valor"]) for d in todos_atrasados), Decimal("0"))
        st.warning(
            f"{len(todos_atrasados)} débito(s) em atraso, somando {formatos.moeda(total_atrasado)} (todos os meses)."
        )
        if not so_atrasados:  # st.warning não aceita filhos: o atalho fica logo abaixo (V6)
            st.button("Ver atrasados", key="ver_atrasados", on_click=ver_atrasados)

    with st.expander("Novo débito a receber"):
        if not clientes:
            st.info("Cadastre um cliente antes de registrar débitos (visão Clientes).")
        else:
            with st.form("novo_debito"):
                dados = campos_do_debito("novo_debito")
                if st.form_submit_button("Salvar", type="primary"):
                    if componentes.conferir_obrigatorios(dados, OBRIGATORIOS_DEBITO) and componentes.chamar(
                        api.criar_debito, dados, sucesso="Débito cadastrado."
                    ):
                        st.rerun()

    if so_atrasados:
        debitos = componentes.chamar(api.listar_atrasados, filtro_cliente) or []
    else:
        debitos = componentes.chamar(api.listar_debitos, mes, filtro_cliente, filtro_situacao) or []

    total = sum((Decimal(d["valor"]) for d in debitos), Decimal("0"))
    componentes.tabela_registros(
        "debito",
        debitos,
        lambda d: {
            "Descrição": d["descricao"],
            "Cliente": d["cliente_nome"],
            "Previsão": formatos.data(d["previsao_pagamento"]),
            "Valor": d["valor"],
            "Situação": componentes.situacao_exibida(d["status"], d["atrasado"]),
        },
        nome="Débito a receber",
        titulo=lambda d: d["descricao"],
        formulario=lambda d: campos_do_debito(f"editar_debito_{d['id']}", d),
        salvar=salvar_debito,
        excluir=api.excluir_debito,
        acoes_extra=botao_situacao,
        total=f"Total {formatos.moeda(total)}",
        vazio="Nenhum débito para o filtro selecionado.",
    )

# -------------------------------------------------------------- clientes
else:
    with st.form("novo_cliente", border=True, clear_on_submit=True):
        with st.container(horizontal=True, vertical_alignment="bottom"):
            nome = st.text_input("Nome do cliente", max_chars=150, key="novo_cliente_nome")
            if st.form_submit_button("Adicionar", type="primary"):
                if componentes.conferir_obrigatorios({"nome": nome}, OBRIGATORIOS_CLIENTE) and componentes.chamar(
                    api.criar_cliente, nome, sucesso="Cliente cadastrado."
                ):
                    st.rerun()

    componentes.tabela_registros(
        "cliente",
        clientes,
        lambda c: {"Nome": c["nome"]},
        nome="Cliente",
        titulo=lambda c: c["nome"],
        formulario=lambda c: {
            "nome": st.text_input("Nome do cliente", value=c["nome"], max_chars=150, key=f"editar_cliente_{c['id']}_nome")
        },
        salvar=salvar_cliente,
        excluir=api.excluir_cliente,
        aviso_exclusao=AVISO_EXCLUSAO_CLIENTE,
        vazio="Nenhum cliente cadastrado.",
    )
