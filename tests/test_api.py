import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import main
import storage

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def limpar_agendamentos():
    storage.agendamentos.clear()
    yield
    storage.agendamentos.clear()


#1 Criação de agendamento com sucesso
def test_criar_agendamento_sucesso():
    response = client.post("/api/agendamentos", json={
        "corretorId": "c-101",
        "imovelId": "im-553",
        "inicio": "2026-06-10T14:00:00-03:00",
        "duracaoMinutos": 60
    })

    assert response.status_code == 201
    assert response.json()["status"] == "confirmado"
    assert response.json()["inicio"] == "2026-06-10T14:00:00-03:00"
    assert response.json()["fim"] == "2026-06-10T15:00:00-03:00"


#2 Duração inválida
def test_duracao_invalida():
    response = client.post("/api/agendamentos", json={
        "corretorId": "c-101",
        "imovelId": "im-553",
        "inicio": "2026-06-10T14:00:00-03:00",
        "duracaoMinutos": 200
    })

    assert response.status_code == 400
    assert response.json()["detail"] == "Duração inválida. Use múltiplos de 30 minutos entre 30 e 180"


#3 Campo ausente no payload
def test_campo_ausente():
    response = client.post("/api/agendamentos", json={
        "corretorId": "c-101",
        "inicio": "2026-06-10T14:00:00-03:00",
        "duracaoMinutos": 60
            })
    
    assert response.status_code == 400
    assert response.json()["detail"] == "Field required"


#4 Teste de conflito de horários
def test_conflito_horarios():
    # criando agendamento inicial
    client.post("/api/agendamentos", json={
        "corretorId": "c-101",
        "imovelId": "im-553",
        "inicio": "2026-06-10T14:00:00-03:00",
        "duracaoMinutos": 60
    })
    
    #tentando criar agendamento no mesmo horário
    response = client.post("/api/agendamentos", json={
        "corretorId": "c-101",
        "imovelId": "im-553",
        "inicio": "2026-06-10T14:00:00-03:00",
        "duracaoMinutos": 60
    })

    assert response.status_code == 409
    assert response.json()["status"] == "conflito"
    assert response.json()["motivo"] == "Corretor já possui agendamento nesse horário"


#5 delay de deslocamento entre imóveis diferentes
def test_delay_deslocamento():
    # agendamento inicial
    response = client.post("/api/agendamentos", json={
        "corretorId": "c-101",
        "imovelId": "im-553",
        "inicio": "2026-06-10T14:00:00-03:00",
        "duracaoMinutos": 60
    })

    #agendamento com imóvel diferente sem respeitar o delay de 30 minutos
    response = client.post("/api/agendamentos", json={
        "corretorId": "c-101",
        "imovelId": "im-999",
        "inicio": "2026-06-10T15:00:00-03:00",
        "duracaoMinutos": 60
    })

    assert response.status_code == 409
    assert response.json()["status"] == "conflito"
    assert response.json()["motivo"] == "Corretor indisponível devido ao tempo de deslocamento necessário"

    