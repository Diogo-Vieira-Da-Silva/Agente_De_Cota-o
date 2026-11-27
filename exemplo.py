import requests
from typing import Optional

def buscar_acao_validada(ticker: str, token: str) -> Optional[dict]:
    """
    Busca uma cotacao na Finnhub e aplica a regra de negocio que o
    status HTTP sozinho NAO cobre: se todos os precos vierem zerados,
    trata-se de um simbolo invalido ou indisponivel, nao de uma
    cotacao real de valor zero (o que nao existe para acoes negociadas).
    """
    resposta = requests.get(
        'https://finnhub.io/api/v1/quote',
        params={'symbol': ticker, 'token': token},
        timeout=10
    )
    resposta.raise_for_status()  # cobre erros de rede e HTTP 4xx/5xx reais
    dados = resposta.json()

    # A REGRA QUE O STATUS CODE NAO REVELA:
    campos_preco = ('c', 'h', 'l', 'o', 'pc')
    if all(dados.get(campo, 0) == 0 for campo in campos_preco):
        print(f'Aviso: ticker "{ticker}" invalido ou sem dados na Finnhub (HTTP 200, precos zerados).')
        return None

    return dados

# --- Testando com um ticker valido e um invalido ----------------------------
import os
token = os.getenv('FINNHUB_TOKEN')

aapl = buscar_acao_validada('AAPL', token)
print(aapl)  # {'c': 215.82, 'h': 217.86, ...}

ticker_invalido = buscar_acao_validada('XPTO99', token)
print(ticker_invalido)  # None - tratado como ausencia de dado, nao como preco real

from pydantic import BaseModel, model_validator, ValidationError

class CotacaoAcaoValidada(BaseModel):
    ticker: str
    c: float   # preco atual
    h: float
    l: float
    o: float
    pc: float

    @model_validator(mode='after')
    def rejeitar_simbolo_invalido(self):
        """
        Roda DEPOIS que c, h, l, o, pc ja foram validados como floats.
        Aplica a regra de negocio da secao 5.2: todos os precos zerados
        simultaneamente significa simbolo invalido, nao cotacao real.
        """
        precos = (self.c, self.h, self.l, self.o, self.pc)
        if all(preco == 0 for preco in precos):
            raise ValueError(
                f"Ticker '{self.ticker}' devolveu apenas zeros - "
                f"provavelmente invalido ou sem cobertura na Finnhub."
            )
        return self

# --- Caso valido -------------------------------------------------------------
aapl = CotacaoAcaoValidada(ticker='AAPL', c=215.82, h=217.86, l=213.0, o=214.0, pc=213.82)
print(f'{aapl.ticker}: {aapl.c} USD')

# --- Caso invalido: a ValidationError chega ANTES de qualquer codigo ---------
# downstream do agente ter chance de narrar um preco de zero dolares
try:
    invalido = CotacaoAcaoValidada(ticker='XPTO99', c=0, h=0, l=0, o=0, pc=0)
except ValidationError as e:
    for erro in e.errors():
        print(f'  {erro["msg"]}')

def buscar_e_validar_acao(ticker: str, token: str):
    """Combina a busca HTTP com a validacao Pydantic em uma unica funcao segura."""
    import requests
    resposta = requests.get(
        'https://finnhub.io/api/v1/quote',
        params={'symbol': ticker, 'token': token}, timeout=10
    )
    resposta.raise_for_status()
    dados = resposta.json()
    try:
        return CotacaoAcaoValidada(ticker=ticker, **dados)
    except ValidationError:
        return None  # ticker invalido - tratado como ausencia de dado