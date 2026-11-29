"""Dependências compartilhadas pelas rotas (design D8)."""

from collections.abc import Iterator
from datetime import date
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.aplicacao.autenticacao import ServicoAutenticacao
from app.dominio.usuarios import Perfil, Usuario

MSG_SEM_LOGIN = "Faça login para continuar."
MSG_SESSAO_INVALIDA = "Sessão inválida ou expirada. Faça login novamente."
MSG_SEM_PERMISSAO = "Seu perfil não tem permissão para esta operação."

_bearer = HTTPBearer(auto_error=False)


def obter_sessao_db(request: Request) -> Iterator[Session]:
    with request.app.state.fabrica_sessoes() as sessao:
        yield sessao


SessaoDB = Annotated[Session, Depends(obter_sessao_db)]


def hoje() -> date:
    """Data atual usada no cálculo de atraso. Substituível nos testes."""
    return date.today()


Hoje = Annotated[date, Depends(hoje)]


def obter_token(
    credenciais: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> str:
    if credenciais is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, MSG_SEM_LOGIN)
    return credenciais.credentials


Token = Annotated[str, Depends(obter_token)]


def usuario_atual(db: SessaoDB, token: Token) -> Usuario:
    usuario = ServicoAutenticacao(db).usuario_da_sessao(token)
    if usuario is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, MSG_SESSAO_INVALIDA)
    return usuario


UsuarioAtual = Annotated[Usuario, Depends(usuario_atual)]


def exigir_perfil(*perfis: Perfil):
    """Uso: `APIRouter(dependencies=[Depends(exigir_perfil(Perfil.FINANCEIRO))])`."""

    def verificar(usuario: UsuarioAtual) -> Usuario:
        if usuario.perfil not in perfis:
            raise HTTPException(status.HTTP_403_FORBIDDEN, MSG_SEM_PERMISSAO)
        return usuario

    return verificar


SomenteFinanceiro = Depends(exigir_perfil(Perfil.FINANCEIRO))
