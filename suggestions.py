from datetime import datetime, timedelta
from typing import List

from models import AgendamentoOutput
from validators import FUSO, validar_janela_horario, verificar_conflitos


def gerar_sugestoes(
    inicio_solicitado: datetime,
    duracao_minutos: int,
    novo_imovel: str,
    agendamentos_do_dia: List[AgendamentoOutput],
) -> List[datetime]:
    inicio_local = inicio_solicitado.astimezone(FUSO)
    turno_solicitado = "manha" if inicio_local.hour < 12 else "tarde"

    # Gera todos os horarios do dia em intervalos de 30 minutos.
    dia = inicio_local.replace(hour=8, minute=0, second=0, microsecond=0)
    fim_dia = inicio_local.replace(hour=19, minute=0, second=0, microsecond=0)

    horarios = []
    cursor = dia
    while cursor < fim_dia:
        horarios.append(cursor)
        cursor += timedelta(minutes=30)

    # Prioriza o mesmo turno solicitado antes de tentar o outro.
    manha = [s for s in horarios if s.hour < 12]
    tarde = [s for s in horarios if s.hour >= 12]
    horarios_ordenados = (
        manha + tarde if turno_solicitado == "manha" else tarde + manha
    )

    sugestoes = []
    for horario in horarios_ordenados:
        if len(sugestoes) >= 3:
            break

        fim_candidato = horario + timedelta(minutes=duracao_minutos)

        erro_janela = validar_janela_horario(horario, duracao_minutos)
        if erro_janela:
            continue

        conflito = verificar_conflitos(
            novo_inicio=horario,
            novo_fim=fim_candidato,
            novo_imovel=novo_imovel,
            agendamentos_dia=agendamentos_do_dia,
        )

        if conflito is None:
            sugestoes.append(horario)

    return sugestoes