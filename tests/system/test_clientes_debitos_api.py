import pytest


@pytest.fixture
def cliente(api, financeiro):
    return api.post("/clientes", json={"nome": "Móveis Silva"}, headers=financeiro).json()


def debito(cliente_id, **campos):
    return {"cliente_id": cliente_id, "descricao": "Armário planejado", "valor": "4000.00", "previsao_pagamento": "2026-12-10", **campos}


def test_cadastro_e_edicao_de_cliente(api, financeiro, cliente):
    assert cliente["nome"] == "Móveis Silva"
    resposta = api.put(f"/clientes/{cliente['id']}", json={"nome": "Móveis Silva Ltda"}, headers=financeiro)
    assert resposta.json()["nome"] == "Móveis Silva Ltda"
    assert [c["nome"] for c in api.get("/clientes", headers=financeiro).json()] == ["Móveis Silva Ltda"]


def test_cliente_sem_nome_422(api, financeiro):
    assert api.post("/clientes", json={"nome": "  "}, headers=financeiro).status_code == 422


def test_ct02_cadastrar_debito_cliente_existente(api, financeiro, cliente):
    resposta = api.post("/debitos", json=debito(cliente["id"]), headers=financeiro)
    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["status"] == "PENDENTE"
    assert corpo["cliente_nome"] == "Móveis Silva"
    assert corpo["mes_referencia"] == "2026-12"
    lista = api.get("/debitos", params={"mes": "2026-12"}, headers=financeiro).json()
    assert [d["id"] for d in lista] == [corpo["id"]]


def test_debito_com_cliente_inexistente_422(api, financeiro):
    resposta = api.post("/debitos", json=debito(999), headers=financeiro)
    assert resposta.status_code == 422
    assert resposta.json()["campo"] == "cliente_id"


@pytest.mark.parametrize(
    "campos",
    [{"descricao": ""}, {"previsao_pagamento": None}, {"valor": "0"}, {"valor": "-1"}, {"valor": "1.001"}, {"cliente_id": None}],
)
def test_debito_campos_invalidos_422(api, financeiro, cliente, campos):
    corpo = {**debito(cliente["id"]), **campos}
    assert api.post("/debitos", json=corpo, headers=financeiro).status_code == 422


def test_ct03_marcar_recebido_e_desfazer(api, financeiro, cliente):
    id = api.post("/debitos", json=debito(cliente["id"]), headers=financeiro).json()["id"]
    resposta = api.patch(f"/debitos/{id}/situacao", json={"status": "RECEBIDO"}, headers=financeiro)
    assert resposta.json()["status"] == "RECEBIDO"
    lista = api.get("/debitos", params={"mes": "2026-12"}, headers=financeiro).json()
    assert lista[0]["status"] == "RECEBIDO"
    resposta = api.patch(f"/debitos/{id}/situacao", json={"status": "PENDENTE"}, headers=financeiro)
    assert resposta.json()["status"] == "PENDENTE"


def test_status_parcial_422(api, financeiro, cliente):
    id = api.post("/debitos", json=debito(cliente["id"]), headers=financeiro).json()["id"]
    assert api.patch(f"/debitos/{id}/situacao", json={"status": "PARCIAL"}, headers=financeiro).status_code == 422


def test_atraso_calculado(api, financeiro, cliente):
    # HOJE nos testes = 2026-11-28
    api.post("/debitos", json=debito(cliente["id"], previsao_pagamento="2026-11-10"), headers=financeiro)
    api.post("/debitos", json=debito(cliente["id"], previsao_pagamento="2026-11-28"), headers=financeiro)
    lista = api.get("/debitos", params={"mes": "2026-11"}, headers=financeiro).json()
    assert [(d["previsao_pagamento"], d["atrasado"], d["status"]) for d in lista] == [
        ("2026-11-10", True, "PENDENTE"),
        ("2026-11-28", False, "PENDENTE"),
    ]


def test_filtros_por_cliente_e_situacao(api, financeiro, cliente):
    outro = api.post("/clientes", json={"nome": "Maria Souza"}, headers=financeiro).json()
    api.post("/debitos", json=debito(cliente["id"]), headers=financeiro)
    id = api.post("/debitos", json=debito(outro["id"]), headers=financeiro).json()["id"]
    api.patch(f"/debitos/{id}/situacao", json={"status": "RECEBIDO"}, headers=financeiro)
    por_cliente = api.get("/debitos", params={"mes": "2026-12", "cliente_id": cliente["id"]}, headers=financeiro).json()
    assert [d["cliente_nome"] for d in por_cliente] == ["Móveis Silva"]
    recebidos = api.get("/debitos", params={"mes": "2026-12", "status": "RECEBIDO"}, headers=financeiro).json()
    assert [d["cliente_nome"] for d in recebidos] == ["Maria Souza"]


