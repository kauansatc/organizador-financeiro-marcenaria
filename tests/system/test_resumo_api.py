import pytest


def lancar(api, cab, categoria, descricao, valor, mes="2026-11"):
    r = api.post("/lancamentos", json={"categoria": categoria, "descricao": descricao, "valor": valor, "mes_referencia": mes}, headers=cab)
    assert r.status_code == 201, r.text
    return r.json()["id"]


def debitar(api, cab, cliente_id, valor, previsao):
    r = api.post("/debitos", json={"cliente_id": cliente_id, "descricao": "Móvel", "valor": valor, "previsao_pagamento": previsao}, headers=cab)
    assert r.status_code == 201, r.text
    return r.json()["id"]


@pytest.fixture
def mes_ct04(api, financeiro):
    lancar(api, financeiro, "CUSTO_FIXO", "Aluguel", "2500.00")
    lancar(api, financeiro, "CUSTO_FIXO", "Energia", "300.00")
    variavel = lancar(api, financeiro, "CUSTO_VARIAVEL", "MDF", "820.45")
    lancar(api, financeiro, "DESPESA_VARIADA", "Conserto", "150.00")
    lancar(api, financeiro, "CUSTO_FIXO", "Aluguel outubro", "2500.00", mes="2026-10")
    cliente = api.post("/clientes", json={"nome": "Móveis Silva"}, headers=financeiro).json()["id"]
    recebido = debitar(api, financeiro, cliente, "1000.00", "2026-11-05")
    api.patch(f"/debitos/{recebido}/situacao", json={"status": "RECEBIDO"}, headers=financeiro)
    pendente = debitar(api, financeiro, cliente, "4000.00", "2026-11-30")
    return {"variavel": variavel, "pendente": pendente}


def test_ct04_resumo_totais(api, financeiro, mes_ct04):
    r = api.get("/resumo/2026-11", headers=financeiro).json()
    assert r["total_custos_fixos"] == "2800.00"
    assert r["total_custos_variaveis"] == "820.45"
    assert r["total_despesas_variadas"] == "150.00"
    assert r["total_recebimentos_previstos"] == "5000.00"
    assert (r["total_recebido"], r["total_pendente"]) == ("1000.00", "4000.00")
    assert r["lucro_esperado"] == "1229.55"
    assert r["formula_provisoria"] is True
    assert "recebimentos previstos" in r["formula_lucro"]


def test_ct03_situacao_reflete_no_resumo(api, financeiro, mes_ct04):
    api.patch(f"/debitos/{mes_ct04['pendente']}/situacao", json={"status": "RECEBIDO"}, headers=financeiro)
    r = api.get("/resumo/2026-11", headers=financeiro).json()
    assert r["total_recebimentos_previstos"] == "5000.00"
    assert (r["total_recebido"], r["total_pendente"]) == ("5000.00", "0.00")
    assert r["lucro_esperado"] == "1229.55"


def test_ct05_exclusao_recalcula_resumo(api, financeiro, mes_ct04):
    assert api.delete(f"/lancamentos/{mes_ct04['variavel']}", headers=financeiro).status_code == 204
    r = api.get("/resumo/2026-11", headers=financeiro).json()
    assert r["total_custos_variaveis"] == "0.00"
    assert r["lucro_esperado"] == "2050.00"


def test_atrasados_no_resumo(api, financeiro):
    cliente = api.post("/clientes", json={"nome": "A"}, headers=financeiro).json()["id"]
    debitar(api, financeiro, cliente, "500.00", "2026-11-10")  # HOJE = 2026-11-28
    r = api.get("/resumo/2026-11", headers=financeiro).json()
    assert (r["total_atrasado"], r["quantidade_atrasados"]) == ("500.00", 1)


def test_lucro_negativo(api, financeiro):
    lancar(api, financeiro, "CUSTO_FIXO", "Aluguel", "2500.00")
    assert api.get("/resumo/2026-11", headers=financeiro).json()["lucro_esperado"] == "-2500.00"


def test_mes_vazio_zerado(api, financeiro):
    r = api.get("/resumo/2030-01", headers=financeiro).json()
    assert {r[k] for k in r if k.startswith("total_") or k == "lucro_esperado"} == {"0.00"}


def test_ceo_ve_resumo(api, ceo, mes_ct04):
    r = api.get("/resumo/2026-11", headers=ceo)
    assert r.status_code == 200
    assert r.json()["lucro_esperado"] == "1229.55"


def test_mes_invalido_422(api, financeiro):
    assert api.get("/resumo/2026-13", headers=financeiro).status_code == 422


def test_resumo_sem_login_401(api):
    assert api.get("/resumo/2026-11").status_code == 401
