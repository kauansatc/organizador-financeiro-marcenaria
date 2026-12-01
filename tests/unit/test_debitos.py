from datetime import date, datetime
from decimal import Decimal

import pytest

from app.dominio.debitos import (
    StatusDebito,
    esta_atrasado,
    mes_do_debito,
    validar_debito,
    validar_status,
)
from app.dominio.erros import ErroValidacao

HOJE = date(2026, 11, 28)


def debito(previsao: date, status=StatusDebito.PENDENTE):
    d = validar_debito(1, "Armário planejado", "4000.00", previsao)
    d.status = status
    return d


def test_debito_valido_comeca_pendente():
    d = validar_debito(1, "Armário planejado", "4000.00", date(2026, 12, 10))
    assert d.status is StatusDebito.PENDENTE
    assert d.valor == Decimal("4000.00")
    assert mes_do_debito(d) == "2026-12"


@pytest.mark.parametrize("valor", ["0", "-1", "10.001"])
def test_valor_do_debito_deve_ser_positivo(valor):
    with pytest.raises(ErroValidacao):
        validar_debito(1, "X", valor, date(2026, 12, 10))


def test_campos_obrigatorios_do_debito():
    with pytest.raises(ErroValidacao):
        validar_debito(1, "", "10", date(2026, 12, 10))
    with pytest.raises(ErroValidacao):
        validar_debito(1, "X", "10", None)
    with pytest.raises(ErroValidacao):
        validar_debito(1, "X", "10", datetime(2026, 12, 10, 9, 0))
    with pytest.raises(ErroValidacao):
        validar_debito(None, "X", "10", date(2026, 12, 10))


def test_status_parcial_rejeitado():
    with pytest.raises(ErroValidacao):
        validar_status("PARCIAL")


def test_pendente_vencido_esta_atrasado():
    assert esta_atrasado(debito(date(2026, 11, 10)), HOJE)


def test_recebido_vencido_nao_esta_atrasado():
    assert not esta_atrasado(debito(date(2026, 11, 10), StatusDebito.RECEBIDO), HOJE)


def test_vence_hoje_nao_esta_atrasado():
    assert not esta_atrasado(debito(HOJE), HOJE)
