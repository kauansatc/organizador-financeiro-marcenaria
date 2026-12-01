"""Módulo de Autenticação e Acesso (Etapa 5 §4, RNF03, design D7)."""

import secrets
from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import bcrypt
from sqlalchemy.orm import Session

from app.dominio.erros import NaoAutenticado
from app.dominio.usuarios import Perfil, Usuario
from app.persistencia.repositorios import UsuarioRepo

DURACAO_SESSAO = timedelta(hours=8)
MENSAGEM_LOGIN_INVALIDO = "Login ou senha inválidos."


def agora_utc() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


LIMITE_BYTES_BCRYPT = 72


def gerar_hash(senha: str) -> str:
    return bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()


def senha_confere(senha: str, senha_hash: str) -> bool:
    senha_bytes = senha.encode()
    if len(senha_bytes) > LIMITE_BYTES_BCRYPT:
        return False
    return bcrypt.checkpw(senha_bytes, senha_hash.encode())


class ServicoAutenticacao:
    def __init__(self, sessao: Session, relogio: Callable[[], datetime] = agora_utc):
        self.usuarios = UsuarioRepo(sessao)
        self.relogio = relogio

    def login(self, login: str, senha: str) -> tuple[str, Usuario]:
        """Devolve (token, usuário). A mensagem de erro não diz qual campo errou."""
        encontrado = self.usuarios.buscar_por_login(login)
        if encontrado is None or not senha_confere(senha, encontrado[1]):
            raise NaoAutenticado(MENSAGEM_LOGIN_INVALIDO)
        usuario = encontrado[0]
        agora = self.relogio()
        self.usuarios.apagar_sessoes_expiradas(agora)
        token = secrets.token_urlsafe(32)
        self.usuarios.criar_sessao(token, usuario.id, agora + DURACAO_SESSAO)
        return token, usuario

    def logout(self, token: str) -> None:
        self.usuarios.apagar_sessao(token)

    def usuario_da_sessao(self, token: str) -> Usuario | None:
        return self.usuarios.buscar_por_sessao(token, self.relogio())

    def criar_usuario(self, nome: str, login: str, senha: str, perfil: Perfil) -> Usuario | None:
        """Provisionamento (seed). Não duplica login: devolve None se já existir."""
        if self.usuarios.buscar_por_login(login) is not None:
            return None
        return self.usuarios.criar(nome, login, gerar_hash(senha), perfil)
