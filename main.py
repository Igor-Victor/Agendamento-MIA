from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import JSONResponse
from datetime import timedelta
from typing import List
import uuid

from models import AgendamentoInput, AgendamentoOutput, Conflito
from storage import salvar_agendamento, buscar_corretor_dia
from validators import validar_duracao, validar_janela_horario, verificar_conflitos, FUSO
from suggestions import gerar_sugestoes

app = FastAPI()

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc.errors()[0]["msg"])}
    )


@app.post("/api/agendamentos", status_code=201)
def criar_agendamento(payload: AgendamentoInput):

    #validação 1: duração
    erro = validar_duracao(payload.duracaoMinutos)
    if erro:
        raise HTTPException(status_code=400, detail=erro)
    
    #validação 2: Janela de horário
    erro = validar_janela_horario(payload.inicio, payload.duracaoMinutos)
    if erro:
        raise HTTPException(status_code=400, detail=erro)
    
    #busca agentamentos existentes do corretor no mesmo dia
    inicio_local = payload.inicio.astimezone(FUSO)
    data_str = inicio_local.date().isoformat()
    agendamentos_do_dia = buscar_corretor_dia(payload.corretorId, data_str)

    #Calcula o fim do novo agendamento
    fim = payload.inicio +timedelta(minutes=payload.duracaoMinutos)
    #validação 3: Conflitos e deslocamento
    erro = verificar_conflitos(
        inicio_local,
        fim.astimezone(FUSO),
        payload.imovelId,
        agendamentos_do_dia
    )
    if erro:
        sugestoes = gerar_sugestoes(
            payload.inicio,
            payload.duracaoMinutos,
            payload.imovelId,
            agendamentos_do_dia
        )
        return JSONResponse(
            status_code=409,
            content={
                "status": "conflito",
                "motivo": erro,
                "sugestoes": [s.isoformat() for s in sugestoes]
            }
        )
    
    #Cria e salva o agendamento
    novo = AgendamentoOutput(
        agendamentoId = f"ag-{uuid.uuid4().hex[:6]}",
        corretorId=payload.corretorId,
        imovelId=payload.imovelId,
        inicio=payload.inicio,
        fim=fim,
        status="confirmado"
    )
    salvar_agendamento(novo)
    return novo


@app.get("/api/agendamentos", status_code=200)
def listar_agendamentos(
    corretorId: str = Query(...),
    data: str = Query(...)
) -> List[AgendamentoOutput]:
    return buscar_corretor_dia(corretorId, data)