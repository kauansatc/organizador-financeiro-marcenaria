"""RNF02: operações comuns em até 3 s com massa de 1000 lançamentos e 500 débitos."""

import time
from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.dominio.debitos import validar_debito
from app.dominio.despesas import Categoria, LancamentoDespesa
from app.persistencia.repositorios import ClienteRepo, DebitoRepo, DespesaRepo

LIMITE_SEGUNDOS = 3.0
CATEGORIAS = list(Categoria)


@pytest.fixture
def massa(api):
    with api.app.state.fabrica_teste() as s:
        despesas = DespesaRepo(s)
        for i in range(1000):
            mes = f"2026-{i % 12 + 1:02d}"
            despesas.criar(LancamentoDespesa(CATEGORIAS[i % 3], f"Lançamento {i}", Decimal("10.25"), mes))
        cliente, _ = ClienteRepo(s).criar("Cliente de carga")
        debitos = DebitoRepo(s)
        for i in range(500):
            debitos.criar(validar_debito(cliente, f"Débito {i}", "99.90", date(2026, 1, 1) + timedelta(days=i % 365)))


def cronometrar(funcao):
    inicio = time.perf_counter()
    resposta = funcao()
    return resposta, time.perf_counter() - inicio


def test_rnf02_tempo_de_resposta(api, financeiro, massa):
    resumo, t_resumo = cronometrar(lambda: api.get("/resumo/2026-11", headers=financeiro))
    lista, t_lista = cronometrar(lambda: api.get("/lancamentos", params={"mes": "2026-11"}, headers=financeiro))
    novo, t_post = cronometrar(
        lambda: api.post(
            "/lancamentos",
            json={"categoria": "CUSTO_FIXO", "descricao": "Novo", "valor": "1.00", "mes_referencia": "2026-11"},
            headers=financeiro,
        )
    )
    assert (resumo.status_code, lista.status_code, novo.status_code) == (200, 200, 201)
    assert len(lista.json()) >= 83
    print(f"\nRNF02: resumo {t_resumo:.3f}s · listagem {t_lista:.3f}s · cadastro {t_post:.3f}s")
    assert max(t_resumo, t_lista, t_post) < LIMITE_SEGUNDOS
