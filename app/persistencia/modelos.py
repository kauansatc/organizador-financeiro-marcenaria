"""Tabelas do banco (Etapa 5 §6.1).

Divergências registradas no design: valores em centavos inteiros (D5) e a
tabela `sessao`, que dá suporte ao login/logout (D7).
"""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import TypeDecorator

from app.dominio.dinheiro import de_centavos, para_centavos
from app.persistencia.db import Base


class Centavos(TypeDecorator):
    """`Decimal` no Python, `INTEGER` de centavos no SQLite (evita float, DEF-02)."""

    impl = Integer
    cache_ok = True

    def process_bind_param(self, value: Decimal | None, dialect) -> int | None:
        return None if value is None else para_centavos(Decimal(value))

    def process_result_value(self, value: int | None, dialect) -> Decimal | None:
        return None if value is None else de_centavos(value)


class UsuarioModelo(Base):
    __tablename__ = "usuario"
    __table_args__ = (CheckConstraint("perfil IN ('FINANCEIRO', 'CEO')", name="ck_usuario_perfil"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    login: Mapped[str] = mapped_column(String(60), unique=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    perfil: Mapped[str] = mapped_column(String(20))


class SessaoModelo(Base):
    __tablename__ = "sessao"

    token: Mapped[str] = mapped_column(String(64), primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id", ondelete="CASCADE"))
    expira_em: Mapped[datetime] = mapped_column(DateTime)


class ClienteModelo(Base):
    __tablename__ = "cliente"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(150))


class DebitoModelo(Base):
    __tablename__ = "debito_a_receber"
    __table_args__ = (
        CheckConstraint("valor > 0", name="ck_debito_valor"),
        CheckConstraint("status IN ('PENDENTE', 'RECEBIDO')", name="ck_debito_status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("cliente.id", ondelete="RESTRICT"), index=True)
    descricao: Mapped[str] = mapped_column(String(255))
    valor: Mapped[Decimal] = mapped_column(Centavos)
    previsao_pagamento: Mapped[date] = mapped_column(Date, index=True)
    status: Mapped[str] = mapped_column(String(20), default="PENDENTE")


class LancamentoModelo(Base):
    __tablename__ = "lancamento_despesa"
    __table_args__ = (
        CheckConstraint("valor >= 0", name="ck_lancamento_valor"),
        CheckConstraint(
            "categoria IN ('CUSTO_FIXO', 'CUSTO_VARIAVEL', 'DESPESA_VARIADA')",
            name="ck_lancamento_categoria",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    categoria: Mapped[str] = mapped_column(String(25))
    descricao: Mapped[str] = mapped_column(String(255))
    valor: Mapped[Decimal] = mapped_column(Centavos)
    mes_referencia: Mapped[str] = mapped_column(String(7), index=True)  # CHAR(7) AAAA-MM
