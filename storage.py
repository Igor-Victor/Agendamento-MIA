from typing import List
from models import AgendamentoOutput
from validators import FUSO


# dados em memória
agendamentos: List[AgendamentoOutput] = []

def salvar_agendamento(agendamento: AgendamentoOutput) -> None:
    agendamentos.append(agendamento)

def buscar_corretor_dia(corretor_id: str, data: str) -> List[AgendamentoOutput]:
    resultado = []
    for agendamento in agendamentos:
        if agendamento.corretorId == corretor_id and agendamento.inicio.astimezone(FUSO).date().isoformat() == data:
            resultado.append(agendamento)
    return sorted(resultado, key=lambda x: x.inicio)