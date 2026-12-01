def test_login_e_me(api, financeiro):
    resposta = api.get("/auth/me", headers=financeiro)
    assert resposta.status_code == 200
    assert resposta.json()["perfil"] == "FINANCEIRO"


def test_login_invalido_401_mensagem_generica(api):
    resposta = api.post("/auth/login", json={"login": "financeiro", "senha": "errada"})
    assert resposta.status_code == 401
    assert resposta.json()["detail"] == "Login ou senha inválidos."


def test_sem_token_401(api):
    assert api.get("/auth/me").status_code == 401


def test_token_invalido_401(api):
    assert api.get("/auth/me", headers={"Authorization": "Bearer inventado"}).status_code == 401


def test_logout_invalida_sessao(api, financeiro):
    assert api.post("/auth/logout", headers=financeiro).status_code == 204
    assert api.get("/auth/me", headers=financeiro).status_code == 401


def test_login_senha_muito_longa_retorna_401(api):
    resposta = api.post("/auth/login", json={"login": "financeiro", "senha": "a" * 100})
    assert resposta.status_code == 401
    assert resposta.json()["detail"] == "Login ou senha inválidos."
