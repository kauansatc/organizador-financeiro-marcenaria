from datetime import datetime, timedelta

import pytest

from app.aplicacao.autenticacao import DURACAO_SESSAO, ServicoAutenticacao
from app.dominio.erros import NaoAutenticado
from app.dominio.usuarios import Perfil
from app.persistencia.modelos import SessaoModelo, UsuarioModelo

INICIO = datetime(2026, 11, 28, 9, 0)


class Relogio:
    def __init__(self):
        self.agora = INICIO

    def __call__(self):
        return self.agora


@pytest.fixture
def relogio():
    return Relogio()


@pytest.fixture
def auth(db_session, relogio):
    servico = ServicoAutenticacao(db_session, relogio)
    servico.criar_usuario("Fulano", "financeiro", "segredo123", Perfil.FINANCEIRO)
    return servico


def test_login_valido_cria_sessao(auth):
    token, usuario = auth.login("financeiro", "segredo123")
    assert usuario.perfil is Perfil.FINANCEIRO
    assert auth.usuario_da_sessao(token).login == "financeiro"


@pytest.mark.parametrize(("login", "senha"), [("financeiro", "errada"), ("inexistente", "segredo123")])
def test_login_invalido_tem_mensagem_generica(auth, login, senha):
    with pytest.raises(NaoAutenticado, match="^Login ou senha inválidos.$"):
        auth.login(login, senha)


def test_sessao_expira(auth, relogio):
    token, _ = auth.login("financeiro", "segredo123")
    relogio.agora = INICIO + DURACAO_SESSAO - timedelta(seconds=1)
    assert auth.usuario_da_sessao(token) is not None
    relogio.agora = INICIO + DURACAO_SESSAO
    assert auth.usuario_da_sessao(token) is None


def test_logout_invalida_token(auth):
    token, _ = auth.login("financeiro", "segredo123")
    auth.logout(token)
    assert auth.usuario_da_sessao(token) is None


def test_senha_persistida_nao_e_texto_puro(auth, db_session):
    guardado = db_session.query(UsuarioModelo).one().senha_hash
    assert guardado != "segredo123"
    assert guardado.startswith("$2b$")


def test_nao_duplica_login(auth):
    assert auth.criar_usuario("Outro", "financeiro", "x", Perfil.CEO) is None


def test_login_com_senha_maior_que_limite_bcrypt_falha_sem_erro_500(auth):
    with pytest.raises(NaoAutenticado, match="^Login ou senha inválidos.$"):
        auth.login("financeiro", "a" * 80)


def test_login_limpa_sessoes_expiradas(auth, relogio, db_session):
    auth.login("financeiro", "segredo123")
    relogio.agora = INICIO + DURACAO_SESSAO
    auth.login("financeiro", "segredo123")
    assert db_session.query(SessaoModelo).count() == 1
