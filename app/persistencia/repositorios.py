"""Repositórios: única porta de acesso ao banco (Etapa 5 §4).

Recebem e devolvem objetos do domínio; o restante do sistema não vê o ORM.
"""

from datetime import date, datetime

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.dominio.debitos import DebitoAReceber, StatusDebito
from app.dominio.despesas import Categoria, LancamentoDespesa
from app.dominio.usuarios import Perfil, Usuario
from app.persistencia.modelos import (
    ClienteModelo,
    DebitoModelo,
    LancamentoModelo,
    SessaoModelo,
    UsuarioModelo,
)


def _intervalo_do_mes(mes: str) -> tuple[date, date]:
    ano, m = (int(p) for p in mes.split("-"))
    inicio = date(ano, m, 1)
    fim = date(ano + 1, 1, 1) if m == 12 else date(ano, m + 1, 1)
    return inicio, fim


# ------------------------------------------------------------- usuários
class UsuarioRepo:
    def __init__(self, sessao: Session):
        self.s = sessao

    @staticmethod
    def _dominio(m: UsuarioModelo) -> Usuario:
        return Usuario(id=m.id, nome=m.nome, login=m.login, perfil=Perfil(m.perfil))

    def criar(self, nome: str, login: str, senha_hash: str, perfil: Perfil) -> Usuario:
        m = UsuarioModelo(nome=nome, login=login, senha_hash=senha_hash, perfil=perfil.value)
        self.s.add(m)
        self.s.commit()
        return self._dominio(m)

    def buscar_por_login(self, login: str) -> tuple[Usuario, str] | None:
        """Devolve o usuário e o hash da senha, para conferência no login."""
        m = self.s.scalar(select(UsuarioModelo).where(UsuarioModelo.login == login))
        return None if m is None else (self._dominio(m), m.senha_hash)

    def contar(self) -> int:
        return self.s.scalar(select(func.count()).select_from(UsuarioModelo))

    def criar_sessao(self, token: str, usuario_id: int, expira_em: datetime) -> None:
        self.s.add(SessaoModelo(token=token, usuario_id=usuario_id, expira_em=expira_em))
        self.s.commit()

    def buscar_por_sessao(self, token: str, agora: datetime) -> Usuario | None:
        m = self.s.scalar(
            select(UsuarioModelo)
            .join(SessaoModelo, SessaoModelo.usuario_id == UsuarioModelo.id)
            .where(SessaoModelo.token == token, SessaoModelo.expira_em > agora)
        )
        return None if m is None else self._dominio(m)

    def apagar_sessao(self, token: str) -> None:
        self.s.execute(delete(SessaoModelo).where(SessaoModelo.token == token))
        self.s.commit()

    def apagar_sessoes_expiradas(self, agora: datetime) -> None:
        self.s.execute(delete(SessaoModelo).where(SessaoModelo.expira_em <= agora))
        self.s.commit()


# ------------------------------------------------------------- despesas
class DespesaRepo:
    def __init__(self, sessao: Session):
        self.s = sessao

    @staticmethod
    def _dominio(m: LancamentoModelo) -> LancamentoDespesa:
        return LancamentoDespesa(
            id=m.id,
            categoria=Categoria(m.categoria),
            descricao=m.descricao,
            valor=m.valor,
            mes_referencia=m.mes_referencia,
        )

    def criar(self, l: LancamentoDespesa) -> LancamentoDespesa:
        m = LancamentoModelo(
            categoria=l.categoria.value,
            descricao=l.descricao,
            valor=l.valor,
            mes_referencia=l.mes_referencia,
        )
        self.s.add(m)
        self.s.commit()
        return self._dominio(m)

    def obter(self, id: int) -> LancamentoDespesa | None:
        m = self.s.get(LancamentoModelo, id)
        return None if m is None else self._dominio(m)

    def listar(self, mes: str, categoria: Categoria | None = None) -> list[LancamentoDespesa]:
        q = select(LancamentoModelo).where(LancamentoModelo.mes_referencia == mes)
        if categoria is not None:
            q = q.where(LancamentoModelo.categoria == categoria.value)
        q = q.order_by(LancamentoModelo.categoria, LancamentoModelo.id)
        return [self._dominio(m) for m in self.s.scalars(q)]

    def atualizar(self, l: LancamentoDespesa) -> LancamentoDespesa | None:
        m = self.s.get(LancamentoModelo, l.id)
        if m is None:
            return None
        m.categoria, m.descricao = l.categoria.value, l.descricao
        m.valor, m.mes_referencia = l.valor, l.mes_referencia
        self.s.commit()
        return self._dominio(m)

    def excluir(self, id: int) -> bool:
        m = self.s.get(LancamentoModelo, id)
        if m is None:
            return False
        self.s.delete(m)
        self.s.commit()
        return True


