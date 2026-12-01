"""Valores monetários com precisão exata de centavos (RNF06, RN-D03, DEF-02).

Regra: o domínio usa sempre `Decimal` com 2 casas; nunca `float`.
No banco, os valores ficam em centavos inteiros (design D5).
"""

from decimal import Decimal, InvalidOperation
import re

from app.dominio.erros import ErroValidacao

CENTAVO = Decimal("0.01")
_NUMERO_TEXTO = re.compile(r"^[+-]?\d+(?:[.,]\d+)?$")


def parse_valor(valor: object, campo: str = "valor") -> Decimal:
    """Converte a entrada em `Decimal` de 2 casas, sem arredondar.

    Aceita `Decimal`, `int` ou texto ("820.45" ou "820,45").
    Rejeita vazio, não numérico, infinito e mais de 2 casas decimais.
    """
    if valor is None or isinstance(valor, bool) or (isinstance(valor, str) and not valor.strip()):
        raise ErroValidacao(campo, "Informe o valor.")
    if isinstance(valor, str):
        bruto = valor.strip()
        if not _NUMERO_TEXTO.match(bruto):
            raise ErroValidacao(campo, "O valor deve ser numérico.")
        texto = bruto.replace(",", ".")
        if "." in texto and len(texto.split(".", 1)[1]) > 2:
            raise ErroValidacao(campo, "O valor deve ter no máximo 2 casas decimais.")
    else:
        if isinstance(valor, float):
            valor = repr(valor)  # evita a representação binária longa do float
        texto = str(valor).strip().replace(",", ".")
    try:
        numero = Decimal(texto)
    except InvalidOperation:
        raise ErroValidacao(campo, "O valor deve ser numérico.") from None
    if not numero.is_finite():
        raise ErroValidacao(campo, "O valor deve ser numérico.")
    if numero != numero.quantize(CENTAVO):
        raise ErroValidacao(campo, "O valor deve ter no máximo 2 casas decimais.")
    return numero.quantize(CENTAVO)


def para_centavos(valor: Decimal) -> int:
    return int(valor.quantize(CENTAVO) * 100)


def de_centavos(centavos: int) -> Decimal:
    return (Decimal(centavos) / 100).quantize(CENTAVO)


def somar(valores) -> Decimal:
    return sum(valores, Decimal("0.00")).quantize(CENTAVO)
