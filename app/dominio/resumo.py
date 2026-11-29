"""ResumoMensal: objeto calculado, nunca persistido (Etapa 4, RF08, RN-D05)."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from app.dominio.debitos import DebitoAReceber, StatusDebito, esta_atrasado, mes_do_debito
from app.dominio.despesas import Categoria, LancamentoDespesa
from app.dominio.dinheiro import somar
from app.dominio.lucro import FORMULA_LUCRO, calcular_lucro_esperado


@dataclass(frozen=True)
class ResumoMensal:
    mes_referencia: str
    total_custos_fixos: Decimal
    total_custos_variaveis: Decimal
    total_despesas_variadas: Decimal
    total_recebimentos_previstos: Decimal  # todos os débitos do mês (design D2)
    total_recebido: Decimal
    total_pendente: Decimal
    total_atrasado: Decimal
    quantidade_atrasados: int
    lucro_esperado: Decimal
    formula_lucro: str = FORMULA_LUCRO


def consolidar(
    lancamentos: list[LancamentoDespesa],
    debitos: list[DebitoAReceber],
    mes: str,
    hoje: date,
) -> ResumoMensal:
    """Totaliza apenas os registros do `mes` informado; ignora os demais."""
    do_mes = [l for l in lancamentos if l.mes_referencia == mes]

    def total(categoria: Categoria) -> Decimal:
        return somar(l.valor for l in do_mes if l.categoria == categoria)

    debitos_mes = [d for d in debitos if mes_do_debito(d) == mes]
    atrasados = [d for d in debitos_mes if esta_atrasado(d, hoje)]

    fixos = total(Categoria.CUSTO_FIXO)
    variaveis = total(Categoria.CUSTO_VARIAVEL)
    variadas = total(Categoria.DESPESA_VARIADA)
    previstos = somar(d.valor for d in debitos_mes)

    return ResumoMensal(
        mes_referencia=mes,
        total_custos_fixos=fixos,
        total_custos_variaveis=variaveis,
        total_despesas_variadas=variadas,
        total_recebimentos_previstos=previstos,
        total_recebido=somar(d.valor for d in debitos_mes if d.status == StatusDebito.RECEBIDO),
        total_pendente=somar(d.valor for d in debitos_mes if d.status == StatusDebito.PENDENTE),
        total_atrasado=somar(d.valor for d in atrasados),
        quantidade_atrasados=len(atrasados),
        lucro_esperado=calcular_lucro_esperado(previstos, fixos, variaveis, variadas),
    )
