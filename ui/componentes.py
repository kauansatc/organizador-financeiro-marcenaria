"""Componentes de UI reutilizados por todas as páginas (design D16)."""

from collections.abc import Callable
from decimal import Decimal

import streamlit as st

from ui import formatos
from ui.cliente_api import ErroAPI

_EXCLUSAO = "_exclusao_pendente"
_AVISO = "_aviso"


# ---------------------------------------------------------------- avisos
def avisar(texto: str, tipo: str = "sucesso") -> None:
    """Guarda um aviso para exibir na próxima execução (útil dentro de callbacks)."""
    st.session_state[_AVISO] = (tipo, texto)


def mostrar_avisos() -> None:
    aviso = st.session_state.pop(_AVISO, None)
    if aviso is None:
        return
    tipo, texto = aviso
    if tipo == "sucesso":
        st.toast(texto, icon=":material/check_circle:")
    else:
        st.error(texto)


# ------------------------------------------------------- sessão e erros
def encerrar_sessao() -> None:
    for chave in ("token", "usuario"):
        st.session_state.pop(chave, None)


def chamar(funcao: Callable, *args, sucesso: str | None = None):
    """Executa uma chamada à API mostrando o erro em pt-BR.

    Sessão expirada (401) volta para o login. Devolve None em caso de erro.
    """
    try:
        resultado = funcao(*args)
    except ErroAPI as erro:
        if erro.status == 401:
            encerrar_sessao()
            avisar(erro.mensagem, "erro")
            st.rerun()
        st.error(erro.mensagem, icon=":material/error:")
        return None
    if sucesso:
        avisar(sucesso)
    return resultado


# ---------------------------------------------------- confirmação (DEF-03)
def pedir_exclusao(descricao: str, acao: Callable[..., None], *args) -> None:
    """Callback do botão "Excluir": só registra o pedido; nada é apagado ainda."""
    st.session_state[_EXCLUSAO] = (descricao, acao, args)


def _cancelar() -> None:
    st.session_state.pop(_EXCLUSAO, None)


def _confirmar() -> None:
    descricao, acao, args = st.session_state.pop(_EXCLUSAO)
    try:
        acao(*args)
    except Exception as erro:  # mensagem da API em pt-BR
        avisar(str(erro), "erro")
    else:
        avisar(f"Excluído: {descricao}.")


@st.dialog("Confirmar exclusão", on_dismiss=_cancelar)
def _dialogo_exclusao(descricao: str) -> None:
    st.write(f"Excluir **{descricao}**? Esta ação não pode ser desfeita.")
    with st.container(horizontal=True, horizontal_alignment="right"):
        cancelar = st.button("Cancelar", key="exclusao_cancelar")
        confirmar = st.button("Excluir", key="exclusao_confirmar", type="primary", icon=":material/delete:")
    # st.rerun() reexecuta o app inteiro (não só o diálogo): fecha o diálogo e
    # atualiza a lista e os totais da página.
    if cancelar:
        _cancelar()
        st.rerun()
    if confirmar:
        _confirmar()
        st.rerun()


def confirmar_exclusao() -> None:
    """Abre o diálogo se houver exclusão pendente. Chamar uma vez por página."""
    pendente = st.session_state.get(_EXCLUSAO)
    if pendente is not None:
        _dialogo_exclusao(pendente[0])


# ---------------------------------------------------------------- badges
_CORES_SITUACAO = {"RECEBIDO": "green", "PENDENTE": "gray", "ATRASADO": "red"}
_ICONES_SITUACAO = {
    "RECEBIDO": ":material/check_circle:",
    "PENDENTE": ":material/schedule:",
    "ATRASADO": ":material/warning:",
}


def situacao_exibida(status: str, atrasado: bool) -> str:
    return "ATRASADO" if atrasado else status


def badge_situacao(status: str, atrasado: bool = False) -> None:
    chave = situacao_exibida(status, atrasado)
    st.badge(
        formatos.ROTULOS_SITUACAO[chave],
        icon=_ICONES_SITUACAO[chave],
        color=_CORES_SITUACAO[chave],
    )


# ---------------------------------------------------------- métrica lucro
def metrica_lucro(lucro: Decimal | str, formula: str) -> None:
    valor = Decimal(str(lucro))
    with st.container(border=True):
        st.metric("Lucro esperado", formatos.moeda(valor))
        if valor < 0:
            st.badge("Risco de caixa", icon=":material/warning:", color="red")
        st.caption(f"Fórmula provisória, pendente de validação: {formula}")
