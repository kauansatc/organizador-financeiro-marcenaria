"""Componentes de UI reutilizados por todas as páginas (design D16)."""

from collections.abc import Callable
from datetime import date
from decimal import Decimal

import json

import pandas as pd
import streamlit as st

from ui import formatos
from ui.cliente_api import ErroAPI

_EXCLUSAO = "_exclusao_pendente"
_EDICAO = "_edicao_pendente"
_AVISO = "_aviso"
_SESSAO_EXPIRADA = "_sessao_expirada"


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


def _expirar_em_dialogo() -> None:
    """Dentro de @st.dialog, `st.stop()` só para o diálogo; rerun fecha tudo e bloqueia no app.py."""
    encerrar_sessao()
    st.session_state.pop(_EXCLUSAO, None)
    st.session_state.pop(_EDICAO, None)
    st.session_state[_SESSAO_EXPIRADA] = True
    st.rerun()


def chamar(funcao: Callable, *args, sucesso: str | None = None, em_dialogo: bool = False):
    """Executa uma chamada à API mostrando o erro em pt-BR.

    Sessão expirada (401) interrompe a página e oferece novo login. Devolve None em caso de erro.
    """
    try:
        resultado = funcao(*args)
    except ErroAPI as erro:
        if erro.status == 401:
            if em_dialogo:
                _expirar_em_dialogo()
            encerrar_sessao()
            pedir_novo_login("Sua sessão expirou. Entre novamente para continuar.")
        st.error(erro.mensagem)
        return None
    if sucesso:
        avisar(sucesso)
    return resultado


# ---------------------------------------------------- confirmação (DEF-03)
def pedir_exclusao(
    descricao: str,
    acao: Callable[..., None],
    *args,
    aviso: str | None = None,
    escopo: str | None = None,
) -> None:
    """Registra o pedido de exclusão; nada é apagado até o usuário confirmar no diálogo."""
    st.session_state[_EXCLUSAO] = (descricao, acao, args, aviso, escopo)


def _cancelar() -> None:
    st.session_state.pop(_EXCLUSAO, None)


def _confirmar() -> None:
    descricao, acao, args, *_ = st.session_state.pop(_EXCLUSAO)
    try:
        acao(*args)
    except ErroAPI as erro:
        if erro.status == 401:
            _expirar_em_dialogo()
        avisar(erro.mensagem, "erro")
    except Exception as erro:  # mensagem da API em pt-BR (ex.: ErroLote)
        avisar(str(erro), "erro")
    else:
        avisar(f"Excluído: {descricao}.")
    limpar_selecoes()  # mesmo com recusa parcial num lote, as posições da tabela mudaram


class ErroLote(Exception):
    """Parte de uma ação em lote foi recusada; a mensagem diz quais registros e por quê."""


def descrever(nomes: list[str], plural: str = "registros") -> str:
    """"Aluguel" para um; "3 registros (A, B, C)" para vários, com até cinco nomes."""
    if len(nomes) == 1:
        return nomes[0]
    mostrados = ", ".join(nomes[:5]) + (f" e mais {len(nomes) - 5}" if len(nomes) > 5 else "")
    return f"{len(nomes)} {plural} ({mostrados})"


def em_lote(
    acao: Callable[[int], None],
    registros: list[dict],
    titulo: Callable[[dict], str],
    *,
    em_dialogo: bool = False,
) -> None:
    """Aplica `acao(id)` a cada registro (a API não tem operação em lote).

    Continua depois de uma recusa e, no fim, levanta ErroLote com os que não passaram.
    """
    recusas = []
    for r in registros:
        try:
            acao(r["id"])
        except ErroAPI as erro:
            if erro.status == 401:  # sessão expirou no meio do lote: igual a `chamar`
                if em_dialogo:
                    _expirar_em_dialogo()
                encerrar_sessao()
                pedir_novo_login("Sua sessão expirou. Entre novamente para continuar.")
            recusas.append(f"{titulo(r)} ({erro.mensagem})")
    if recusas:
        feitos = len(registros) - len(recusas)
        raise ErroLote(
            f"Não foi possível concluir para: {'; '.join(recusas)}."
            + (f" Os outros {feitos} foram concluídos." if feitos > 1 else " O outro foi concluído." if feitos == 1 else "")
        )


@st.dialog("Confirmar exclusão", on_dismiss=_cancelar)
def _dialogo_exclusao(descricao: str, aviso: str | None) -> None:
    st.write(f"Excluir **{descricao}**? Esta ação não pode ser desfeita.")
    if aviso:
        st.info(aviso)
    with st.container(horizontal=True, horizontal_alignment="right"):
        cancelar = st.button("Cancelar", key="exclusao_cancelar")
        confirmar = st.button("Excluir", key="exclusao_confirmar", type="primary")
    # st.rerun() reexecuta o app inteiro (não só o diálogo): fecha o diálogo e
    # atualiza a lista e os totais da página.
    if cancelar:
        _cancelar()
        st.rerun()
    if confirmar:
        _confirmar()
        st.rerun()


