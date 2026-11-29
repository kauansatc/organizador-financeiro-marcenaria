import pytest

ALUGUEL = {"categoria": "CUSTO_FIXO", "descricao": "Aluguel", "valor": "2500.00", "mes_referencia": "2026-11"}


def criar(api, cab, **campos):
    return api.post("/lancamentos", json={**ALUGUEL, **campos}, headers=cab)


def test_ct01_cadastrar_custo_fixo(api, financeiro):
    resposta = criar(api, financeiro)
    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["id"] > 0
    assert corpo["valor"] == "2500.00"
    lista = api.get("/lancamentos", params={"mes": "2026-11"}, headers=financeiro).json()
    assert [l["descricao"] for l in lista] == ["Aluguel"]


@pytest.mark.parametrize("categoria", ["CUSTO_FIXO", "CUSTO_VARIAVEL", "DESPESA_VARIADA"])
def test_cadastro_nas_tres_categorias(api, financeiro, categoria):
    assert criar(api, financeiro, categoria=categoria).json()["categoria"] == categoria


@pytest.mark.parametrize("campo", ["descricao", "valor", "mes_referencia", "categoria"])
def test_campo_ausente_422(api, financeiro, campo):
    resposta = criar(api, financeiro, **{campo: None})
    assert resposta.status_code == 422
    assert resposta.json()["campo"] == campo


def test_def01_valor_negativo_422(api, financeiro):
    resposta = criar(api, financeiro, categoria="CUSTO_VARIAVEL", valor="-10.00")
    assert resposta.status_code == 422
    assert api.get("/lancamentos", params={"mes": "2026-11"}, headers=financeiro).json() == []


def test_filtro_por_categoria(api, financeiro):
    criar(api, financeiro)
    criar(api, financeiro, categoria="CUSTO_VARIAVEL", descricao="Madeira")
    lista = api.get("/lancamentos", params={"mes": "2026-11", "categoria": "CUSTO_FIXO"}, headers=financeiro).json()
    assert [l["descricao"] for l in lista] == ["Aluguel"]


def test_editar_valor(api, financeiro):
    id = criar(api, financeiro, valor="100.00").json()["id"]
    resposta = api.put(f"/lancamentos/{id}", json={**ALUGUEL, "valor": "150.00"}, headers=financeiro)
    assert resposta.status_code == 200
    assert resposta.json()["valor"] == "150.00"


def test_edicao_invalida_preserva_dados(api, financeiro):
    id = criar(api, financeiro, valor="100.00").json()["id"]
    resposta = api.put(f"/lancamentos/{id}", json={**ALUGUEL, "valor": "-5"}, headers=financeiro)
    assert resposta.status_code == 422
    assert api.get(f"/lancamentos/{id}", headers=financeiro).json()["valor"] == "100.00"


def test_registro_inexistente_404(api, financeiro):
    assert api.put("/lancamentos/999", json=ALUGUEL, headers=financeiro).status_code == 404
    assert api.delete("/lancamentos/999", headers=financeiro).status_code == 404
    assert api.get("/lancamentos/999", headers=financeiro).status_code == 404


def test_excluir(api, financeiro):
    id = criar(api, financeiro).json()["id"]
    assert api.delete(f"/lancamentos/{id}", headers=financeiro).status_code == 204
    assert api.get(f"/lancamentos/{id}", headers=financeiro).status_code == 404


def test_ceo_nao_acessa_lancamentos(api, ceo):
    assert criar(api, ceo).status_code == 403
    assert api.get("/lancamentos", params={"mes": "2026-11"}, headers=ceo).status_code == 403
    assert api.delete("/lancamentos/1", headers=ceo).status_code == 403


def test_sem_login_401(api):
    assert api.get("/lancamentos", params={"mes": "2026-11"}).status_code == 401
