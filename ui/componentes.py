"""Componentes de UI reutilizados por todas as páginas (design D16)."""

from collections.abc import Callable
from decimal import Decimal

import json

import streamlit as st

from ui import formatos
from ui.cliente_api import ErroAPI

_EXCLUSAO = "_exclusao_pendente"
_EDICAO = "_edicao_pendente"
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


def ir_para(url: str) -> None:
    """Navega a aba atual para `url` (rotas HTTP como /sair) e interrompe a página.

    `st.link_button` abriria uma aba nova; um script curto troca a página na mesma aba.
    """
    st.html(f"<script>window.location.href = {json.dumps(url)};</script>", unsafe_allow_javascript=True)
    st.stop()


def pedir_novo_login(mensagem: str) -> None:
    """Sem sessão válida: avisa e oferece voltar à página de entrada. Interrompe a página."""
    st.title(":material/carpenter: Organizador financeiro", anchor=False)
    st.warning(mensagem, icon=":material/lock_clock:")
    if st.button("Entrar novamente", type="primary", icon=":material/login:"):
        ir_para("/sair")  # /sair apaga o cookie antigo e leva a /entrar
    st.stop()


def chamar(funcao: Callable, *args, sucesso: str | None = None):
    """Executa uma chamada à API mostrando o erro em pt-BR.

    Sessão expirada (401) interrompe a página e oferece novo login. Devolve None em caso de erro.
    """
    try:
        resultado = funcao(*args)
    except ErroAPI as erro:
        if erro.status == 401:
            encerrar_sessao()
            pedir_novo_login("Sua sessão expirou. Entre novamente para continuar.")
        st.error(erro.mensagem, icon=":material/error:")
        return None
    if sucesso:
        avisar(sucesso)
    return resultado


# ---------------------------------------------------- confirmação (DEF-03)
def pedir_exclusao(descricao: str, acao: Callable[..., None], *args, aviso: str | None = None) -> None:
    """Registra o pedido de exclusão; nada é apagado até o usuário confirmar no diálogo."""
    st.session_state[_EXCLUSAO] = (descricao, acao, args, aviso)


def _cancelar() -> None:
    st.session_state.pop(_EXCLUSAO, None)


def _confirmar() -> None:
    descricao, acao, args, _ = st.session_state.pop(_EXCLUSAO)
    try:
        acao(*args)
    except Exception as erro:  # mensagem da API em pt-BR
        avisar(str(erro), "erro")
    else:
        avisar(f"Excluído: {descricao}.")


@st.dialog("Confirmar exclusão", on_dismiss=_cancelar)
def _dialogo_exclusao(descricao: str, aviso: str | None) -> None:
    st.write(f"Excluir **{descricao}**? Esta ação não pode ser desfeita.")
    if aviso:
        st.info(aviso, icon=":material/info:")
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
        _dialogo_exclusao(pendente[0], pendente[3])


# -------------------------------------------------------- edição (U5)
def pedir_edicao(registro: dict) -> None:
    """Guarda o registro a editar; a página abre o diálogo dela na próxima execução."""
    st.session_state[_EDICAO] = registro
    st.rerun()


def edicao_pendente() -> dict | None:
    return st.session_state.get(_EDICAO)


def encerrar_edicao() -> None:
    """Usar como `on_dismiss` do diálogo de edição e depois de salvar."""
    st.session_state.pop(_EDICAO, None)


# ------------------------------------------------- linha de registro (U4)
_ACOES = {"Editar": ":material/edit: Editar", "Excluir": ":material/delete: Excluir"}


def linha_registro(
    chave: str,
    titulo: str,
    detalhe: str | None,
    excluir: tuple,
    *,
    valor: Decimal | str | None = None,
    situacao: tuple[str, bool] | None = None,
    acao_principal: Callable[[], None] | None = None,
    aviso_exclusao: str | None = None,
) -> bool:
    """Uma linha de lista: informações à esquerda e ações à direita, numa só faixa.

    `excluir` é `(funcao_da_api, *argumentos)`; a exclusão passa pelo diálogo do DEF-03.
    Devolve True quando o usuário escolhe "Editar" no menu "Mais ações".
    """
    with st.container(border=True, horizontal=True, vertical_alignment="center", key=f"linha_{chave}"):
        with st.container(width="stretch", gap=None):
            st.markdown(f"**{titulo}**")
            if detalhe:
                st.caption(detalhe)
        if valor is not None:
            st.markdown(f"**{formatos.moeda(valor)}**", width="content")
        if situacao is not None:
            badge_situacao(*situacao)
        if acao_principal is not None:
            acao_principal()
        escolha = st.menu_button(
            "Mais ações",
            list(_ACOES),
            format_func=_ACOES.get,
            icon=":material/more_vert:",
            key=f"menu_{chave}",
        )
    if escolha == "Excluir":
        pedir_exclusao(titulo, *excluir, aviso=aviso_exclusao)
        st.rerun()
    return escolha == "Editar"


# ----------------------------------------------- campos obrigatórios (U6)
def faltando(dados: dict, rotulos: dict[str, str]) -> list[str]:
    """Rótulos dos campos obrigatórios vazios, na ordem de `rotulos`."""
    return [rotulo for campo, rotulo in rotulos.items() if dados.get(campo) is None or str(dados[campo]).strip() == ""]


def conferir_obrigatorios(dados: dict, rotulos: dict[str, str]) -> bool:
    """Mostra todos os campos obrigatórios vazios de uma vez. Devolve True se não falta nada.

    Só confere presença; as regras de negócio (valor >= 0, formato...) continuam na API.
    """
    vazios = faltando(dados, rotulos)
    if vazios:
        st.error(f"Preencha: {', '.join(vazios)}.", icon=":material/error:")
    return not vazios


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
def metrica_lucro(
    lucro: Decimal | str, formula: str, lucro_anterior: Decimal | str | None = None, mes_anterior: str | None = None
) -> None:
    """Lucro esperado com variação contra o mês anterior e selo de situação (U7).

    A variação usa seta e sinal do `st.metric`, então a cor nunca é o único sinal.
    """
    valor = Decimal(str(lucro))
    variacao = None if lucro_anterior is None else valor - Decimal(str(lucro_anterior))
    with st.container(border=True):
        st.metric(
            "Lucro esperado",
            formatos.moeda(valor),
            delta=None if variacao is None else formatos.moeda_com_sinal(variacao),
            delta_color="normal",
            help=None if mes_anterior is None else f"Variação em relação a {formatos.mes(mes_anterior)}.",
        )
        if valor > 0:
            st.badge("Lucro positivo", icon=":material/trending_up:", color="green")
        elif valor < 0:
            st.badge("Risco de caixa", icon=":material/warning:", color="red")
        st.caption(f"Fórmula provisória, pendente de validação: {formula}")
