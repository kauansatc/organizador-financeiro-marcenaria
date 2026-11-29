from fastapi import APIRouter, HTTPException, status

from app.api.deps import SessaoDB, Token, UsuarioAtual
from app.api.esquemas import EntradaLogin, SaidaLogin, SaidaUsuario
from app.aplicacao.autenticacao import ServicoAutenticacao
from app.dominio.erros import NaoAutenticado

router = APIRouter(prefix="/auth", tags=["autenticação"])


@router.post("/login")
def login(dados: EntradaLogin, db: SessaoDB) -> SaidaLogin:
    try:
        token, usuario = ServicoAutenticacao(db).login(dados.login, dados.senha)
    except NaoAutenticado as erro:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(erro)) from None
    return SaidaLogin(token=token, usuario=SaidaUsuario(**vars(usuario)))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(db: SessaoDB, token: Token, _usuario: UsuarioAtual) -> None:
    ServicoAutenticacao(db).logout(token)


@router.get("/me")
def eu(usuario: UsuarioAtual) -> SaidaUsuario:
    return SaidaUsuario(**vars(usuario))
