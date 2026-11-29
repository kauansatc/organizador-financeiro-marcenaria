"""Conexão com o banco SQLite (camada de Persistência)."""

import os
from collections.abc import Iterator
from pathlib import Path

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool

CAMINHO_PADRAO = Path("data/organizador.db")


class Base(DeclarativeBase):
    pass


def criar_engine(url: str | None = None) -> Engine:
    """Cria a engine. `url=None` usa o arquivo padrão (ou $ORGANIZADOR_DB_URL);
    `"sqlite://"` cria um banco em memória (usado nos testes)."""
    url = url or os.environ.get("ORGANIZADOR_DB_URL")
    if url is None:
        CAMINHO_PADRAO.parent.mkdir(parents=True, exist_ok=True)
        url = f"sqlite:///{CAMINHO_PADRAO}"
    opcoes: dict = {"connect_args": {"check_same_thread": False}}
    if url in ("sqlite://", "sqlite:///:memory:"):
        # Uma única conexão compartilhada, senão cada conexão veria um banco vazio.
        opcoes["poolclass"] = StaticPool
    engine = create_engine(url, **opcoes)

    @event.listens_for(engine, "connect")
    def _ativar_fk(conexao_dbapi, _registro):
        cursor = conexao_dbapi.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    return engine


def criar_esquema(engine: Engine) -> None:
    from app.persistencia import modelos  # noqa: F401  (registra as tabelas)

    Base.metadata.create_all(engine)


def fabrica_sessoes(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)


def sessoes(fabrica: sessionmaker[Session]) -> Iterator[Session]:
    with fabrica() as sessao:
        yield sessao
