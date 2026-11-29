from datetime import date
from decimal import Decimal

from app.dominio.debitos import StatusDebito, validar_debito
from app.dominio.despesas import validar_lancamento
from app.dominio.lucro import calcular_lucro_esperado
from app.dominio.resumo import consolidar

HOJE = date(2026, 11, 28)
D = Decimal


def lancamentos_ct04():
    return [
        validar_lancamento("CUSTO_FIXO", "Aluguel", "2500.00", "2026-11"),
        validar_lancamento("CUSTO_FIXO", "Internet", "300.00", "2026-11"),
        validar_lancamento("CUSTO_VARIAVEL", "Madeira", "820.45", "2026-11"),
        validar_lancamento("DESPESA_VARIADA", "Conserto", "150.00", "2026-11"),
        validar_lancamento("CUSTO_FIXO", "Aluguel outubro", "2500.00", "2026-10"),
    ]


def debitos_novembro():
    recebido = validar_debito(1, "Mesa", "1000.00", date(2026, 11, 5))
    recebido.status = StatusDebito.RECEBIDO
    pendente = validar_debito(1, "Armário", "4000.00", date(2026, 11, 30))
    atrasado = validar_debito(2, "Cadeiras", "500.00", date(2026, 11, 10))
    dezembro = validar_debito(2, "Estante", "999.00", date(2026, 12, 1))
    return [recebido, pendente, atrasado, dezembro]


def test_ct04_totais_por_categoria_somente_do_mes():
    r = consolidar(lancamentos_ct04(), [], "2026-11", HOJE)
    assert r.total_custos_fixos == D("2800.00")
    assert r.total_custos_variaveis == D("820.45")
    assert r.total_despesas_variadas == D("150.00")


def test_recebimentos_previstos_incluem_todas_as_situacoes():
    r = consolidar([], debitos_novembro(), "2026-11", HOJE)
    assert r.total_recebimentos_previstos == D("5500.00")
    assert r.total_recebido == D("1000.00")
    assert r.total_pendente == D("4500.00")
    assert r.total_atrasado == D("500.00")
    assert r.quantidade_atrasados == 1


def test_hu07_lucro_com_dados_conhecidos():
    assert calcular_lucro_esperado(D("5000.00"), D("2800.00"), D("820.45"), D("150.00")) == D(
        "1229.55"
    )


def test_lucro_no_resumo_usa_a_formula():
    r = consolidar(lancamentos_ct04(), debitos_novembro(), "2026-11", HOJE)
    assert r.lucro_esperado == D("5500.00") - D("2800.00") - D("820.45") - D("150.00")
    assert "recebimentos previstos" in r.formula_lucro


def test_lucro_negativo():
    r = consolidar(lancamentos_ct04(), [], "2026-11", HOJE)
    assert r.lucro_esperado == D("-3770.45")


def test_mes_vazio_zerado():
    r = consolidar([], [], "2030-01", HOJE)
    assert r.lucro_esperado == D("0.00")
    assert r.total_recebimentos_previstos == D("0.00")
    assert r.quantidade_atrasados == 0
