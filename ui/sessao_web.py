"""Sessão do navegador por cookie HttpOnly (design U1/U2 da change melhorar-ux-interface).

O script do Streamlit roda sobre WebSocket e não consegue gravar cookies. Por isso o
login e a saída são rotas HTTP comuns, montadas no mesmo servidor por `ui/servidor.py`:

    GET  /entrar   página de login (HTML simples, sem Streamlit)
    POST /entrar   valida na API; se ok, grava o cookie e redireciona para "/"
    GET  /sair     encerra a sessão na API, apaga o cookie e volta para /entrar

O script (`ui/app.py`) só lê o cookie via `st.context.cookies`. A API continua sendo a
única fonte de verdade: o cookie guarda o mesmo token opaco que ela emitiu (D7).
"""

import html
import os
from pathlib import Path
from urllib.parse import parse_qs

from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from ui.cliente_api import ClienteAPI, ErroAPI

COOKIE = "organizador_sessao"
DURACAO_SEGUNDOS = 8 * 60 * 60  # igual à validade da sessão na API (D7)
FONTES = Path(__file__).resolve().parent / "static" / "fontes"

# Mesmas cores do [theme] de .streamlit/config.toml (design V4); um teste confere.
CORES = {
    "fundo": "#FFFFFF",  # backgroundColor
    "fundo_secundario": "#F3F4F6",  # secondaryBackgroundColor
    "texto": "#1C2024",  # textColor
    "borda": "#D5D9DE",  # borderColor
    "acento": "#2B5A85",  # primaryColor
    "vermelho": "#B3261E",  # redColor
}
TEXTO_SECUNDARIO = "#5B6470"


def _api(token: str | None = None) -> ClienteAPI:
    """Ponto único de criação do cliente da API (os testes substituem esta função)."""
    return ClienteAPI(token)


def _cookie_seguro() -> bool:
    """Ligar com ORGANIZADOR_COOKIE_SEGURO=1 quando a interface estiver atrás de HTTPS."""
    return os.environ.get("ORGANIZADOR_COOKIE_SEGURO") == "1"


# ------------------------------------------------------------- página HTML
_PAGINA = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Entrar · Organizador financeiro</title>
<style>
  @font-face {{ font-family: "IBM Plex Sans"; font-weight: 400; font-display: swap;
               src: url("/fontes/IBMPlexSans-Regular.woff2") format("woff2"); }}
  @font-face {{ font-family: "IBM Plex Sans"; font-weight: 600; font-display: swap;
               src: url("/fontes/IBMPlexSans-SemiBold.woff2") format("woff2"); }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; min-height: 100vh; display: grid; place-items: center; padding: 1rem;
         background: {fundo}; color: {texto}; font-family: "IBM Plex Sans", system-ui, sans-serif; }}
  main {{ width: 100%; max-width: 360px; }}
  h1 {{ font-size: 1.5rem; font-weight: 600; margin: 0 0 .25rem; }}
  p.sub {{ margin: 0 0 1.5rem; color: {secundario}; font-size: .9rem; }}
  label {{ display: block; font-size: .875rem; margin: 0 0 .35rem; }}
  input {{ width: 100%; padding: .55rem .7rem; margin: 0 0 1rem; font: inherit; color: inherit;
          background: {fundo_secundario}; border: 1px solid {borda}; border-radius: .25rem; }}
  input:focus {{ outline: 2px solid {acento}; outline-offset: 1px; }}
  button {{ width: 100%; padding: .6rem; font: inherit; font-weight: 600; color: #fff; background: {acento};
           border: 0; border-radius: .25rem; cursor: pointer; }}
  button:hover, button:focus-visible {{ filter: brightness(.9); }}
  .erro {{ margin: 1rem 0 0; color: {vermelho}; font-size: .9rem; }}
</style>
</head>
<body>
<main>
  <h1>Organizador financeiro</h1>
  <p class="sub">Entre com seu login da marcenaria.</p>
  <form method="post" action="/entrar">
    <label for="login">Login</label>
    <input id="login" name="login" autocomplete="username" required value="{login}" {foco_login}>
    <label for="senha">Senha</label>
    <input id="senha" name="senha" type="password" autocomplete="current-password" required {foco_senha}>
    <button type="submit">Entrar</button>
    {erro}
  </form>
</main>
</body>
</html>"""


def pagina_entrar(login: str = "", erro: str | None = None) -> str:
    return _PAGINA.format(
        login=html.escape(login),
        **CORES,
        secundario=TEXTO_SECUNDARIO,
        erro=f'<p class="erro" role="alert">{html.escape(erro)}</p>' if erro else "",
        # foco no campo que o usuário precisa preencher a seguir
        foco_login="" if login else "autofocus",
        foco_senha="autofocus" if login else "",
    )


# ------------------------------------------------------------------ rotas
async def entrar(request: Request):
    if request.method == "GET":
        return HTMLResponse(pagina_entrar())

    campos = parse_qs((await request.body()).decode("utf-8", errors="replace"))
    login = campos.get("login", [""])[0]
    senha = campos.get("senha", [""])[0]
    try:
        resposta = await run_in_threadpool(lambda: _api().login(login, senha))
    except ErroAPI as erro:
        return HTMLResponse(pagina_entrar(login, erro.mensagem), status_code=200)

    destino = RedirectResponse("/", status_code=303)
    destino.set_cookie(
        COOKIE,
        resposta["token"],
        max_age=DURACAO_SEGUNDOS,
        httponly=True,  # JavaScript da página não lê o token
        samesite="lax",
        secure=_cookie_seguro(),
        path="/",
    )
    return destino


async def sair(request: Request):
    token = request.cookies.get(COOKIE)
    if token:
        try:
            await run_in_threadpool(lambda: _api(token).logout())
        except ErroAPI:
            pass  # sessão já inválida na API: basta apagar o cookie
    destino = RedirectResponse("/entrar", status_code=303)
    destino.delete_cookie(COOKIE, path="/", httponly=True, samesite="lax", secure=_cookie_seguro())
    return destino


ROTAS = [
    Route("/entrar", entrar, methods=["GET", "POST"]),
    Route("/sair", sair, methods=["GET"]),
    # fontes do tema (design V3): usadas por /entrar e pelo [[theme.fontFaces]] do Streamlit
    Mount("/fontes", StaticFiles(directory=FONTES), name="fontes"),
]


# -------------------------------------------------------------- middleware
class ExigeSessao:
    """Página HTML pedida sem o cookie de sessão vai para /entrar.

    Só afeta requisições GET que pedem HTML (abrir/recarregar a interface). Arquivos
    estáticos, o WebSocket e as próprias rotas passam direto. É só um atalho de
    navegação: quem valida a sessão de verdade é a API.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["method"] == "GET":
            request = Request(scope)
            pede_html = "text/html" in request.headers.get("accept", "")
            livre = request.url.path in ("/entrar", "/sair") or request.url.path.startswith("/_stcore")
            if pede_html and not livre and COOKIE not in request.cookies:
                await RedirectResponse("/entrar", status_code=303)(scope, receive, send)
                return
        await self.app(scope, receive, send)