# ------------------------------------------------------------- clientes
class ClienteRepo:
    def __init__(self, sessao: Session):
        self.s = sessao

    def criar(self, nome: str) -> tuple[int, str]:
        m = ClienteModelo(nome=nome)
        self.s.add(m)
        self.s.commit()
        return m.id, m.nome

    def obter(self, id: int) -> tuple[int, str] | None:
        m = self.s.get(ClienteModelo, id)
        return None if m is None else (m.id, m.nome)

    def listar(self) -> list[tuple[int, str]]:
        q = select(ClienteModelo).order_by(ClienteModelo.nome, ClienteModelo.id)
        return [(m.id, m.nome) for m in self.s.scalars(q)]

    def renomear(self, id: int, nome: str) -> tuple[int, str] | None:
        m = self.s.get(ClienteModelo, id)
        if m is None:
            return None
        m.nome = nome
        self.s.commit()
        return m.id, m.nome

    def tem_debitos(self, id: int) -> bool:
        q = select(func.count()).select_from(DebitoModelo).where(DebitoModelo.cliente_id == id)
        return self.s.scalar(q) > 0

    def excluir(self, id: int) -> bool:
        """A FK `ON DELETE RESTRICT` impede apagar cliente com débitos (IntegrityError)."""
        m = self.s.get(ClienteModelo, id)
        if m is None:
            return False
        self.s.delete(m)
        self.s.commit()
        return True


# ------------------------------------------------------------- débitos
class DebitoRepo:
    def __init__(self, sessao: Session):
        self.s = sessao

    @staticmethod
    def _dominio(m: DebitoModelo) -> DebitoAReceber:
        return DebitoAReceber(
            id=m.id,
            cliente_id=m.cliente_id,
            descricao=m.descricao,
            valor=m.valor,
            previsao_pagamento=m.previsao_pagamento,
            status=StatusDebito(m.status),
        )

    def criar(self, d: DebitoAReceber) -> DebitoAReceber:
        m = DebitoModelo(
            cliente_id=d.cliente_id,
            descricao=d.descricao,
            valor=d.valor,
            previsao_pagamento=d.previsao_pagamento,
            status=d.status.value,
        )
        self.s.add(m)
        self.s.commit()
        return self._dominio(m)

    def obter(self, id: int) -> DebitoAReceber | None:
        m = self.s.get(DebitoModelo, id)
        return None if m is None else self._dominio(m)

    def listar(
        self,
        mes: str | None = None,
        cliente_id: int | None = None,
        status: StatusDebito | None = None,
    ) -> list[DebitoAReceber]:
        q = select(DebitoModelo)
        if mes is not None:
            inicio, fim = _intervalo_do_mes(mes)
            q = q.where(DebitoModelo.previsao_pagamento >= inicio, DebitoModelo.previsao_pagamento < fim)
        if cliente_id is not None:
            q = q.where(DebitoModelo.cliente_id == cliente_id)
        if status is not None:
            q = q.where(DebitoModelo.status == status.value)
        q = q.order_by(DebitoModelo.previsao_pagamento, DebitoModelo.id)
        return [self._dominio(m) for m in self.s.scalars(q)]

    def listar_atrasados(self, hoje: date, cliente_id: int | None = None) -> list[DebitoAReceber]:
        """Pendentes com previsão anterior a `hoje`, de qualquer mês (pré-filtro da regra `esta_atrasado`)."""
        q = select(DebitoModelo).where(
            DebitoModelo.status == StatusDebito.PENDENTE.value,
            DebitoModelo.previsao_pagamento < hoje,
        )
        if cliente_id is not None:
            q = q.where(DebitoModelo.cliente_id == cliente_id)
        q = q.order_by(DebitoModelo.previsao_pagamento, DebitoModelo.id)
        return [self._dominio(m) for m in self.s.scalars(q)]

    def atualizar(self, d: DebitoAReceber) -> DebitoAReceber | None:
        m = self.s.get(DebitoModelo, d.id)
        if m is None:
            return None
        m.cliente_id, m.descricao, m.valor = d.cliente_id, d.descricao, d.valor
        m.previsao_pagamento, m.status = d.previsao_pagamento, d.status.value
        self.s.commit()
        return self._dominio(m)

    def excluir(self, id: int) -> bool:
        m = self.s.get(DebitoModelo, id)
        if m is None:
            return False
        self.s.delete(m)
        self.s.commit()
        return True
