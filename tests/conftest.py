import pytest
from sqlalchemy.orm import Session

from app.persistencia.db import criar_engine, criar_esquema, fabrica_sessoes


@pytest.fixture
def engine():
    engine = criar_engine("sqlite://")
    criar_esquema(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def db_session(engine) -> Session:
    with fabrica_sessoes(engine)() as sessao:
        yield sessao
