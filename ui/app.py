"""Entrada da interface Streamlit (camada de Apresentação).

Execução: `make ui` (a API precisa estar rodando: `make api`), ou `make run` para as duas.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # permite `from ui import ...`

import streamlit as st

from ui import cliente_api, componentes, formatos
from ui.cliente_api import ErroAPI

st.set_page_config(page_title="Organizador financeiro", page_icon=":material/carpenter:", layout="wide")
componentes.mostrar_avisos()

if "token" not in st.session_state:
    st.title(":material/carpenter: Organizador financeiro")
    st.caption("Marcenaria · acesso restrito")
    with st.form("login", border=True, width=420):
        login = st.text_input("Login", key="login_usuario")
        senha = st.text_input("Senha", type="password", key="login_senha")
        if st.form_submit_button("Entrar", type="primary", width="stretch"):
            try:
                resposta = cliente_api.ClienteAPI().login(login, senha)
            except ErroAPI as erro:
                st.error(erro.mensagem, icon=":material/error:")
            else:
                st.session_state["token"] = resposta["token"]
                st.session_state["usuario"] = resposta["usuario"]
                st.rerun()
    st.stop()

usuario = st.session_state["usuario"]

with st.sidebar:
    st.markdown(f"**{usuario['nome']}**")
    st.caption(formatos.ROTULOS_PERFIL[usuario["perfil"]])
    if st.button("Sair", icon=":material/logout:", width="stretch"):
        try:
            cliente_api.conectar().logout()
        except ErroAPI:
            pass  # sessão já inválida: basta limpar o estado local
        componentes.encerrar_sessao()
        st.rerun()

resumo = st.Page("paginas/resumo.py", title="Resumo mensal", icon=":material/monitoring:")
if usuario["perfil"] == "FINANCEIRO":
    paginas = [
        st.Page("paginas/lancamentos.py", title="Lançamentos", icon=":material/receipt_long:"),
        st.Page("paginas/clientes_debitos.py", title="Clientes e débitos", icon=":material/group:"),
        resumo,
    ]
else:  # CEO: só o resumo (Etapa 4 §5)
    paginas = [resumo]

st.navigation(paginas).run()
