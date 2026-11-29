"""Cliente HTTP da API (camada de Apresentação). A UI nunca acessa o banco (D3)."""

import os

import httpx

URL_PADRAO = os.environ.get("ORGANIZADOR_API_URL", "http://localhost:8000")


class ErroAPI(Exception):
    def __init__(self, status: int, mensagem: str):
        super().__init__(mensagem)
        self.status = status
        self.mensagem = mensagem


class ClienteAPI:
    def __init__(self, token: str | None = None, base_url: str = URL_PADRAO, transport=None):
        cabecalhos = {"Authorization": f"Bearer {token}"} if token else {}
        self._http = httpx.Client(base_url=base_url, headers=cabecalhos, timeout=10, transport=transport)

    def _chamar(self, metodo: str, caminho: str, **kwargs):
        try:
            resposta = self._http.request(metodo, caminho, **kwargs)
        except httpx.HTTPError:
            raise ErroAPI(0, "Não foi possível conectar à API. Verifique se ela está em execução.") from None
        if resposta.status_code >= 400:
            try:
                mensagem = resposta.json().get("detail", resposta.text)
            except ValueError:
                mensagem = resposta.text
            raise ErroAPI(resposta.status_code, str(mensagem))
        return None if resposta.status_code == 204 else resposta.json()

    # autenticação
    def login(self, login: str, senha: str) -> dict:
        return self._chamar("POST", "/auth/login", json={"login": login, "senha": senha})

    def logout(self) -> None:
        self._chamar("POST", "/auth/logout")

    def eu(self) -> dict:
        return self._chamar("GET", "/auth/me")

    # lançamentos de despesa
    def listar_lancamentos(self, mes: str, categoria: str | None = None) -> list[dict]:
        params = {"mes": mes} | ({"categoria": categoria} if categoria else {})
        return self._chamar("GET", "/lancamentos", params=params)

    def criar_lancamento(self, dados: dict) -> dict:
        return self._chamar("POST", "/lancamentos", json=dados)

    def editar_lancamento(self, id: int, dados: dict) -> dict:
        return self._chamar("PUT", f"/lancamentos/{id}", json=dados)

    def excluir_lancamento(self, id: int) -> None:
        self._chamar("DELETE", f"/lancamentos/{id}")

    # clientes
    def listar_clientes(self) -> list[dict]:
        return self._chamar("GET", "/clientes")

    def criar_cliente(self, nome: str) -> dict:
        return self._chamar("POST", "/clientes", json={"nome": nome})

    def editar_cliente(self, id: int, nome: str) -> dict:
        return self._chamar("PUT", f"/clientes/{id}", json={"nome": nome})

    def excluir_cliente(self, id: int) -> None:
        self._chamar("DELETE", f"/clientes/{id}")

    # débitos
    def listar_debitos(self, mes: str, cliente_id: int | None = None, status: str | None = None) -> list[dict]:
        params = {"mes": mes}
        if cliente_id is not None:
            params["cliente_id"] = cliente_id
        if status:
            params["status"] = status
        return self._chamar("GET", "/debitos", params=params)

    def listar_atrasados(self, cliente_id: int | None = None) -> list[dict]:
        params = {} if cliente_id is None else {"cliente_id": cliente_id}
        return self._chamar("GET", "/debitos/atrasados", params=params)

    def criar_debito(self, dados: dict) -> dict:
        return self._chamar("POST", "/debitos", json=dados)

    def editar_debito(self, id: int, dados: dict) -> dict:
        return self._chamar("PUT", f"/debitos/{id}", json=dados)

    def alterar_situacao(self, id: int, status: str) -> dict:
        return self._chamar("PATCH", f"/debitos/{id}/situacao", json={"status": status})

    def excluir_debito(self, id: int) -> None:
        self._chamar("DELETE", f"/debitos/{id}")

    # resumo
    def resumo(self, mes: str) -> dict:
        return self._chamar("GET", f"/resumo/{mes}")


def conectar() -> ClienteAPI:
    """Cliente autenticado com o token da sessão atual do Streamlit."""
    import streamlit as st

    return ClienteAPI(st.session_state.get("token"))
