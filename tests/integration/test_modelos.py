"""Restrições do banco: a última barreira, mesmo que o domínio seja contornado."""

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.persistencia.modelos import ClienteModelo, DebitoModelo, LancamentoModelo


def gravar(db_session, obj):
    db_session.add(obj)
    db_session.commit()


def test_check_rejeita_despesa_negativa(db_session):
    with pytest.raises(IntegrityError):
        gravar(db_session, LancamentoModelo(categoria="CUSTO_VARIAVEL", descricao="X", valor=Decimal("-1"), mes_referencia="2026-11"))


def test_check_rejeita_categoria_invalida(db_session):
    with pytest.raises(IntegrityError):
        gravar(db_session, LancamentoModelo(categoria="OUTRA", descricao="X", valor=Decimal("1"), mes_referencia="2026-11"))


def test_check_rejeita_debito_com_valor_zero(db_session):
    gravar(db_session, ClienteModelo(nome="Cliente"))
    with pytest.raises(IntegrityError):
        gravar(db_session, DebitoModelo(cliente_id=1, descricao="X", valor=Decimal("0"), previsao_pagamento=date(2026, 12, 1)))


def test_valor_gravado_em_centavos_inteiros(db_session):
    gravar(db_session, LancamentoModelo(categoria="CUSTO_FIXO", descricao="X", valor=Decimal("820.45"), mes_referencia="2026-11"))
    bruto = db_session.execute(text("SELECT valor, typeof(valor) FROM lancamento_despesa")).one()
    assert tuple(bruto) == (82045, "integer")
    assert db_session.get(LancamentoModelo, 1).valor == Decimal("820.45")
