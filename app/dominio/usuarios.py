"""Usuários e perfis de acesso (RNF03, Etapa 4 §5)."""

from dataclasses import dataclass
from enum import StrEnum


class Perfil(StrEnum):
    FINANCEIRO = "FINANCEIRO"  # cadastra, edita, exclui e consulta tudo
    CEO = "CEO"  # consulta apenas o resumo mensal e o lucro esperado


@dataclass
class Usuario:
    id: int
    nome: str
    login: str
    perfil: Perfil
