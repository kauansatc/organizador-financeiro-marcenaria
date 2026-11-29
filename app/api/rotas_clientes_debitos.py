from typing import Annotated

from fastapi import APIRouter, Query, status

from app.api.deps import Hoje, SessaoDB, SomenteFinanceiro
from app.api.esquemas import EntradaCliente, EntradaDebito, EntradaSituacao, SaidaCliente, SaidaDebito
from app.aplicacao.clientes_debitos import DebitoDetalhado, ServicoClientesDebitos

router = APIRouter(tags=["clientes e débitos"], dependencies=[SomenteFinanceiro])


def _cliente(c: tuple[int, str]) -> SaidaCliente:
    return SaidaCliente(id=c[0], nome=c[1])


def _debito(d: DebitoDetalhado) -> SaidaDebito:
    return SaidaDebito(
        id=d.debito.id,
        cliente_id=d.debito.cliente_id,
        cliente_nome=d.cliente_nome,
        descricao=d.debito.descricao,
        valor=d.debito.valor,
        previsao_pagamento=d.debito.previsao_pagamento,
        mes_referencia=d.mes_referencia,
        status=d.debito.status.value,
        atrasado=d.atrasado,
    )


# ---------------------------------------------------------------- clientes
@router.get("/clientes")
def listar_clientes(db: SessaoDB, hoje: Hoje) -> list[SaidaCliente]:
    return [_cliente(c) for c in ServicoClientesDebitos(db, hoje).listar_clientes()]


@router.post("/clientes", status_code=status.HTTP_201_CREATED)
def cadastrar_cliente(dados: EntradaCliente, db: SessaoDB, hoje: Hoje) -> SaidaCliente:
    return _cliente(ServicoClientesDebitos(db, hoje).cadastrar_cliente(dados.nome))


@router.put("/clientes/{id}")
def editar_cliente(id: int, dados: EntradaCliente, db: SessaoDB, hoje: Hoje) -> SaidaCliente:
    return _cliente(ServicoClientesDebitos(db, hoje).renomear_cliente(id, dados.nome))


@router.delete("/clientes/{id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_cliente(id: int, db: SessaoDB, hoje: Hoje) -> None:
    ServicoClientesDebitos(db, hoje).excluir_cliente(id)


# ----------------------------------------------------------------- débitos
@router.get("/debitos")
def listar_debitos(
    db: SessaoDB,
    hoje: Hoje,
    mes: Annotated[str, Query(description="AAAA-MM")],
    cliente_id: int | None = None,
    status: str | None = None,
) -> list[SaidaDebito]:
    return [_debito(d) for d in ServicoClientesDebitos(db, hoje).listar_debitos(mes, cliente_id, status)]


@router.get("/debitos/atrasados")
def listar_atrasados(db: SessaoDB, hoje: Hoje, cliente_id: int | None = None) -> list[SaidaDebito]:
    """Débitos pendentes com previsão vencida, de qualquer mês (mais antigo primeiro)."""
    return [_debito(d) for d in ServicoClientesDebitos(db, hoje).listar_atrasados(cliente_id)]


@router.post("/debitos", status_code=status.HTTP_201_CREATED)
def cadastrar_debito(dados: EntradaDebito, db: SessaoDB, hoje: Hoje) -> SaidaDebito:
    return _debito(ServicoClientesDebitos(db, hoje).cadastrar_debito(**dados.model_dump()))


@router.get("/debitos/{id}")
def obter_debito(id: int, db: SessaoDB, hoje: Hoje) -> SaidaDebito:
    return _debito(ServicoClientesDebitos(db, hoje).obter_debito(id))


@router.put("/debitos/{id}")
def editar_debito(id: int, dados: EntradaDebito, db: SessaoDB, hoje: Hoje) -> SaidaDebito:
    return _debito(ServicoClientesDebitos(db, hoje).editar_debito(id, **dados.model_dump()))


@router.patch("/debitos/{id}/situacao")
def alterar_situacao(id: int, dados: EntradaSituacao, db: SessaoDB, hoje: Hoje) -> SaidaDebito:
    return _debito(ServicoClientesDebitos(db, hoje).alterar_situacao(id, dados.status))


@router.delete("/debitos/{id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_debito(id: int, db: SessaoDB, hoje: Hoje) -> None:
    ServicoClientesDebitos(db, hoje).excluir_debito(id)
