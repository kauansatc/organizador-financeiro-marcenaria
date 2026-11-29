"""Cálculo do lucro esperado (RF09, RN02, HU07).

ATENÇÃO: fórmula PROVISÓRIA (Etapa 2 §7), pendente de validação com Financeiro,
CEO e professor (B01). Este é o único lugar do sistema que calcula o lucro:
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
