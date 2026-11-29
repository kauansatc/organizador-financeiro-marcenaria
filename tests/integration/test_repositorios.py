from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.dominio.debitos import StatusDebito, validar_debito
from app.dominio.despesas import Categoria, validar_lancamento
from app.persistencia.repositorios import ClienteRepo, DebitoRepo, DespesaRepo


def test_crud_de_lancamento(db_session):
    repo = DespesaRepo(db_session)
    criado = repo.criar(validar_lancamento("CUSTO_FIXO", "Aluguel", "2500.00", "2026-11"))
    assert criado.id is not None
    assert repo.obter(criado.id).valor == Decimal("2500.00")

    criado.valor = Decimal("2600.00")
    assert repo.atualizar(criado).valor == Decimal("2600.00")

    assert repo.excluir(criado.id) is True
    assert repo.obter(criado.id) is None
    assert repo.excluir(criado.id) is False


def test_filtro_de_lancamentos_por_mes_e_categoria(db_session):
    repo = DespesaRepo(db_session)
    repo.criar(validar_lancamento("CUSTO_FIXO", "Aluguel", "1", "2026-11"))
    repo.criar(validar_lancamento("CUSTO_VARIAVEL", "Madeira", "2", "2026-11"))
    repo.criar(validar_lancamento("CUSTO_FIXO", "Aluguel", "3", "2026-10"))

    assert len(repo.listar("2026-11")) == 2
    fixos = repo.listar("2026-11", Categoria.CUSTO_FIXO)
    assert [l.descricao for l in fixos] == ["Aluguel"]
    assert repo.listar("2030-01") == []


def test_debito_com_cliente_inexistente_rejeitado(db_session):
    with pytest.raises(IntegrityError):
        DebitoRepo(db_session).criar(validar_debito(999, "X", "10", date(2026, 12, 1)))


def test_exclusao_de_cliente_com_debito_bloqueada_pela_fk(db_session):
    clientes = ClienteRepo(db_session)
    cid, _ = clientes.criar("Móveis Silva")
    DebitoRepo(db_session).criar(validar_debito(cid, "Armário", "4000", date(2026, 12, 10)))

    assert clientes.tem_debitos(cid)
    with pytest.raises(IntegrityError):
        clientes.excluir(cid)
    db_session.rollback()
    assert clientes.obter(cid) is not None


def test_filtros_de_debitos(db_session):
    clientes = ClienteRepo(db_session)
    a, _ = clientes.criar("A")
    b, _ = clientes.criar("B")
    repo = DebitoRepo(db_session)
    repo.criar(validar_debito(a, "D1", "10", date(2026, 12, 1)))
    repo.criar(validar_debito(a, "D2", "10", date(2026, 12, 31)))
    repo.criar(validar_debito(b, "D3", "10", date(2027, 1, 1)))
    recebido = repo.criar(validar_debito(b, "D4", "10", date(2026, 12, 15)))
    recebido.status = StatusDebito.RECEBIDO
    repo.atualizar(recebido)

    assert [d.descricao for d in repo.listar(mes="2026-12")] == ["D1", "D4", "D2"]
    assert [d.descricao for d in repo.listar(mes="2026-12", cliente_id=a)] == ["D1", "D2"]
    assert [d.descricao for d in repo.listar(status=StatusDebito.RECEBIDO)] == ["D4"]
    assert [d.descricao for d in repo.listar(mes="2027-01")] == ["D3"]


def test_atrasados_de_todos_os_meses(db_session):
    from app.aplicacao.clientes_debitos import ServicoClientesDebitos

    clientes = ClienteRepo(db_session)
    a, _ = clientes.criar("A")
    b, _ = clientes.criar("B")
    repo = DebitoRepo(db_session)
    hoje = date(2026, 11, 28)
    repo.criar(validar_debito(a, "Outubro", "10", date(2026, 10, 10)))
    repo.criar(validar_debito(b, "Setembro", "20", date(2026, 9, 5)))
    repo.criar(validar_debito(a, "Vence hoje", "10", hoje))
    repo.criar(validar_debito(a, "Futuro", "10", date(2026, 12, 1)))
    recebido = repo.criar(validar_debito(a, "Recebido vencido", "10", date(2026, 10, 1)))
    recebido.status = StatusDebito.RECEBIDO
    repo.atualizar(recebido)

    assert [d.descricao for d in repo.listar_atrasados(hoje)] == ["Setembro", "Outubro"]
    assert [d.descricao for d in repo.listar_atrasados(hoje, cliente_id=a)] == ["Outubro"]

    detalhados = ServicoClientesDebitos(db_session, hoje).listar_atrasados()
    assert [(d.debito.descricao, d.cliente_nome, d.atrasado) for d in detalhados] == [
        ("Setembro", "B", True),
        ("Outubro", "A", True),
    ]