def confirmar_exclusao(escopo: str | None = None) -> None:
    """Abre o diálogo se houver exclusão pendente para este escopo. Chamar uma vez por página."""
    pendente = st.session_state.get(_EXCLUSAO)
    if pendente is None:
        return
    if pendente[4] != escopo:
        st.session_state.pop(_EXCLUSAO, None)
        return
    _dialogo_exclusao(pendente[0], pendente[3])


# -------------------------------------------------------- edição (U5)
def pedir_edicao(registro: dict) -> None:
    """Guarda o registro a editar; a página abre o diálogo dela na próxima execução."""
    st.session_state[_EDICAO] = registro
    st.rerun()


def edicao_pendente(tipos: str | tuple[str, ...] | None = None) -> dict | None:
    pendente = st.session_state.get(_EDICAO)
    if pendente is None or tipos is None:
        return pendente
    aceitos = (tipos,) if isinstance(tipos, str) else tipos
    if pendente.get("_tipo") not in aceitos:
        st.session_state.pop(_EDICAO, None)
        return None
    return pendente


def encerrar_edicao() -> None:
    """Usar como `on_dismiss` do diálogo de edição e depois de salvar."""
    st.session_state.pop(_EDICAO, None)


# ------------------------------------------- tabela de registros (V1, V2)
_VERSAO_TABELAS = "_versao_tabelas"


def chave_tabela(chave: str) -> str:
    """Chave do `st.dataframe` de uma lista. Muda depois de uma mutação para limpar a seleção."""
    return f"tabela_{chave}_{st.session_state.get(_VERSAO_TABELAS, 0)}"


def limpar_selecoes() -> None:
    st.session_state[_VERSAO_TABELAS] = st.session_state.get(_VERSAO_TABELAS, 0) + 1


_limpar_selecoes = limpar_selecoes


def _cor_situacao(texto: str) -> str:
    """Cor só na coluna Situação; o texto já diz a situação (a cor nunca é o único sinal)."""
    cor = {"Recebido": st.get_option("theme.greenColor"), "Atrasado": st.get_option("theme.redColor")}.get(texto)
    return f"color: {cor}; font-weight: 600" if cor else ""


def tabela_registros(
    chave: str,
    registros: list[dict],
    linha: Callable[[dict], dict],
    *,
    titulo: Callable[[dict], str],
    excluir: Callable[[int], None],
    acoes_extra: Callable[[list[dict]], None] | None = None,
    aviso_exclusao: str | None = None,
    escopo: str | None = None,
    plural: str = "registros",
    total: str | None = None,
    vazio: str = "Nenhum registro.",
) -> dict | None:
    """Lista em tabela com uma barra de ações sobre as linhas selecionadas.

    `linha(registro)` devolve as colunas exibidas, na ordem; a coluna "Valor" vai como
    número (ordena certo) e aparece em R$ pt-BR pelo Styler. Excluir passa pelo diálogo do
    DEF-03 chamando `excluir(id)` para cada selecionado (uma só confirmação). `acoes_extra(selecionados)`
    desenha botões extras. Devolve o registro quando o usuário clica em Editar (só com uma linha).
    """
    if not registros:
        st.markdown(vazio)
        return None

    barra = st.container(horizontal=True, vertical_alignment="center")  # desenhada após ler a seleção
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
        selection_mode="multi-row",
        hide_index=True,
        column_config={"Valor": st.column_config.NumberColumn(alignment="right")},
    )
    if total:  # rodapé, como numa planilha (no alto, a barra de ferramentas da tabela cobriria)
        st.markdown(total, text_alignment="right")
    # posições nos dados originais, mesmo com a tabela ordenada
    selecionados = [registros[i] for i in evento.selection.rows if i < len(registros)]

    with barra:
        editar = st.button(
            "Editar", icon=":material/edit:", key=f"editar_{chave}", disabled=len(selecionados) != 1,
            help="Selecione uma só linha para editar." if len(selecionados) > 1 else None,
        )
        excluir_clicado = st.button("Excluir", icon=":material/delete:", key=f"excluir_{chave}", disabled=not selecionados)
        if acoes_extra is not None:
            acoes_extra(selecionados)
    if excluir_clicado and selecionados:
        if len(selecionados) == 1:
            pedir_exclusao(titulo(selecionados[0]), excluir, selecionados[0]["id"], aviso=aviso_exclusao, escopo=escopo)
        else:
            nomes = descrever([titulo(r) for r in selecionados], plural)
            pedir_exclusao(
                nomes,
                lambda ac, regs, tit: em_lote(ac, regs, tit, em_dialogo=True),
                excluir,
                selecionados,
                titulo,
                aviso=aviso_exclusao,
                escopo=escopo,
            )
        st.rerun()
    return selecionados[0] if editar else None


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
