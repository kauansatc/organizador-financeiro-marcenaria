"""Erros do domínio, traduzidos pela API em respostas HTTP."""


class ErroValidacao(ValueError):
    """Dado inválido informado pelo usuário (HTTP 422)."""

    def __init__(self, campo: str, mensagem: str):
        super().__init__(mensagem)
        self.campo = campo
        self.mensagem = mensagem


class NaoEncontrado(LookupError):
    """Registro inexistente (HTTP 404)."""


class Conflito(RuntimeError):
    """Operação viola uma regra de integridade (HTTP 409)."""


class NaoAutenticado(PermissionError):
    """Login inválido, sessão ausente ou expirada (HTTP 401)."""
