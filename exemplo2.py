from pydantic import BaseModel, Field, ValidationError
from typing import Optional, Literal
from datetime import datetime

# --- Modelo da estrutura INTERNA e ja normalizada do agente ---------------
# (em contraste com o modelo "bruto" da secao anterior, que reflete
# exatamente o que a API entrega - este e o formato pos-normalizacao)
class CotacaoAtivo(BaseModel):
    codigo: str = Field(..., min_length=2, description='Codigo do ativo, ex: USD-BRL ou AAPL')
    nome: str
    valor: float = Field(..., gt=0, description='Preco atual, sempre positivo')
    variacao_pct: float
    atualizado_em: datetime

# --- Testando com dados validos ---------------------------------------------
cotacao_valida = CotacaoAtivo(
    codigo='USD-BRL',
    nome='Dolar Americano/Real Brasileiro',
    valor=5.185,
    variacao_pct=0.49,
    atualizado_em='2026-04-14T10:30:00',  # string ISO -> datetime automatico!
    fonte='awesomeapi'
)
print(cotacao_valida.valor)              # 5.185
print(type(cotacao_valida.atualizado_em))  # <class 'datetime.datetime'>

# --- Testando com dados invalidos: o tipo de erro que a Finnhub poderia ----
# produzir se devolvesse um ticker inexistente, com preco zerado/negativo
try:
    cotacao_invalida = CotacaoAtivo(
        codigo='XX',
        nome='Ativo Desconhecido',
        valor=-10.0,           # invalido: deve ser > 0
        variacao_pct=0.0,
        atualizado_em='2026-04-14T10:30:00',
        fonte='bloomberg'       # invalido: nao esta no Literal
    )
except ValidationError as e:
    for erro in e.errors():
        campo = erro['loc'][0]
        print(f'  [{campo}] {erro["msg"]}')
# Saida:
#   [valor] Input should be greater than 0
#   [fonte] Input should be 'awesomeapi' or 'finnhub'