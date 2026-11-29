"""Lançamentos de despesa: custo fixo, custo variável e despesa variada (RF01–RF03).

As três especializações de LancamentoDespesa (Etapa 4) têm os mesmos dados e
regras, então são representadas pelo enum `Categoria` (design D12).
"""

import re
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from app.dominio.dinheiro import parse_valor
from app.dominio.erros import ErroValidacao

_MES = re.compile(r"^(\d{4})-(0[1-9]|1[0-2])$")


class Categoria(StrEnum):
    CUSTO_FIXO = "CUSTO_FIXO"
    CUSTO_VARIAVEL = "CUSTO_VARIAVEL"
    DESPESA_VARIADA = "DESPESA_VARIADA"


@dataclass
class LancamentoDespesa:
    categoria: Categoria
    descricao: str
    valor: Decimal
    mes_referencia: str  # AAAA-MM
    id: int | None = None


def validar_mes(mes: object, campo: str = "mes_referencia") -> str:
    if not isinstance(mes, str) or not _MES.match(mes.strip()):
        raise ErroValidacao(campo, "Informe o mês no formato AAAA-MM (ex.: 2026-11).")
    return mes.strip()


def validar_descricao(descricao: object, campo: str = "descricao") -> str:
    if not isinstance(descricao, str) or not descricao.strip():
        raise ErroValidacao(campo, "Informe a descrição.")
    if len(descricao.strip()) > 255:
        raise ErroValidacao(campo, "A descrição deve ter no máximo 255 caracteres.")
    return descricao.strip()


def validar_categoria(categoria: object) -> Categoria:
    try:
        return Categoria(categoria)
    except ValueError:
        raise ErroValidacao(
            "categoria", "Categoria deve ser CUSTO_FIXO, CUSTO_VARIAVEL ou DESPESA_VARIADA."
        ) from None


def validar_lancamento(
    categoria: object, descricao: object, valor: object, mes_referencia: object
) -> LancamentoDespesa:
    """Valida os campos obrigatórios. Valor zero é aceito; negativo não (DEF-01)."""
    numero = parse_valor(valor)
    if numero < 0:
        raise ErroValidacao("valor", "O valor não pode ser negativo.")
    return LancamentoDespesa(
        categoria=validar_categoria(categoria),
        descricao=validar_descricao(descricao),
        valor=numero,
        mes_referencia=validar_mes(mes_referencia),
    )
