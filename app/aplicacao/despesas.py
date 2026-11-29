"""Módulo de Despesas (Etapa 5 §4): custos fixos, variáveis e despesas variadas."""

from sqlalchemy.orm import Session

from app.dominio.despesas import LancamentoDespesa, validar_categoria, validar_lancamento, validar_mes
from app.dominio.erros import NaoEncontrado
from app.persistencia.repositorios import DespesaRepo

MSG_NAO_ENCONTRADO = "Lançamento não encontrado."


class ServicoDespesas:
    def __init__(self, sessao: Session):
        self.repo = DespesaRepo(sessao)

    def cadastrar(self, categoria, descricao, valor, mes_referencia) -> LancamentoDespesa:
        return self.repo.criar(validar_lancamento(categoria, descricao, valor, mes_referencia))

    def listar(self, mes: str, categoria: str | None = None) -> list[LancamentoDespesa]:
        filtro = None if categoria is None else validar_categoria(categoria)
        return self.repo.listar(validar_mes(mes, "mes"), filtro)

    def obter(self, id: int) -> LancamentoDespesa:
        lancamento = self.repo.obter(id)
        if lancamento is None:
            raise NaoEncontrado(MSG_NAO_ENCONTRADO)
        return lancamento

    def editar(self, id: int, categoria, descricao, valor, mes_referencia) -> LancamentoDespesa:
        self.obter(id)  # 404 antes de validar
        novo = validar_lancamento(categoria, descricao, valor, mes_referencia)
        novo.id = id
        return self.repo.atualizar(novo)

    def excluir(self, id: int) -> None:
        if not self.repo.excluir(id):
            raise NaoEncontrado(MSG_NAO_ENCONTRADO)
