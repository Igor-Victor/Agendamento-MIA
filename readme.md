# Agenda de Visitas Inteligente — Morada.ai

API REST para agendamento de visitas a imóveis, integrada à assistente virtual MIA.

## Como rodar localmente

**Pré-requisitos:** Python 3.10+

1. Clone o repositório e entre na pasta:
```bash
   git clone <url-do-repositorio>
   cd agendamento-mia
```

2. Crie e ative o ambiente virtual:  (opcional, porém eu recomendo para evitar conflito entre as versões das dependências do projeto e outros projetos na sua máquina)
```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
```

3. Instale as dependências:
```bash
   pip install fastapi uvicorn pytest httpx pytz
```

4. Rode a aplicação:
```bash
   uvicorn main:app --reload
```

5. Acesse a interface de testes em: `http://127.0.0.1:8000/docs`

## Como rodar os testes

```bash
pytest tests/test_api.py -v
```

## Arquitetura e decisões técnicas

O projeto foi estruturado com separação de responsabilidades em arquivos distintos:

- `main.py` — ponto de entrada, define os endpoints e coordena os módulos
- `models.py` — contratos de entrada e saída com tipagem via Pydantic
- `validators.py` — todas as regras de negócio (janela de horário, duração, conflitos e deslocamento)
- `storage.py` — persistência em memória via lista Python
- `suggestions.py` — algoritmo de geração de horários alternativos

Essa separação garante que erros sejam isolados por responsabilidade — um bug nas sugestões estará em `suggestions.py`, um bug de validação estará em `validators.py` — reduzindo o tempo de diagnóstico.

## Algoritmo de sugestões de horários alternativos

Quando há conflito, o algoritmo:

1. Converte o horário solicitado para o fuso `America/Sao_Paulo`
2. Determina o turno solicitado (manhã = antes das 12h, tarde = a partir das 12h)
3. Gera todos os slots do dia em intervalos de 30 minutos (08:00 a 19:00)
4. Prioriza os slots do mesmo turno solicitado
5. Para cada slot, testa se há conflito ou violação da janela de atendimento
6. Retorna até 3 slots válidos

Os slots são gerados de 30 em 30 minutos — e não de 1 em 1 — para garantir sugestões humanamente razoáveis e alinhadas com as durações válidas do sistema.

## Desafios de fuso horário

O principal desafio foi garantir que todos os cálculos de horário fossem feitos no fuso `America/Sao_Paulo`, independente do offset enviado pelo cliente.

Por exemplo: `2026-06-10T11:00:00+00:00` (UTC) e `2026-06-10T08:00:00-03:00` (Brasília) representam o mesmo instante. Sem a conversão via `.astimezone(FUSO)` antes de qualquer comparação, agendamentos criados com fusos diferentes poderiam ser listados no dia errado ou passar por validações incorretas.

A solução foi normalizar **sempre** para `America/Sao_Paulo` antes de qualquer operação de comparação ou extração de data.