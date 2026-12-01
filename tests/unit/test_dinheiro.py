from decimal import Decimal

import pytest

from app.dominio.dinheiro import de_centavos, para_centavos, parse_valor, somar
from app.dominio.erros import ErroValidacao


def test_def02_soma_sem_erro_de_arredondamento():
    valores = [parse_valor("0.10"), parse_valor("0.20"), parse_valor("0.30")]
    assert somar(valores) == Decimal("0.60")


@pytest.mark.parametrize("entrada", ["820.45", "820,45", Decimal("820.45")])
def test_parse_formatos_aceitos(entrada):
    assert parse_valor(entrada) == Decimal("820.45")


def test_parse_inteiro_vira_duas_casas():
    assert str(parse_valor(10)) == "10.00"


@pytest.mark.parametrize("entrada", [None, "", "  ", "abc", "1e", "1e2", "1.500,00", "NaN", "Infinity", True])
def test_parse_rejeita_vazio_e_nao_numerico(entrada):
    with pytest.raises(ErroValidacao):
        parse_valor(entrada)


@pytest.mark.parametrize("entrada", ["10.005", "10.000", "10,000"])
def test_parse_rejeita_mais_de_duas_casas(entrada):
    with pytest.raises(ErroValidacao, match="2 casas"):
        parse_valor(entrada)


def test_conversao_centavos_ida_e_volta():
    assert para_centavos(Decimal("1229.55")) == 122955
    assert de_centavos(122955) == Decimal("1229.55")
