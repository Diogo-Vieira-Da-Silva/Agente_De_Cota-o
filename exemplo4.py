import json
import requests

# --- CASO 1: o JSON "duplo" da resposta da OpenAI -----------------------
# Quando response_format = json_object e usado,
# o campo choices[0].message.content e uma STRING contendo JSON,
# nao um objeto JSON diretamente. E preciso um segundo parsing.
resposta_simulada = {
    'choices': [
        {
            'message': {
                'content': '{"intencao": "cambio", "ativos": ["USD-BRL", "EUR-BRL"]}'
            }
        }
    ]
}

texto_bruto = resposta_simulada['choices'][0]['message']['content']
print(type(texto_bruto))  # <class 'str'> - ainda e texto!

classificacao = json.loads(texto_bruto)
print(type(classificacao))       # <class 'dict'> - agora e um objeto Python
print(classificacao['intencao']) # 'cambio'
print(classificacao['ativos'])   # ['USD-BRL', 'EUR-BRL']

# --- CASO 2: serializando para enviar em uma requisicao ------------------
corpo_requisicao = {
    'model': 'gpt-4o-mini',
    'temperature': 0.0,
    'messages': [{'role': 'user', 'content': 'Como esta o dolar?'}]
}
# ensure_ascii=False preserva acentos; sem ele, "esta" viraria "est\u00e1"
print(json.dumps(corpo_requisicao, ensure_ascii=False, indent=2))

# --- CASO 3: persistindo um log de execucao do agente em disco -----------
log_execucao = {
    'pergunta': 'Como esta o dolar?',
    'intencao_classificada': 'cambio',
    'tokens_usados': 47,
    'timestamp': 1713088200
}
with open('log_agente.json', 'w', encoding='utf-8') as arquivo:
    json.dump(log_execucao, arquivo, ensure_ascii=False, indent=2)

with open('log_agente.json', 'r', encoding='utf-8') as arquivo:
    log_recuperado = json.load(arquivo)
print(log_recuperado['intencao_classificada'])  # cambio