from dataclasses import asdict

from fastapi import APIRouter, Depends

from app.api.deps import Hoje, SessaoDB, exigir_perfil
from app.api.esquemas import SaidaResumo
from app.aplicacao.consolidacao import ServicoConsolidacao
from app.dominio.usuarios import Perfil

# Única rota aberta ao CEO (Etapa 4 §5).
router = APIRouter(
    prefix="/resumo", tags=["consolidação mensal"], dependencies=[Depends(exigir_perfil(Perfil.FINANCEIRO, Perfil.CEO))]
)


@router.get("/{mes}")
def resumo(mes: str, db: SessaoDB, hoje: Hoje) -> SaidaResumo:
    return SaidaResumo(**asdict(ServicoConsolidacao(db, hoje).resumo(mes)))
