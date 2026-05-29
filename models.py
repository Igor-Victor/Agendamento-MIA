from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import List

class AgendamentoInput(BaseModel):
    corretorId: str
    imovelId: str
    inicio: datetime
    duracaoMinutos: int

    @field_validator("inicio")
    @classmethod
    def exigir_timezone(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            raise ValueError("O campo 'início' deve conter um timezone explícito (ex: -03:00)")
        return v

    
class AgendamentoOutput(BaseModel):
    agendamentoId: str
    corretorId: str
    imovelId: str
    inicio: datetime
    fim: datetime
    status: str



class Conflito(BaseModel):
    status: str
    motivo: str
    sugestoes: List[datetime]


