"""Débitos a receber de clientes (RF04, RF05, RN03, RN-D04)."""

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum

from app.dominio.despesas import validar_descricao
from app.dominio.dinheiro import parse_valor
from app.dominio.erros import ErroValidacao


class StatusDebito(StrEnum):
    PENDENTE = "PENDENTE"
    RECEBIDO = "RECEBIDO"


@dataclass
class DebitoAReceber:
    cliente_id: int
    descricao: str
    valor: Decimal
    previsao_pagamento: date
    status: StatusDebito = StatusDebito.PENDENTE
    id: int | None = None


def validar_nome_cliente(nome: object) -> str:
    if not isinstance(nome, str) or not nome.strip():
        raise ErroValidacao("nome", "Informe o nome do cliente.")
    if len(nome.strip()) > 150:
        raise ErroValidacao("nome", "O nome deve ter no máximo 150 caracteres.")
    return nome.strip()


def validar_status(status: object) -> StatusDebito:
    try:
        return StatusDebito(status)
    except ValueError:
        raise ErroValidacao("status", "Situação deve ser PENDENTE ou RECEBIDO.") from None


def validar_debito(
    cliente_id: object,
    descricao: object,
    valor: object,
    previsao_pagamento: object,
    status: object = StatusDebito.PENDENTE,
) -> DebitoAReceber:
    """Débito exige valor maior que zero (Etapa 5 §6.1) e data prevista."""
    if not isinstance(cliente_id, int) or isinstance(cliente_id, bool):
        raise ErroValidacao("cliente_id", "Selecione o cliente.")
    numero = parse_valor(valor)
    if numero <= 0:
        raise ErroValidacao("valor", "O valor do débito deve ser maior que zero.")
    if not isinstance(previsao_pagamento, date) or isinstance(previsao_pagamento, datetime):
        raise ErroValidacao("previsao_pagamento", "Informe a previsão de pagamento.")
    return DebitoAReceber(
        cliente_id=cliente_id,
        descricao=validar_descricao(descricao),
        valor=numero,
        previsao_pagamento=previsao_pagamento,
        status=validar_status(status),
    )


def mes_do_debito(debito: DebitoAReceber) -> str:
    """O débito pertence ao mês da previsão de pagamento (RN03, RN-D01)."""
    return f"{debito.previsao_pagamento.year:04d}-{debito.previsao_pagamento.month:02d}"


def esta_atrasado(debito: DebitoAReceber, hoje: date) -> bool:
    """Atrasado = ainda PENDENTE e a previsão já passou (design D11). Não é persistido."""
    return debito.status == StatusDebito.PENDENTE and debito.previsao_pagamento < hoje
