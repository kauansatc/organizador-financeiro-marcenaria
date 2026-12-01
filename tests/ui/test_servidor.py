"""Rotas de login/saída e middleware da sessão por cookie (spec sessao-interface)."""

from unittest import mock

import pytest
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.responses import PlainTextResponse
from starlette.routing import Route
from starlette.testclient import TestClient

from ui import sessao_web
from ui.cliente_api import ErroAPI

HTML = {"accept": "text/html"}


@pytest.fixture
def api_falsa():
    falsa = mock.Mock()
    falsa.login.return_value = {"token": "tok-123", "usuario": {"perfil": "FINANCEIRO"}}
    with mock.patch.object(sessao_web, "_api", return_value=falsa) as fabrica:
        falsa.fabrica = fabrica
        yield falsa


@pytest.fixture
def cliente():
    # "/" faz o papel do app Streamlit
    app = Starlette(
        routes=[*sessao_web.ROTAS, Route("/", lambda r: PlainTextResponse("APP"))],
        middleware=[Middleware(sessao_web.ExigeSessao)],
    )
    return TestClient(app, follow_redirects=False)


def test_sem_cookie_vai_para_entrar(cliente):
    resposta = cliente.get("/", headers=HTML)
    assert resposta.status_code == 303
    assert resposta.headers["location"] == "/entrar"


def test_arquivos_e_rotas_livres_nao_exigem_cookie(cliente):
    assert cliente.get("/entrar", headers=HTML).status_code == 200
    assert cliente.get("/", headers={"accept": "application/json"}).text == "APP"


def test_pagina_de_entrada(cliente):
    corpo = cliente.get("/entrar").text
    assert 'lang="pt-BR"' in corpo
    assert '<label for="login">Login</label>' in corpo
    assert 'type="password"' in corpo


def test_login_valido_grava_cookie_httponly(cliente, api_falsa):
    resposta = cliente.post("/entrar", data={"login": "financeiro", "senha": "financeiro123"})
    assert resposta.status_code == 303
    assert resposta.headers["location"] == "/"
    api_falsa.login.assert_called_once_with("financeiro", "financeiro123")
    cookie = resposta.headers["set-cookie"]
    assert cookie.startswith(f"{sessao_web.COOKIE}=tok-123;")
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert "Max-Age=28800" in cookie
    assert "Secure" not in cookie
    # com o cookie, a interface abre
    assert cliente.get("/", headers=HTML).text == "APP"


def test_cookie_seguro_por_variavel(cliente, api_falsa, monkeypatch):
    monkeypatch.setenv("ORGANIZADOR_COOKIE_SEGURO", "1")
    resposta = cliente.post("/entrar", data={"login": "financeiro", "senha": "x"})
    assert "Secure" in resposta.headers["set-cookie"]


def test_login_invalido_mostra_erro_e_preserva_login(cliente, api_falsa):
    api_falsa.login.side_effect = ErroAPI(401, "Login ou senha inválidos.")
    resposta = cliente.post("/entrar", data={"login": "financ<eiro", "senha": "errada"})
    assert resposta.status_code == 200
    assert "Login ou senha inválidos." in resposta.text
    assert 'value="financ&lt;eiro"' in resposta.text  # preservado e escapado
    assert "set-cookie" not in resposta.headers


def test_sair_encerra_na_api_e_apaga_cookie(cliente, api_falsa):
    cliente.cookies.set(sessao_web.COOKIE, "tok-123")
    resposta = cliente.get("/sair")
    assert resposta.status_code == 303
    assert resposta.headers["location"] == "/entrar"
    api_falsa.fabrica.assert_called_with("tok-123")
    api_falsa.logout.assert_called_once()
    assert f'{sessao_web.COOKIE}=""' in resposta.headers["set-cookie"]
    assert "Max-Age=0" in resposta.headers["set-cookie"]


def test_sair_com_sessao_ja_invalida(cliente, api_falsa):
    api_falsa.logout.side_effect = ErroAPI(401, "Sessão expirada.")
    cliente.cookies.set(sessao_web.COOKIE, "velho")
    assert cliente.get("/sair").status_code == 303


def test_login_com_bytes_invalidos_nao_quebra(cliente, api_falsa):
    api_falsa.login.side_effect = ErroAPI(401, "Login ou senha inválidos.")
    resposta = cliente.post("/entrar", content=b"login=abc\xff&senha=123")
    assert resposta.status_code == 200
    assert "Login ou senha inválidos." in resposta.text


# ------------------------------------------- identidade visual (spec identidade-visual)
import tomllib
from pathlib import Path

TEMA = tomllib.loads((Path(__file__).resolve().parents[2] / ".streamlit" / "config.toml").read_text())["theme"]


def _luminancia(cor: str) -> float:
    canais = [int(cor.lstrip("#")[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = (c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in canais)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a: str, b: str) -> float:
    """Razão de contraste da WCAG 2.1."""
    la, lb = sorted((_luminancia(a), _luminancia(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def test_entrada_usa_as_cores_do_tema():
    c = sessao_web.CORES
    assert c["fundo"] == TEMA["backgroundColor"]
    assert c["fundo_secundario"] == TEMA["secondaryBackgroundColor"]
    assert c["texto"] == TEMA["textColor"]
    assert c["borda"] == TEMA["borderColor"]
    assert c["acento"] == TEMA["primaryColor"]
    assert c["vermelho"] == TEMA["redColor"]


@pytest.mark.parametrize(
    "texto, fundo",
    [
        ("textColor", "backgroundColor"),
        ("textColor", "secondaryBackgroundColor"),
        ("#FFFFFF", "primaryColor"),  # texto do botão principal
        ("greenColor", "backgroundColor"),
        ("redColor", "backgroundColor"),
    ],
)
def test_contraste_minimo(texto, fundo):
    cor = lambda nome: nome if nome.startswith("#") else TEMA[nome]
    assert contraste(cor(texto), cor(fundo)) >= 4.5


def test_texto_secundario_da_entrada_legivel():
    assert contraste(sessao_web.TEXTO_SECUNDARIO, sessao_web.CORES["fundo"]) >= 4.5


def test_fontes_locais_sem_cookie(cliente):
    resposta = cliente.get("/fontes/IBMPlexSans-Regular.woff2")
    assert resposta.status_code == 200
    assert resposta.headers["content-type"] == "font/woff2"
    urls = [f["url"] for f in TEMA["fontFaces"]]
    assert all(u.startswith("/fontes/") for u in urls)  # nada de domínio externo
    for u in urls:
        assert cliente.get(u).status_code == 200


def test_pagina_de_entrada_usa_fonte_local(cliente):
    corpo = cliente.get("/entrar").text
    assert 'url("/fontes/IBMPlexSans-Regular.woff2")' in corpo
    assert "http" not in corpo.split("<style>")[1].split("</style>")[0]
    assert sessao_web.CORES["acento"] in corpo
