"""Módulo de Consolidação Mensal (Etapa 5 §4): só leitura, sem operações de escrita."""

from datetime import date

from sqlalchemy.orm import Session

from app.dominio.despesas import validar_mes
from app.dominio.resumo import ResumoMensal, consolidar
from app.persistencia.repositorios import DebitoRepo, DespesaRepo


class ServicoConsolidacao:
    def __init__(self, sessao: Session, hoje: date):
        self.despesas = DespesaRepo(sessao)
        self.debitos = DebitoRepo(sessao)
        self.hoje = hoje

    def resumo(self, mes: str) -> ResumoMensal:
        """Calculado na hora a partir dos registros do mês (RN-D05, RN-D06)."""
        mes = validar_mes(mes, "mes")
        return consolidar(self.despesas.listar(mes), self.debitos.listar(mes=mes), mes, self.hoje)
