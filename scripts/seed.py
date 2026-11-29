"""Provisionamento de usuários e dados de demonstração (design D13).

Uso:
    python -m scripts.seed            # cria o esquema e os usuários que faltarem
    python -m scripts.seed --demo     # apaga o banco e recria com dados de exemplo

Senhas: variáveis ORGANIZADOR_SENHA_FINANCEIRO e ORGANIZADOR_SENHA_CEO.
Sem elas, usam-se as senhas de demonstração documentadas no README.
"""

import argparse
import os
from datetime import date

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.aplicacao.autenticacao import ServicoAutenticacao
from app.dominio.debitos import StatusDebito, validar_debito
from app.dominio.despesas import validar_lancamento
from app.dominio.usuarios import Perfil
from app.persistencia.db import Base, criar_engine, criar_esquema, fabrica_sessoes
from app.persistencia.repositorios import ClienteRepo, DebitoRepo, DespesaRepo

SENHA_DEMO_FINANCEIRO = "financeiro123"
SENHA_DEMO_CEO = "ceo123"


def criar_usuarios(sessao: Session) -> list[str]:
    auth = ServicoAutenticacao(sessao)
    usuarios = [
        ("Responsável financeiro", "financeiro", "ORGANIZADOR_SENHA_FINANCEIRO", SENHA_DEMO_FINANCEIRO, Perfil.FINANCEIRO),
        ("CEO", "ceo", "ORGANIZADOR_SENHA_CEO", SENHA_DEMO_CEO, Perfil.CEO),
    ]
    criados = []
    for nome, login, variavel, padrao, perfil in usuarios:
        if auth.criar_usuario(nome, login, os.environ.get(variavel, padrao), perfil):
            criados.append(login)
    return criados


def _mes(hoje: date, deslocamento: int) -> tuple[int, int]:
    total = hoje.year * 12 + hoje.month - 1 + deslocamento
    return total // 12, total % 12 + 1


def carregar_demo(sessao: Session, hoje: date) -> None:
    """Dados do mês corrente e do seguinte, para o resumo abrir já preenchido."""
    despesas = DespesaRepo(sessao)
    for deslocamento in (0, 1):
        ano, m = _mes(hoje, deslocamento)
        mes = f"{ano:04d}-{m:02d}"
        for categoria, descricao, valor in [
            ("CUSTO_FIXO", "Aluguel do galpão", "2500.00"),
            ("CUSTO_FIXO", "Energia elétrica", "300.00"),
            ("CUSTO_VARIAVEL", "Chapas de MDF", "820.45"),
            ("DESPESA_VARIADA", "Conserto da serra circular", "150.00"),
        ]:
            despesas.criar(validar_lancamento(categoria, descricao, valor, mes))

    clientes = ClienteRepo(sessao)
    silva, _ = clientes.criar("Móveis Silva")
    souza, _ = clientes.criar("Maria Souza")
    debitos = DebitoRepo(sessao)
    ano, m = _mes(hoje, 0)
    recebido = validar_debito(silva, "Mesa de jantar", "1000.00", date(ano, m, 1))
    recebido.status = StatusDebito.RECEBIDO
    debitos.criar(recebido)
    debitos.criar(validar_debito(silva, "Armário planejado", "4000.00", date(ano, m, 28)))
    debitos.criar(validar_debito(souza, "Cadeiras (4 un.)", "500.00", date(ano, m, 1)))
    ano, m = _mes(hoje, 1)
    debitos.criar(validar_debito(souza, "Estante de livros", "1800.00", date(ano, m, 15)))


def executar(engine: Engine, demo: bool = False, hoje: date | None = None) -> list[str]:
    if demo:
        Base.metadata.drop_all(engine)
    criar_esquema(engine)
    with fabrica_sessoes(engine)() as sessao:
        criados = criar_usuarios(sessao)
        if demo:
            carregar_demo(sessao, hoje or date.today())
    return criados


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--demo", action="store_true", help="recria o banco com dados de exemplo")
    args = parser.parse_args()
    criados = executar(criar_engine(), demo=args.demo)
    print(f"Usuários criados: {', '.join(criados) or 'nenhum (já existiam)'}")
    if args.demo:
        print("Dados de demonstração carregados.")


if __name__ == "__main__":
    main()
