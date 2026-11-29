"""Modelos de entrada e saída da API.

Valores monetários trafegam como texto decimal ("820.45"), nunca float (D5).
As entradas são permissivas de propósito: a validação com mensagens em pt-BR
fica no domínio (app/dominio), que é a fonte única das regras.
"""

from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, PlainSerializer

from app.dominio.usuarios import Perfil

Dinheiro = Annotated[Decimal, PlainSerializer(lambda v: f"{v:.2f}", return_type=str)]


# ---------------------------------------------------------------- auth
class EntradaLogin(BaseModel):
    login: str
    senha: str


class SaidaUsuario(BaseModel):
    id: int
    nome: str
    login: str
    perfil: Perfil


class SaidaLogin(BaseModel):
    token: str
    usuario: SaidaUsuario


# ------------------------------------------------------------ despesas
class EntradaLancamento(BaseModel):
    categoria: str | None = None
    descricao: str | None = None
    valor: str | None = None
    mes_referencia: str | None = None


class SaidaLancamento(BaseModel):
    id: int
    categoria: str
    descricao: str
    valor: Dinheiro
    mes_referencia: str


# ----------------------------------------------------- clientes/débitos
class EntradaCliente(BaseModel):
    nome: str | None = None


class SaidaCliente(BaseModel):
    id: int
    nome: str


class EntradaDebito(BaseModel):
    cliente_id: int | None = None
    descricao: str | None = None
    valor: str | None = None
    previsao_pagamento: date | None = None


class EntradaSituacao(BaseModel):
    status: str


class SaidaDebito(BaseModel):
    id: int
    cliente_id: int
    cliente_nome: str
    descricao: str
    valor: Dinheiro
    previsao_pagamento: date
    mes_referencia: str
    status: str
    atrasado: bool


# -------------------------------------------------------------- resumo
class SaidaResumo(BaseModel):
    mes_referencia: str
    total_custos_fixos: Dinheiro
    total_custos_variaveis: Dinheiro
    total_despesas_variadas: Dinheiro
    total_recebimentos_previstos: Dinheiro
    total_recebido: Dinheiro
    total_pendente: Dinheiro
    total_atrasado: Dinheiro
    quantidade_atrasados: int
    lucro_esperado: Dinheiro
    formula_lucro: str
    formula_provisoria: bool = True
