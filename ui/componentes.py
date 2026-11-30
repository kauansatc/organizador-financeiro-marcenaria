"""Componentes de UI reutilizados por todas as páginas (design D16)."""

from collections.abc import Callable
from datetime import date
from decimal import Decimal

import json

import pandas as pd
import streamlit as st

from ui import formatos
from ui.cliente_api import ErroAPI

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
        st.toast(texto)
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
    st.title("Organizador financeiro", anchor=False)
    st.warning(mensagem)
    if st.button("Entrar novamente", type="primary"):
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
        st.error(erro.mensagem)
        return None
    if sucesso:
        avisar(sucesso)
    return resultado


# ------------------------------------------- tabela de registros (V1, V2)
_VERSAO_TABELAS = "_versao_tabelas"
_CONFIRMANDO = "_exclusao_pendente"  # etapa de confirmação do diálogo (DEF-03)


def chave_tabela(chave: str) -> str:
    """Chave do `st.dataframe` de uma lista. Muda ao fechar o registro para limpar a seleção."""
    return f"tabela_{chave}_{st.session_state.get(_VERSAO_TABELAS, 0)}"


def fechar_registro() -> None:
    """Fecha o diálogo do registro: sai da confirmação e desmarca a linha (troca a chave da tabela)."""
    st.session_state.pop(_CONFIRMANDO, None)
    st.session_state[_VERSAO_TABELAS] = st.session_state.get(_VERSAO_TABELAS, 0) + 1


def _cor_situacao(texto: str) -> str:
    """Cor só na coluna Situação; o texto já diz a situação (a cor nunca é o único sinal)."""
    cor = {"Recebido": st.get_option("theme.greenColor"), "Atrasado": st.get_option("theme.redColor")}.get(texto)
    return f"color: {cor}; font-weight: 600" if cor else ""


def _confirmacao(registro: dict, descricao: str, excluir: Callable[[int], None], aviso: str | None) -> None:
    """Segunda etapa do diálogo: nada é excluído até o usuário confirmar (DEF-03)."""
    st.write(f"Excluir **{descricao}**? Esta ação não pode ser desfeita.")
    if aviso:
        st.info(aviso)
    with st.container(horizontal=True, horizontal_alignment="right"):
        cancelar = st.button("Cancelar", key="exclusao_cancelar")
        confirmar = st.button("Excluir", key="exclusao_confirmar", type="primary")
    if cancelar:  # volta ao formulário: a linha continua selecionada e o diálogo reabre
        st.session_state.pop(_CONFIRMANDO, None)
        st.rerun()
    if confirmar:
        try:
            excluir(registro["id"])
        except ErroAPI as erro:  # mensagem da API em pt-BR
            avisar(erro.mensagem, "erro")
        else:
            avisar(f"Excluído: {descricao}.")
        fechar_registro()
        st.rerun()  # reexecuta o app inteiro: fecha o diálogo e atualiza lista e totais


def _registro(
    chave: str,
    registro: dict,
    titulo: Callable[[dict], str],
    formulario: Callable[[dict], dict],
    salvar: Callable[[dict, dict], bool],
    excluir: Callable[[int], None],
    acoes_extra: Callable[[dict], bool] | None,
    aviso_exclusao: str | None,
) -> None:
    """Corpo do diálogo aberto ao clicar na linha: formulário, Excluir e ações extras."""
    if st.session_state.get(_CONFIRMANDO) == (chave, registro["id"]):
        _confirmacao(registro, titulo(registro), excluir, aviso_exclusao)
        return
    with st.form(f"form_{chave}_{registro['id']}", border=False):
        dados = formulario(registro)
        salvou = st.form_submit_button("Salvar alterações", type="primary") and salvar(registro, dados)
    if salvou:
        fechar_registro()
        st.rerun()
    with st.container(horizontal=True):
        if acoes_extra is not None and acoes_extra(registro):
            fechar_registro()
            st.rerun()
        if st.button("Excluir", icon=":material/delete:", key=f"excluir_{chave}"):
            st.session_state[_CONFIRMANDO] = (chave, registro["id"])
            st.rerun()


