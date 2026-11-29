"""Formatação pt-BR usada em todas as telas (design D16). Sem dependência do Streamlit."""

from datetime import date
from decimal import Decimal

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

ROTULOS_CATEGORIA = {
    "CUSTO_FIXO": "Custo fixo",
    "CUSTO_VARIAVEL": "Custo variável",
    "DESPESA_VARIADA": "Despesa variada",
}

ROTULOS_SITUACAO = {
    "PENDENTE": "Pendente",
    "RECEBIDO": "Recebido",
    "ATRASADO": "Atrasado",
}

ROTULOS_PERFIL = {"FINANCEIRO": "Financeiro", "CEO": "CEO"}


def moeda(valor: Decimal | str | int) -> str:
    """`Decimal("1229.55")` -> `"R$ 1.229,55"`; negativos -> `"-R$ 1.229,55"`."""
    v = Decimal(str(valor)).quantize(Decimal("0.01"))
    sinal = "-" if v < 0 else ""
    inteiro, centavos = f"{abs(v):.2f}".split(".")
    milhares = f"{int(inteiro):,}".replace(",", ".")
    return f"{sinal}R$ {milhares},{centavos}"


def moeda_com_sinal(valor: Decimal | str | int) -> str:
    """Variações: `"+R$ 729,55"`, `"-R$ 100,00"`, `"R$ 0,00"`."""
    texto = moeda(valor)
    return f"+{texto}" if Decimal(str(valor)) > 0 else texto


def mes_anterior(mes_referencia: str) -> str:
    """`"2026-01"` -> `"2025-12"`."""
    ano, m = map(int, mes_referencia.split("-"))
    return f"{ano - 1:04d}-12" if m == 1 else f"{ano:04d}-{m - 1:02d}"


def mes(mes_referencia: str) -> str:
    """`"2026-11"` -> `"nov/2026"`."""
    ano, m = mes_referencia.split("-")
    return f"{MESES[int(m) - 1]}/{ano}"


def data(valor: date | str) -> str:
    """`date(2026, 12, 10)` ou `"2026-12-10"` -> `"10/12/2026"`."""
    d = valor if isinstance(valor, date) else date.fromisoformat(valor)
    return d.strftime("%d/%m/%Y")


def mes_iso(d: date) -> str:
    return f"{d.year:04d}-{d.month:02d}"


def opcoes_de_mes(centro: date, antes: int = 12, depois: int = 12) -> list[str]:
    """Lista de meses AAAA-MM ao redor de `centro`, em ordem cronológica."""
    total = centro.year * 12 + (centro.month - 1)
    return [f"{t // 12:04d}-{t % 12 + 1:02d}" for t in range(total - antes, total + depois + 1)]
