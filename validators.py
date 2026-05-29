from datetime import datetime, timedelta
import  pytz

FUSO = pytz.timezone('America/Sao_Paulo')
HORA_ABERTURA = 8 #08:00
HORA_FECHAMENTO =  19 #19:00
DURACOES_VALIDAS = {30, 60, 90, 120, 150, 180}
ATRASO_DESLOCAMENTO = 30 #deslocamento corretor

def validar_duracao(duracao_minutos: int) -> str | None:
    if duracao_minutos not in DURACOES_VALIDAS:
        return "Duração inválida. Use múltiplos de 30 minutos entre 30 e 180"
    return None

def validar_janela_horario(inicio: datetime, duracao_minutos: int) -> str | None:
    inicio_local = inicio.astimezone(FUSO)
    fim_local = inicio_local + timedelta(minutes=duracao_minutos)

    abertura = inicio_local.replace(hour=HORA_ABERTURA, minute=0, second = 0, microsecond = 0)
    fechamento = inicio_local.replace(hour=HORA_FECHAMENTO, minute=0, second=0, microsecond = 0)

    if inicio_local < abertura:
        return  "Horário de início antes das 08h00"
    if fim_local > fechamento:
        return "Agendamento ultrapassa as 19h00"
    return None



from models import AgendamentoOutput
from typing import List


def verificar_conflitos(
        novo_inicio: datetime,
        novo_fim: datetime,
        novo_imovel: str,
        agendamentos_dia: List[AgendamentoOutput]
) -> str | None:
    
    for agendamento in agendamentos_dia:
        agendamento_inicio = agendamento.inicio.astimezone(FUSO)
        agendamento_fim = agendamento.fim.astimezone(FUSO)

        deslocamento = timedelta(minutes=0 if agendamento.imovelId == novo_imovel else ATRASO_DESLOCAMENTO)

        if novo_inicio < agendamento_fim + deslocamento and novo_fim + deslocamento > agendamento_inicio:
            if agendamento.imovelId != novo_imovel:
                return "Corretor indisponível devido ao tempo de deslocamento necessário"
            return "Corretor já possui agendamento nesse horário"

    return None