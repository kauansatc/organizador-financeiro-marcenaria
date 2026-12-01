"""Entrada da interface Streamlit (camada de Apresentação).

Execução: `make ui` (a API precisa estar rodando: `make api`), ou `make run` para as duas.
O servidor é `ui/servidor.py`, que acrescenta as rotas /entrar e /sair a este script.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # permite `from ui import ...`

import streamlit as st

from ui import cliente_api, componentes, formatos
from ui.cliente_api import ErroAPI
from ui.sessao_web import COOKIE

st.set_page_config(page_title="Organizador financeiro", page_icon=":material/carpenter:", layout="wide")
componentes.mostrar_avisos()

if "usuario" not in st.session_state:
    if st.session_state.pop("_sessao_expirada", False):
        componentes.pedir_novo_login("Sua sessão expirou. Entre novamente para continuar.")
    # Sessão vem do cookie gravado por /entrar (ui/sessao_web.py) e é validada na API
    # uma vez por sessão do navegador. Recarregar a página (F5) não perde o login.
    cookie = st.context.cookies.get(COOKIE)
    # só texto é token; no AppTest o contexto do cliente é simulado e devolve outro objeto
    token = st.session_state.get("token") or (cookie if isinstance(cookie, str) else None)
    usuario = None
    if token:
        try:
            usuario = cliente_api.ClienteAPI(token).eu()
        except ErroAPI as erro:
            if erro.status != 401:  # API fora do ar etc.: não é caso de novo login
                st.error(erro.mensagem)
                st.stop()
    if usuario is None:
        componentes.pedir_novo_login("Sua sessão expirou ou não foi iniciada.")
    st.session_state["token"] = token
    st.session_state["usuario"] = usuario

usuario = st.session_state["usuario"]

with st.sidebar:
    st.markdown(f"**{usuario['nome']}**")
    perfil = formatos.ROTULOS_PERFIL[usuario["perfil"]]
    if perfil != usuario["nome"]:  # evita "CEO / CEO"
        st.caption(perfil)
    if st.button("Sair", icon=":material/logout:", width="stretch"):
        componentes.ir_para("/sair")  # a rota encerra a sessão na API e apaga o cookie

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
