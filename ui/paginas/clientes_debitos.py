"""Clientes e débitos a receber: cadastro, situação (recebido/pendente) e atrasos."""

from datetime import date
from decimal import Decimal

import streamlit as st

from ui import cliente_api, componentes, formatos

api = cliente_api.conectar()
componentes.confirmar_exclusao()
MESES = formatos.opcoes_de_mes(date.today())
MES_ATUAL = formatos.mes_iso(date.today())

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


st.title("Clientes e débitos")
visao = st.segmented_control(
    "Visão", ["Débitos a receber", "Clientes"], default="Débitos a receber", required=True, key="cd_visao",
    label_visibility="collapsed",
)

# --------------------------------------------------------------- débitos
if visao == "Débitos a receber":
    with st.container(horizontal=True, vertical_alignment="bottom"):
        mes = st.selectbox("Mês da previsão", MESES, index=MESES.index(MES_ATUAL), format_func=formatos.mes, key="deb_mes", width=200)
        filtro_cliente = st.selectbox(
            "Cliente", list(NOMES), index=None, format_func=NOMES.get, placeholder="Todos", key="deb_filtro_cliente", width=260
        )
        filtro_situacao = st.segmented_control(
            "Situação", ["PENDENTE", "RECEBIDO"], format_func=formatos.ROTULOS_SITUACAO.get, key="deb_filtro_situacao"
        )

    with st.expander("Novo débito a receber", icon=":material/add:"):
        if not clientes:
            st.info("Cadastre um cliente antes de registrar débitos (visão Clientes).", icon=":material/info:")
        else:
            with st.form("novo_debito"):
                dados = campos_do_debito("novo_debito")
                if st.form_submit_button("Salvar", type="primary"):
                    if componentes.chamar(api.criar_debito, dados, sucesso="Débito cadastrado."):
                        st.rerun()

    debitos = componentes.chamar(api.listar_debitos, mes, filtro_cliente, filtro_situacao) or []
    atrasados = [d for d in debitos if d["atrasado"]]
    if atrasados:
        total_atrasado = sum((Decimal(d["valor"]) for d in atrasados), Decimal("0"))
        st.warning(
            f"{len(atrasados)} débito(s) em atraso, somando {formatos.moeda(total_atrasado)}.",
            icon=":material/warning:",
        )

    if not debitos:
        st.info("Nenhum débito para o filtro selecionado.", icon=":material/info:")
    else:
        total = sum((Decimal(d["valor"]) for d in debitos), Decimal("0"))
        st.caption(f"{len(debitos)} débito(s) · total {formatos.moeda(total)}")
    for d in debitos:
        with st.container(border=True, horizontal=True, vertical_alignment="center"):
            st.markdown(f"**{d['descricao']}**", width="stretch")
            st.caption(f"{d['cliente_nome']} · previsão {formatos.data(d['previsao_pagamento'])}")
            st.markdown(f"**{formatos.moeda(d['valor'])}**")
            componentes.badge_situacao(d["status"], d["atrasado"])
            if d["status"] == "PENDENTE":
                if st.button("Marcar recebido", icon=":material/check:", key=f"receber_{d['id']}"):
                    if componentes.chamar(api.alterar_situacao, d["id"], "RECEBIDO", sucesso="Débito marcado como recebido."):
                        st.rerun()
            elif st.button("Marcar pendente", icon=":material/undo:", key=f"pendente_{d['id']}"):
                if componentes.chamar(api.alterar_situacao, d["id"], "PENDENTE", sucesso="Débito voltou para pendente."):
                    st.rerun()
            with st.popover("Editar", icon=":material/edit:", key=f"editar_debito_{d['id']}"):
                with st.form(f"form_editar_debito_{d['id']}"):
                    novos = campos_do_debito(f"editar_debito_{d['id']}", d)
                    if st.form_submit_button("Salvar alterações", type="primary"):
                        if componentes.chamar(api.editar_debito, d["id"], novos, sucesso="Débito atualizado."):
                            st.rerun()
            st.button(
                "Excluir",
                icon=":material/delete:",
                key=f"excluir_debito_{d['id']}",
                on_click=componentes.pedir_exclusao,
                args=(d["descricao"], api.excluir_debito, d["id"]),
            )

# -------------------------------------------------------------- clientes
else:
    with st.form("novo_cliente", border=True, clear_on_submit=True):
        with st.container(horizontal=True, vertical_alignment="bottom"):
            nome = st.text_input("Nome do cliente", max_chars=150, key="novo_cliente_nome")
            if st.form_submit_button("Adicionar", type="primary", icon=":material/person_add:"):
                if componentes.chamar(api.criar_cliente, nome, sucesso="Cliente cadastrado."):
                    st.rerun()

    if not clientes:
        st.info("Nenhum cliente cadastrado.", icon=":material/info:")
    for c in clientes:
        with st.container(border=True, horizontal=True, vertical_alignment="center"):
            st.markdown(f"**{c['nome']}**", width="stretch")
            with st.popover("Editar", icon=":material/edit:", key=f"editar_cliente_{c['id']}"):
                with st.form(f"form_editar_cliente_{c['id']}"):
                    novo_nome = st.text_input("Nome", value=c["nome"], max_chars=150, key=f"editar_cliente_{c['id']}_nome")
                    if st.form_submit_button("Salvar alterações", type="primary"):
                        if componentes.chamar(api.editar_cliente, c["id"], novo_nome, sucesso="Cliente atualizado."):
                            st.rerun()
            st.button(
                "Excluir",
                icon=":material/delete:",
                key=f"excluir_cliente_{c['id']}",
                help="Só é possível excluir clientes sem débitos cadastrados.",
                on_click=componentes.pedir_exclusao,
                args=(c["nome"], api.excluir_cliente, c["id"]),
            )