def tabela_registros(
    chave: str,
    registros: list[dict],
    linha: Callable[[dict], dict],
    *,
    nome: str,
    titulo: Callable[[dict], str],
    formulario: Callable[[dict], dict],
    salvar: Callable[[dict, dict], bool],
    excluir: Callable[[int], None],
    acoes_extra: Callable[[dict], bool] | None = None,
    aviso_exclusao: str | None = None,
    total: str | None = None,
    vazio: str = "Nenhum registro.",
) -> None:
    """Lista em tabela; clicar numa linha abre o registro num diálogo (V1).

    - `linha(registro)` devolve as colunas exibidas, na ordem. A coluna "Valor" vai como
      número (ordena certo) e aparece em R$ pt-BR pelo Styler (V2).
    - `formulario(registro)` desenha os campos de edição e devolve os dados digitados;
      `salvar(registro, dados)` grava e devolve True se deu certo.
    - `acoes_extra(registro)` desenha botões extras e devolve True se agiu (fecha o diálogo).
    - Excluir pede confirmação no próprio diálogo e chama `excluir(registro["id"])` (DEF-03).
    """
    if not registros:
        st.markdown(vazio)
        return

    tabela = pd.DataFrame([linha(r) for r in registros])
    if "Valor" in tabela:
        # Decimal -> float só para exibir e ordenar; somas e totais continuam em Decimal (DEF-02)
        tabela["Valor"] = [float(Decimal(str(v))) for v in tabela["Valor"]]
    estilo = tabela.style
    if "Valor" in tabela:
        estilo = estilo.format(formatos.moeda, subset=["Valor"])
    if "Situação" in tabela:
        estilo = estilo.map(_cor_situacao, subset=["Situação"])
    evento = st.dataframe(
        estilo,
        key=chave_tabela(chave),
        on_select="rerun",
        selection_mode="single-row",
        hide_index=True,
        column_config={"Valor": st.column_config.NumberColumn(alignment="right")},
    )
    if total:  # rodapé, como numa planilha
        st.markdown(total, text_alignment="right")
    linhas = evento.selection.rows  # posição nos dados originais, mesmo com a tabela ordenada
    if linhas and linhas[0] < len(registros):
        dialogo = st.dialog(nome, on_dismiss=fechar_registro)(_registro)
        dialogo(chave, registros[linhas[0]], titulo, formulario, salvar, excluir, acoes_extra, aviso_exclusao)


# ------------------------------------------------- mês com atalho (V6)
def seletor_mes(
    rotulo: str, chave: str, *, ao_voltar: Callable[[], None] | None = None, sempre_habilitado: bool = False, **opcoes
) -> str:
    """Seletor de mês com o botão "Mês atual" ao lado; devolve o mês escolhido (AAAA-MM).

    O botão fica desabilitado no mês corrente, salvo com `sempre_habilitado` (por exemplo,
    quando `ao_voltar` ainda tem o que desfazer, como o filtro Atrasado dos débitos).
    """
    hoje = date.today()
    meses, atual = formatos.opcoes_de_mes(hoje), formatos.mes_iso(hoje)

    def voltar() -> None:  # callback: roda antes do redesenho, então o seletor já aparece no mês certo
        st.session_state[chave] = atual
        if ao_voltar is not None:
            ao_voltar()

    with st.container(horizontal=True, vertical_alignment="bottom", gap="small", width="content"):
        mes = st.selectbox(
            rotulo, meses, index=meses.index(atual), format_func=formatos.mes, key=chave, width=200, **opcoes
        )
        st.button(
            "Mês atual", key=f"{chave}_atual", on_click=voltar, disabled=mes == atual and not sempre_habilitado
        )
    return mes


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
        st.error(f"Preencha: {', '.join(vazios)}.")
    return not vazios


# --------------------------------------------------------------- situação
def situacao_exibida(status: str, atrasado: bool) -> str:
    """Texto da coluna Situação: "Pendente", "Recebido" ou "Atrasado"."""
    return formatos.ROTULOS_SITUACAO["ATRASADO" if atrasado else status]


# ---------------------------------------------------------- métrica lucro
def metrica_lucro(
    lucro: Decimal | str, lucro_anterior: Decimal | str | None = None, mes_anterior: str | None = None
) -> None:
    """Lucro esperado com variação contra o mês anterior e selo de situação (U7).

    A variação usa seta e sinal do `st.metric`, então a cor nunca é o único sinal.
    """
    valor = Decimal(str(lucro))
    variacao = None if lucro_anterior is None else valor - Decimal(str(lucro_anterior))
    with st.container(border=True, height="stretch"):
        st.metric(
            "Lucro esperado",
            formatos.moeda(valor),
            delta=None if variacao is None else formatos.moeda_com_sinal(variacao),
            delta_color="normal",
            help=None if mes_anterior is None else f"Variação em relação a {formatos.mes(mes_anterior)}.",
        )
        if valor > 0:
            st.badge("Lucro positivo", color="green")
        elif valor < 0:
            st.badge("Risco de caixa", color="red")
