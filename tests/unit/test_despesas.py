from decimal import Decimal

import pytest

from app.dominio.despesas import Categoria, validar_lancamento, validar_mes
from app.dominio.erros import ErroValidacao


def test_lancamento_valido():
    l = validar_lancamento("CUSTO_FIXO", " Aluguel ", "2500.00", "2026-11")
    assert l.categoria is Categoria.CUSTO_FIXO
    assert l.descricao == "Aluguel"
    assert l.valor == Decimal("2500.00")
    assert l.mes_referencia == "2026-11"


def test_def01_valor_negativo_rejeitado():
    with pytest.raises(ErroValidacao) as erro:
        validar_lancamento("CUSTO_VARIAVEL", "Madeira", "-10.00", "2026-11")
    assert erro.value.campo == "valor"


def test_valor_zero_aceito():
    assert validar_lancamento("DESPESA_VARIADA", "Brinde", "0", "2026-11").valor == Decimal("0.00")


@pytest.mark.parametrize(
    ("categoria", "descricao", "valor", "mes", "campo"),
    [
        ("CUSTO_FIXO", "", "10", "2026-11", "descricao"),
        ("CUSTO_FIXO", "Aluguel", None, "2026-11", "valor"),
        ("CUSTO_FIXO", "Aluguel", "10", None, "mes_referencia"),
        ("OUTRA", "Aluguel", "10", "2026-11", "categoria"),
    ],
)
def test_campos_obrigatorios(categoria, descricao, valor, mes, campo):
    with pytest.raises(ErroValidacao) as erro:
        validar_lancamento(categoria, descricao, valor, mes)
    assert erro.value.campo == campo


@pytest.mark.parametrize("mes", ["2026-13", "2026-00", "2026-1", "11/2026", "2026-11-01"])
def test_mes_invalido(mes):
    with pytest.raises(ErroValidacao):
        validar_mes(mes)
