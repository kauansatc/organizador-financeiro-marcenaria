from datetime import date
from decimal import Decimal

from ui import formatos


def test_moeda_milhares_e_centavos():
    assert formatos.moeda(Decimal("1229.55")) == "R$ 1.229,55"
    assert formatos.moeda("1234567.8") == "R$ 1.234.567,80"
    assert formatos.moeda(0) == "R$ 0,00"


def test_moeda_negativa():
    assert formatos.moeda(Decimal("-1229.55")) == "-R$ 1.229,55"
    assert formatos.moeda("-0.5") == "-R$ 0,50"


def test_mes():
    assert formatos.mes("2026-11") == "nov/2026"
    assert formatos.mes("2027-01") == "jan/2027"


def test_data():
    assert formatos.data(date(2026, 12, 10)) == "10/12/2026"
    assert formatos.data("2026-01-05") == "05/01/2026"


def test_opcoes_de_mes_atravessa_ano():
    assert formatos.opcoes_de_mes(date(2026, 12, 1), antes=1, depois=1) == [
        "2026-11",
        "2026-12",
        "2027-01",
    ]


def test_moeda_com_sinal():
    from ui.formatos import moeda_com_sinal

    assert moeda_com_sinal("729.55") == "+R$ 729,55"
    assert moeda_com_sinal("-100") == "-R$ 100,00"
    assert moeda_com_sinal("0") == "R$ 0,00"


def test_mes_anterior_vira_o_ano():
    from ui.formatos import mes_anterior

    assert mes_anterior("2026-11") == "2026-10"
    assert mes_anterior("2026-01") == "2025-12"
