"""Cálculo do lucro esperado (RF09, RN02, HU07).

Fórmula aprovada pelo Financeiro e pelo CEO na aceitação final (B01, Etapa 8).
Este é o único lugar do sistema que calcula o lucro:
para mudar a regra, altere apenas este arquivo e o teste correspondente.
"""

from decimal import Decimal

FORMULA_LUCRO = "recebimentos previstos − custos fixos − custos variáveis − despesas variadas"


def calcular_lucro_esperado(
    recebimentos_previstos: Decimal,
    custos_fixos: Decimal,
    custos_variaveis: Decimal,
    despesas_variadas: Decimal,
) -> Decimal:
    return recebimentos_previstos - custos_fixos - custos_variaveis - despesas_variadas
