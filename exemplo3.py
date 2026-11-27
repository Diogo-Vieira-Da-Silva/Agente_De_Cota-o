from pydantic import BaseModel, RootModel, field_validator
from datetime import datetime
import requests

class CotacaoMoeda(BaseModel):
    code: str
    name: str
    bid: float
    pctChange: float
    timestamp: datetime

    @field_validator('bid', 'pctChange', mode='before')
    @classmethod
    def converter_numero(cls, v):
        return float(v) if isinstance(v, str) else v

    @field_validator('timestamp', mode='before')
    @classmethod
    def converter_data(cls, v):
        return datetime.fromtimestamp(int(v)) if isinstance(v, str) else v

class PainelCambio(RootModel):
    """
    Modela a resposta INTEIRA da AwesomeAPI para multiplos pares:
    um dicionario cujas chaves (USDBRL, EURBRL, ...) sao dinamicas,
    e cujos valores sao, cada um, um CotacaoMoeda valido.
    """
    root: dict[str, CotacaoMoeda]

    def __iter__(self):
        return iter(self.root.items())

    def obter(self, codigo: str):
        return self.root.get(codigo)

# --- Validando a resposta completa de uma unica vez -------------------------
resposta = requests.get(
    'https://economia.awesomeapi.com.br/json/last/USD-BRL,EUR-BRL,GBP-BRL'
)
painel = PainelCambio(resposta.json())

for codigo, cotacao in painel:
    print(f'{codigo}: {cotacao.name} - R$ {cotacao.bid:.4f} ({cotacao.pctChange:+.2f}%)')

# Acesso direto a um par especifico, com seguranca de tipo garantida
euro = painel.obter('EURBRL')
if euro is not None:
    print(f'Euro: R$ {euro.bid:.4f}')