from typing import Annotated

from fastapi import APIRouter, Query, status

from app.api.deps import SessaoDB, SomenteFinanceiro
from app.api.esquemas import EntradaLancamento, SaidaLancamento
from app.aplicacao.despesas import ServicoDespesas
from app.dominio.despesas import LancamentoDespesa

router = APIRouter(prefix="/lancamentos", tags=["despesas"], dependencies=[SomenteFinanceiro])


def _saida(l: LancamentoDespesa) -> SaidaLancamento:
    return SaidaLancamento(
        id=l.id, categoria=l.categoria.value, descricao=l.descricao, valor=l.valor, mes_referencia=l.mes_referencia
    )


@router.get("")
def listar(
    db: SessaoDB, mes: Annotated[str, Query(description="AAAA-MM")], categoria: str | None = None
) -> list[SaidaLancamento]:
    return [_saida(l) for l in ServicoDespesas(db).listar(mes, categoria)]


@router.post("", status_code=status.HTTP_201_CREATED)
def cadastrar(dados: EntradaLancamento, db: SessaoDB) -> SaidaLancamento:
    return _saida(ServicoDespesas(db).cadastrar(**dados.model_dump()))


@router.get("/{id}")
def obter(id: int, db: SessaoDB) -> SaidaLancamento:
    return _saida(ServicoDespesas(db).obter(id))


@router.put("/{id}")
def editar(id: int, dados: EntradaLancamento, db: SessaoDB) -> SaidaLancamento:
    return _saida(ServicoDespesas(db).editar(id, **dados.model_dump()))


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(id: int, db: SessaoDB) -> None:
    ServicoDespesas(db).excluir(id)
