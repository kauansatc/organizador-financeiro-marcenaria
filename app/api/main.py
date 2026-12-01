"""Aplicação FastAPI: borda HTTP da camada de Aplicação (Etapa 5, design D3/D4).

Execução: `make api` (ou `uvicorn app.api.main:app`). Documentação em /docs.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import Engine

from app.api import rotas_auth, rotas_clientes_debitos, rotas_despesas, rotas_resumo
from app.dominio.erros import Conflito, ErroValidacao, NaoEncontrado
from app.persistencia.db import criar_engine, criar_esquema, fabrica_sessoes


def _configurar_banco(app: FastAPI, engine: Engine) -> None:
    criar_esquema(engine)
    app.state.fabrica_sessoes = fabrica_sessoes(engine)


def criar_app(engine: Engine | None = None) -> FastAPI:
    """`engine=None` usa o banco em arquivo; os testes passam um banco em memória."""

    @asynccontextmanager
    async def ciclo_de_vida(app: FastAPI):
        engine_local = None
        if engine is None:
            engine_local = criar_engine()
            _configurar_banco(app, engine_local)
        try:
            yield
        finally:
            if engine_local is not None:
                engine_local.dispose()

    app = FastAPI(title="Organizador Financeiro para Marcenaria", lifespan=ciclo_de_vida)
    if engine is not None:
        _configurar_banco(app, engine)

    @app.exception_handler(ErroValidacao)
    def _validacao(_: Request, erro: ErroValidacao):
        return JSONResponse({"detail": erro.mensagem, "campo": erro.campo}, status.HTTP_422_UNPROCESSABLE_CONTENT)

    @app.exception_handler(RequestValidationError)
    def _validacao_formato(_: Request, erro: RequestValidationError):
        campos = ", ".join(str(e["loc"][-1]) for e in erro.errors())
        return JSONResponse({"detail": f"Dados inválidos no(s) campo(s): {campos}."}, status.HTTP_422_UNPROCESSABLE_CONTENT)

    @app.exception_handler(NaoEncontrado)
    def _nao_encontrado(_: Request, erro: NaoEncontrado):
        return JSONResponse({"detail": str(erro)}, status.HTTP_404_NOT_FOUND)

    @app.exception_handler(Conflito)
    def _conflito(_: Request, erro: Conflito):
        return JSONResponse({"detail": str(erro)}, status.HTTP_409_CONFLICT)

    app.include_router(rotas_auth.router)
    app.include_router(rotas_despesas.router)
    app.include_router(rotas_clientes_debitos.router)
    app.include_router(rotas_resumo.router)
    return app


app = criar_app()