def test_mudanca_de_previsao_troca_de_mes(api, financeiro, cliente):
    id = api.post("/debitos", json=debito(cliente["id"]), headers=financeiro).json()["id"]
    api.put(f"/debitos/{id}", json=debito(cliente["id"], previsao_pagamento="2027-01-05"), headers=financeiro)
    assert api.get("/debitos", params={"mes": "2026-12"}, headers=financeiro).json() == []
    assert [d["id"] for d in api.get("/debitos", params={"mes": "2027-01"}, headers=financeiro).json()] == [id]


def test_edicao_preserva_situacao(api, financeiro, cliente):
    id = api.post("/debitos", json=debito(cliente["id"]), headers=financeiro).json()["id"]
    api.patch(f"/debitos/{id}/situacao", json={"status": "RECEBIDO"}, headers=financeiro)
    resposta = api.put(f"/debitos/{id}", json=debito(cliente["id"], valor="4500.00"), headers=financeiro)
    assert resposta.json()["valor"] == "4500.00"
    assert resposta.json()["status"] == "RECEBIDO"


def test_exclusao_de_cliente_com_debito_409(api, financeiro, cliente):
    api.post("/debitos", json=debito(cliente["id"]), headers=financeiro)
    resposta = api.delete(f"/clientes/{cliente['id']}", headers=financeiro)
    assert resposta.status_code == 409
    assert "possui débitos" in resposta.json()["detail"]
    assert len(api.get("/clientes", headers=financeiro).json()) == 1


def test_exclusao_de_cliente_sem_debito(api, financeiro, cliente):
    assert api.delete(f"/clientes/{cliente['id']}", headers=financeiro).status_code == 204
    assert api.get("/clientes", headers=financeiro).json() == []


def test_excluir_debito(api, financeiro, cliente):
    id = api.post("/debitos", json=debito(cliente["id"]), headers=financeiro).json()["id"]
    assert api.delete(f"/debitos/{id}", headers=financeiro).status_code == 204
    assert api.get(f"/debitos/{id}", headers=financeiro).status_code == 404


def test_inexistentes_404(api, financeiro):
    assert api.put("/clientes/999", json={"nome": "X"}, headers=financeiro).status_code == 404
    assert api.put("/clientes/999", json={"nome": ""}, headers=financeiro).status_code == 404
    assert api.delete("/clientes/999", headers=financeiro).status_code == 404
    assert api.patch("/debitos/999/situacao", json={"status": "RECEBIDO"}, headers=financeiro).status_code == 404
    assert api.delete("/debitos/999", headers=financeiro).status_code == 404


def test_ceo_403(api, ceo):
    assert api.get("/clientes", headers=ceo).status_code == 403
    assert api.post("/clientes", json={"nome": "X"}, headers=ceo).status_code == 403
    assert api.get("/debitos", params={"mes": "2026-12"}, headers=ceo).status_code == 403
    assert api.patch("/debitos/1/situacao", json={"status": "RECEBIDO"}, headers=ceo).status_code == 403


def test_atrasados_de_todos_os_meses(api, financeiro, ceo, cliente):
    # `hoje` fixo em 28/11/2026 (tests/system/conftest.py)
    criar = lambda **c: api.post("/debitos", json=debito(cliente["id"], **c), headers=financeiro).json()
    outubro = criar(descricao="Outubro", previsao_pagamento="2026-10-10")
    criar(descricao="Hoje", previsao_pagamento="2026-11-28")
    recebido = criar(descricao="Recebido", previsao_pagamento="2026-09-01")
    api.patch(f"/debitos/{recebido['id']}/situacao", json={"status": "RECEBIDO"}, headers=financeiro)

    resposta = api.get("/debitos/atrasados", headers=financeiro)
    assert resposta.status_code == 200
    assert [(d["id"], d["atrasado"], d["mes_referencia"]) for d in resposta.json()] == [(outubro["id"], True, "2026-10")]
    assert api.get("/debitos/atrasados", params={"cliente_id": 999}, headers=financeiro).json() == []

    assert api.get("/debitos/atrasados", headers=ceo).status_code == 403
    assert api.get("/debitos/atrasados").status_code == 401
