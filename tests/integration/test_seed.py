from datetime import date

from app.persistencia.db import fabrica_sessoes
from app.persistencia.modelos import UsuarioModelo
from app.persistencia.repositorios import DespesaRepo, UsuarioRepo
from scripts import seed


def test_seed_idempotente(engine):
    assert seed.executar(engine) == ["financeiro", "ceo"]
    assert seed.executar(engine) == []
    with fabrica_sessoes(engine)() as s:
        assert UsuarioRepo(s).contar() == 2
        assert all(u.senha_hash not in (seed.SENHA_DEMO_FINANCEIRO, seed.SENHA_DEMO_CEO) for u in s.query(UsuarioModelo))


def test_seed_senha_por_variavel_de_ambiente(engine, monkeypatch):
    monkeypatch.setenv("ORGANIZADOR_SENHA_CEO", "outra-senha")
    seed.executar(engine)
    from app.aplicacao.autenticacao import ServicoAutenticacao

    with fabrica_sessoes(engine)() as s:
        _, usuario = ServicoAutenticacao(s).login("ceo", "outra-senha")
        assert usuario.login == "ceo"


def test_seed_demo_preenche_mes_corrente(engine):
    seed.executar(engine, demo=True, hoje=date(2026, 11, 28))
    with fabrica_sessoes(engine)() as s:
        assert len(DespesaRepo(s).listar("2026-11")) == 4
        assert len(DespesaRepo(s).listar("2026-12")) == 4
