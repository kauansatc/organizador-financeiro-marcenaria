"""Módulo de Clientes e Débitos (Etapa 5 §4): ciclo de vida dos recebíveis."""

from dataclasses import dataclass
from datetime import date

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.dominio.debitos import (
    DebitoAReceber,
    esta_atrasado,
    mes_do_debito,
    validar_debito,
    validar_nome_cliente,
    validar_status,
)
from app.dominio.despesas import validar_mes
from app.dominio.erros import Conflito, ErroValidacao, NaoEncontrado
from app.persistencia.repositorios import ClienteRepo, DebitoRepo

MSG_CLIENTE_NAO_ENCONTRADO = "Cliente não encontrado."
MSG_DEBITO_NAO_ENCONTRADO = "Débito não encontrado."
MSG_CLIENTE_COM_DEBITOS = "Não é possível excluir: o cliente possui débitos cadastrados."


@dataclass
class DebitoDetalhado:
    """Débito com o nome do cliente e a indicação de atraso, para exibição."""

    debito: DebitoAReceber
    cliente_nome: str
    mes_referencia: str
    atrasado: bool


class ServicoClientesDebitos:
    def __init__(self, sessao: Session, hoje: date):
        self._sessao = sessao
        self.clientes = ClienteRepo(sessao)
        self.debitos = DebitoRepo(sessao)
        self.hoje = hoje

    # ---------------------------------------------------------- clientes
    def cadastrar_cliente(self, nome) -> tuple[int, str]:
        return self.clientes.criar(validar_nome_cliente(nome))

    def listar_clientes(self) -> list[tuple[int, str]]:
        return self.clientes.listar()

    def renomear_cliente(self, id: int, nome) -> tuple[int, str]:
        if self.clientes.obter(id) is None:
            raise NaoEncontrado(MSG_CLIENTE_NAO_ENCONTRADO)
        return self.clientes.renomear(id, validar_nome_cliente(nome))

    def excluir_cliente(self, id: int) -> None:
        if self.clientes.obter(id) is None:
            raise NaoEncontrado(MSG_CLIENTE_NAO_ENCONTRADO)
        if self.clientes.tem_debitos(id):
            raise Conflito(MSG_CLIENTE_COM_DEBITOS)
        try:
            self.clientes.excluir(id)
        except IntegrityError:
            self._sessao.rollback()
            raise Conflito(MSG_CLIENTE_COM_DEBITOS) from None

    # ----------------------------------------------------------- débitos
    def _detalhar(self, d: DebitoAReceber, nomes: dict[int, str] | None = None) -> DebitoDetalhado:
        nome = nomes[d.cliente_id] if nomes else self.clientes.obter(d.cliente_id)[1]
        return DebitoDetalhado(d, nome, mes_do_debito(d), esta_atrasado(d, self.hoje))

    def _validar(self, cliente_id, descricao, valor, previsao_pagamento, status="PENDENTE") -> DebitoAReceber:
        debito = validar_debito(cliente_id, descricao, valor, previsao_pagamento, status)
        if self.clientes.obter(debito.cliente_id) is None:
            raise ErroValidacao("cliente_id", MSG_CLIENTE_NAO_ENCONTRADO)
        return debito

    def _obter(self, id: int) -> DebitoAReceber:
        debito = self.debitos.obter(id)
        if debito is None:
            raise NaoEncontrado(MSG_DEBITO_NAO_ENCONTRADO)
        return debito

    def cadastrar_debito(self, cliente_id, descricao, valor, previsao_pagamento) -> DebitoDetalhado:
        """Todo débito novo começa PENDENTE."""
        return self._detalhar(self.debitos.criar(self._validar(cliente_id, descricao, valor, previsao_pagamento)))

    def listar_debitos(self, mes: str, cliente_id: int | None = None, status: str | None = None) -> list[DebitoDetalhado]:
        filtro_status = None if status is None else validar_status(status)
        debitos = self.debitos.listar(validar_mes(mes, "mes"), cliente_id, filtro_status)
        nomes = dict(self.clientes.listar())
        return [self._detalhar(d, nomes) for d in debitos]

    def listar_atrasados(self, cliente_id: int | None = None) -> list[DebitoDetalhado]:
        """Débitos atrasados de todos os meses, do mais antigo para o mais recente."""
        nomes = dict(self.clientes.listar())
        detalhados = [self._detalhar(d, nomes) for d in self.debitos.listar_atrasados(self.hoje, cliente_id)]
        return [d for d in detalhados if d.atrasado]  # a regra continua no domínio (esta_atrasado)

    def obter_debito(self, id: int) -> DebitoDetalhado:
        return self._detalhar(self._obter(id))

    def editar_debito(self, id: int, cliente_id, descricao, valor, previsao_pagamento) -> DebitoDetalhado:
        atual = self._obter(id)
        novo = self._validar(cliente_id, descricao, valor, previsao_pagamento, atual.status)
        novo.id = id
        return self._detalhar(self.debitos.atualizar(novo))

    def alterar_situacao(self, id: int, status) -> DebitoDetalhado:
        """PENDENTE <-> RECEBIDO; qualquer outro valor é rejeitado (RF05)."""
        debito = self._obter(id)
        debito.status = validar_status(status)
        return self._detalhar(self.debitos.atualizar(debito))

    def excluir_debito(self, id: int) -> None:
        if not self.debitos.excluir(id):
            raise NaoEncontrado(MSG_DEBITO_NAO_ENCONTRADO)
