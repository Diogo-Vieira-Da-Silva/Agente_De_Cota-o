# Python Examples: APIs, JSON, and Data Validation

This project brings together didactic examples of API consumption, JSON conversion, and data validation with Pydantic. The files are independent: each one presents a different step or approach, and together they do not form a single application.


## Requirements

- Python 3.9 or higher.

- Internet access for the examples that query APIs.
- `requests` and Pydantic 2 libraries.

- A Finnhub key to execute the query for this service in `example.py`.

Install the dependencies in PowerShell:

```powershell.python -m pip install requests "pydantic>=2,<3"

```

If the `python` command is not available, try `py` instead.

## Files

### `example.py` - Finnhub quote and validation

This file shows two ways to reject a quote without data:

1. `search_validated_quote(ticker, token)` queries the Finnhub quote endpoint with `requests.get`. The URL parameters are sent via `params`,
and `timeout=10` limits the wait time. `raise_for_status()` transforms
HTTP error responses (such as 401) into exceptions. Then, `response.json()`
converts the JSON response into Python structures.

2. The function checks the price fields `c`, `h`, `l`, `o`, and `pc`. If all
are zero, it warns that the quote has no data and returns `None`. An HTTP 200,
alone, does not guarantee that the response contains a usable quote.

3. `CotacaoAcaoValidada`, a `BaseModel` model from Pydantic, declares the ticker
and the five prices as typed fields. The `@model_validator(mode='after')` validates the set after conversion and validation of the fields; if all prices are zero, it raises a `ValueError`, which Pydantic presents as a `ValidationError`.

4. `buscar_e_validar_acao(ticker, token)` combines the request with the Pydantic model.

If model validation fails, it returns `None`.

**Difference between the approaches:** the first directly validates a dictionary received from the API; the second centralizes the types and business rules in a Pydantic model. The combined function demonstrates how to apply the model to the API data.

For the request to work, the file reads the key from the environment variable ``FINNHUB_TOKEN`. Define it in PowerShell before running:

```powershell
$env:FINNHUB_TOKEN = "your_finnhub_key"
python .\example.py
```

This definition applies to the current PowerShell session. If the key is stored in a `.env` file, Python will not load it automatically: it would be necessary to configure the variable in the environment or add a specific library and code to read this file. Do not share or publish your key.

Without a valid key, Finnhub may respond with `401 Unauthorized`, and `raise_for_status()` interrupts execution with `requests.exceptions.HTTPError`.

The authentication error occurs before the quotation validation.

### `example2.py` - Normalized Quote Model

Defines `CotacaoAtivo`, a `BaseModel` to represent a quote already
normalized for internal use:

- `codigo` requires at least two characters with `Field(min_length=2)`.

- `valor` needs to be positive with `Field(gt=0)`.

- `atualizado_em` is typed as `datetime`; Pydantic converts the ISO string
provided in the example to a `datetime` object.

- The remaining fields represent name and percentage variation.

The example creates a valid record and attempts to create another with a short code and a negative value, capturing `ValidationError` and printing the fields and error messages.

**Difference from `example.py`:** This model represents an internal, already organized format, instead of directly reproducing the keys returned by Finnhub (`c`, `h`, `l`, `o`, `pc`). It demonstrates declarative field validations and automatic type conversion; it does not make HTTP requests.

**Note about `source`:** The examples pass `source` when creating `CotacaoAtivo`, but this field is not declared in the model. By default, Pydantic ignores extra fields, therefore `source='bloomberg'` does not generate the error described in the example comment. To validate the source, it would be necessary to declare `source` in the model (for example, with `Literal['awesomeapi', 'finnhub']`). As it is, the invalid attempt fails due to the short code and the negative value, not because of `source`. Execute with:

```powershell
python .\example2.py
```

### `example3.py` - currency exchange response with multiple pairs

Query the public AwesomeAPI API to obtain quotes for USD-BRL, EUR-BRL, and GBP-BRL. `CotacaoMoeda` describes each quote. The field validators `converter_numero` and `converter_data`, executed in `before` mode, adjust the values ​​before normal Pydantic validation:

- `bid` and `pctChange` can arrive as numeric text and are converted to `float`.

- `timestamp` can arrive as text with a Unix timestamp and is converted to `datetime` with `datetime.fromtimestamp`.

`PainelCambio`, based on `RootModel`, represents the entire response: a dictionary whose keys are pair codes (such as `USDBRL`) and whose values ​​are quotes.

---------------------------------------------------------------------TRADUÇÃO------------------------------------------------------------

# Exemplos de Python: APIs, JSON e validacao de dados

Este projeto reune exemplos didaticos de consumo de APIs, conversao de JSON e
validacao de dados com Pydantic. Os arquivos sao independentes: cada um
apresenta uma etapa ou abordagem diferente, e nao formam, juntos, uma aplicacao
unica.

## Requisitos

- Python 3.9 ou superior.
- Acesso a internet para os exemplos que consultam APIs.
- Bibliotecas `requests` e Pydantic 2.
- Uma chave da Finnhub para executar a consulta desse servico em `exemplo.py`.

Instale as dependencias no PowerShell:

```powershell
python -m pip install requests "pydantic>=2,<3"
```

Se o comando `python` nao estiver disponivel, tente `py` no lugar dele.

## Arquivos

### `exemplo.py` - cotacao da Finnhub e validacao

Este arquivo mostra duas formas de rejeitar uma cotacao sem dados:

1. `buscar_acao_validada(ticker, token)` consulta o endpoint de cotacoes da
   Finnhub com `requests.get`. Os parametros da URL sao enviados por `params`,
   e `timeout=10` limita o tempo de espera. `raise_for_status()` transforma
   respostas HTTP de erro (como 401) em excecoes. Depois, `resposta.json()`
   converte a resposta JSON em estruturas Python.
2. A funcao verifica os campos de preco `c`, `h`, `l`, `o` e `pc`. Se todos
   forem zero, avisa que a cotacao nao tem dados e retorna `None`. Um HTTP 200,
   sozinho, nao garante que a resposta contenha uma cotacao utilizavel.
3. `CotacaoAcaoValidada`, um modelo `BaseModel` do Pydantic, declara o ticker
   e os cinco precos como campos tipados. O `@model_validator(mode='after')`
   valida o conjunto depois da conversao e validacao dos campos; se todos os
   precos forem zero, levanta `ValueError`, que o Pydantic apresenta como
   `ValidationError`.
4. `buscar_e_validar_acao(ticker, token)` combina a requisicao com o modelo
   Pydantic. Se a validacao do modelo falhar, retorna `None`.

**Diferenca entre as abordagens:** a primeira valida diretamente um dicionario
recebido da API; a segunda centraliza os tipos e a regra de negocio num modelo
Pydantic. A funcao combinada demonstra como aplicar o modelo aos dados da API.

Para a requisicao funcionar, o arquivo le a chave da variavel de ambiente
`FINNHUB_TOKEN`. Defina-a no PowerShell antes de executar:

```powershell
$env:FINNHUB_TOKEN = "sua_chave_finnhub"
python .\exemplo.py
```

Essa definicao vale para a sessao atual do PowerShell. Se a chave estiver
guardada num arquivo `.env`, o Python nao o carrega automaticamente: seria
necessario configurar a variavel no ambiente ou adicionar uma biblioteca e
codigo especificos para ler esse arquivo. Nao compartilhe nem publique sua
chave.

Sem uma chave valida, a Finnhub pode responder `401 Unauthorized`, e
`raise_for_status()` interrompe a execucao com `requests.exceptions.HTTPError`.
O erro de autenticacao acontece antes da validacao da cotacao.

### `exemplo2.py` - modelo normalizado de cotacao

Define `CotacaoAtivo`, um `BaseModel` para representar uma cotacao ja
normalizada para uso interno:

- `codigo` exige pelo menos dois caracteres com `Field(min_length=2)`.
- `valor` precisa ser positivo com `Field(gt=0)`.
- `atualizado_em` e tipado como `datetime`; o Pydantic converte a string ISO
  fornecida no exemplo para um objeto `datetime`.
- Os demais campos representam nome e variacao percentual.

O exemplo cria um registro valido e tenta criar outro com codigo curto e valor
negativo, capturando `ValidationError` e imprimindo os campos e mensagens de
erro.

**Diferenca em relacao a `exemplo.py`:** este modelo representa um formato
interno, ja organizado, em vez de reproduzir diretamente as chaves retornadas
pela Finnhub (`c`, `h`, `l`, `o`, `pc`). Ele demonstra validacoes declarativas
de campo e conversao automatica de tipos; nao faz requisicoes HTTP.

**Observacao sobre `fonte`:** os exemplos passam `fonte` ao criar
`CotacaoAtivo`, mas esse campo nao esta declarado no modelo. Por padrao,
Pydantic ignora campos extras, portanto `fonte='bloomberg'` nao gera o erro
descrito no comentario do exemplo. Para validar a origem, seria necessario
declarar `fonte` no modelo (por exemplo, com `Literal['awesomeapi',
'finnhub']`). Do jeito atual, a tentativa invalida falha pelo codigo curto e
pelo valor negativo, nao por `fonte`.

Execute com:

```powershell
python .\exemplo2.py
```

### `exemplo3.py` - resposta de cambio com varios pares

Consulta a API publica AwesomeAPI para obter cotacoes de USD-BRL, EUR-BRL e
GBP-BRL. `CotacaoMoeda` descreve cada cotacao. Os validadores de campo
`converter_numero` e `converter_data`, executados em modo `before`, ajustam os
valores antes da validacao normal do Pydantic:

- `bid` e `pctChange` podem chegar como texto numerico e sao convertidos para
  `float`.
- `timestamp` pode chegar como texto com um timestamp Unix e e convertido para
  `datetime` com `datetime.fromtimestamp`.

`PainelCambio`, baseado em `RootModel`, representa a resposta inteira: um
dicionario cujas chaves sao codigos de pares (como `USDBRL`) e cujos valores
sao cotacoes `CotacaoMoeda`. A iteracao imprime todos os pares; `obter(codigo)`
permite procurar uma cotacao especifica.

**Diferenca em relacao a `exemplo2.py`:** aqui os dados sao obtidos de uma API
e a resposta completa contem um conjunto dinamico de cotacoes. O modelo
normaliza explicitamente alguns campos antes de validar.

Execute com:

```powershell
python .\exemplo3.py
```

Este exemplo depende de internet e da disponibilidade da AwesomeAPI.

### `exemplo4.py` - leitura, escrita e conversao de JSON

Mostra tres operacoes comuns com JSON:

1. **Interpretar JSON recebido como texto:** o conteudo de
   `choices[0].message.content` e uma string que contem JSON. `json.loads()`
   transforma esse texto em um dicionario/lista Python. Esse e o chamado caso
   de JSON "duplo": primeiro se acessa a resposta externa, depois se interpreta
   o JSON dentro da string.
2. **Gerar JSON para uma requisicao:** `json.dumps()` transforma um objeto
   Python em texto JSON. `ensure_ascii=False` preserva caracteres acentuados;
   `indent=2` deixa a saida formatada para leitura. O exemplo apenas monta e
   imprime o corpo, nao envia uma requisicao para a OpenAI.
3. **Salvar e ler um arquivo:** `json.dump()` grava um objeto em
   `log_agente.json`; `json.load()` le o arquivo e reconstrui o objeto Python.
   O arquivo e aberto com `encoding='utf-8'`.

Execute com:

```powershell
python .\exemplo4.py
```

**Atencao:** a escrita usa o nome `log_agente.json` relativo a pasta atual e
modo `'w'`, que substitui o conteudo existente. Execute na pasta do projeto
somente se estiver tudo bem sobrescrever o log atual, ou altere o caminho/nome
do arquivo antes.

## Comparacao rapida

| Arquivo | Objetivo principal | Usa API? | Conversao/validacao em destaque |
| --- | --- | --- | --- |
| `exemplo.py` | Consultar cotacao de acao e rejeitar dados sem preco | Sim, Finnhub; requer token | JSON para dicionario, validacao manual e modelo Pydantic |
| `exemplo2.py` | Definir uma cotacao interna tipada | Nao | `BaseModel`, `Field`, restricoes e conversao de string para `datetime` |
| `exemplo3.py` | Consultar e validar varias cotacoes de cambio | Sim, AwesomeAPI | Validadores `before`, conversao de numero/data e `RootModel` |
| `exemplo4.py` | Interpretar, gerar e persistir JSON | Nao; simula estrutura de resposta | `json.loads`, `json.dumps`, `json.dump` e `json.load` |

## Conceitos e metodos usados

- **API HTTP:** `requests.get(url, params=..., timeout=...)` envia uma
  requisicao GET; `raise_for_status()` verifica erros HTTP; `.json()` converte
  a resposta JSON em objetos Python.
- **JSON para Python:** `json.loads(texto)` e `json.load(arquivo)` leem JSON e
  criam objetos Python.
- **Python para JSON:** `json.dumps(objeto)` cria uma string JSON e
  `json.dump(objeto, arquivo)` grava JSON num arquivo.
- **Modelos Pydantic:** `BaseModel` define a estrutura e os tipos; `Field`
  acrescenta restricoes; validadores aplicam regras personalizadas; `RootModel`
  modela uma estrutura cuja raiz e um dicionario dinamico.
- **Tratamento de erros:** `ValidationError` representa falhas de validacao
  Pydantic; `HTTPError` pode ocorrer quando `raise_for_status()` encontra uma
  resposta HTTP de erro.

## Executar os exemplos sem a Finnhub

No PowerShell, estes tres exemplos nao precisam do token da Finnhub:

```powershell
Set-Location "C:\Users\DIOGOVIEIRADASILVA\Downloads\fiap"
python -m pip install requests "pydantic>=2,<3"
python .\exemplo2.py
python .\exemplo3.py
python .\exemplo4.py
```

Para `exemplo.py`, defina `FINNHUB_TOKEN` na mesma sessao antes de executa-lo:

```powershell
$env:FINNHUB_TOKEN = "sua_chave_finnhub"
python .\exemplo.py
```

Os exemplos que chamam servicos externos precisam de internet. Respostas,
disponibilidade, autenticacao e limites de uso dependem de cada API.

---------------------------------------------------------------------TRADUCCÍON----------------------------------------------------------

# Ejemplos de Python: API, JSON y validación de datos

Este proyecto reúne ejemplos didácticos de consumo de API, conversión a JSON y validación de datos con Pydantic. Los archivos son independientes: cada uno presenta un paso o enfoque diferente, y juntos no forman una única aplicación.

## Requisitos

- Python 3.9 o superior.

- Acceso a internet para los ejemplos que consultan API.

- Las bibliotecas `requests` y Pydantic 2.

- Una clave de Finnhub para ejecutar la consulta de este servicio en `example.py`.

Instala las dependencias en PowerShell:

```powershell.python -m pip install requests "pydantic>=2,<3"

```

Si el comando `python` no está disponible, prueba con `py`.

## Archivos

### `example.py` - Cotización y validación de Finnhub

Este archivo muestra dos maneras de rechazar una cotización sin datos:

1. `search_validated_quote(ticker, token)` consulta el endpoint de cotizaciones de Finnhub con `requests.get`. Los parámetros de la URL se envían mediante `params`,
y `timeout=10` limita el tiempo de espera. `raise_for_status()` transforma
las respuestas de error HTTP (como 401) en excepciones. Luego, `response.json()`
convierte la respuesta JSON en estructuras de Python.

2. La función verifica los campos de precio `c`, `h`, `l`, `o` y `pc`. Si todos
son cero, advierte que la cotización no tiene datos y devuelve `None`. Un código HTTP 200,
por sí solo, no garantiza que la respuesta contenga una cotización válida.

3. `CotacaoAcaoValidada`, un modelo `BaseModel` de Pydantic, declara el ticker y los cinco precios como campos tipados. `@model_validator(mode='after')` valida el conjunto tras la conversión y validación de los campos; si todos los precios son cero, genera un `ValueError`, que Pydantic presenta como un `ValidationError`.

4. `buscar_e_validar_acao(ticker, token)` combina la solicitud con el modelo de Pydantic.

Si la validación del modelo falla, devuelve `None`.

**Diferencia entre los enfoques:** el primero valida directamente un diccionario recibido de la API; el segundo centraliza los tipos y las reglas de negocio en un modelo de Pydantic. La función combinada demuestra cómo aplicar el modelo a los datos de la API.

Para que la solicitud funcione, el archivo lee la clave de la variable de entorno `FINNHUB_TOKEN`. Defínelo en PowerShell antes de ejecutar:

```powershell
$env:FINNHUB_TOKEN = "tu_clave_finnhub"
python .\example.py
```

Esta definición se aplica a la sesión actual de PowerShell. Si la clave está almacenada en un archivo `.env`, Python no la cargará automáticamente: sería necesario configurar la variable en el entorno o agregar una biblioteca y código específicos para leer este archivo. No compartas ni publiques tu clave.

Sin una clave válida, Finnhub podría responder con un error `401 No autorizado`, y `raise_for_status()` interrumpirá la ejecución con un error `requests.exceptions.HTTPError`.

El error de autenticación ocurre antes de la validación de la cotización.

### `example2.py` - Modelo de cotización normalizada

Define `CotacaoAtivo`, un `BaseModel` para representar una cotización ya
normalizada para uso interno:

- `codigo` requiere al menos dos caracteres con `Field(min_length=2)`.

- `valor` debe ser positivo con `Field(gt=0)`.

- `atualizado_em` se define como `datetime`; Pydantic convierte la cadena ISO
proporcionada en el ejemplo a un objeto `datetime`.

- Los campos restantes representan el nombre y la variación porcentual.

El ejemplo crea un registro válido e intenta crear otro con un código corto y un valor negativo, capturando `ValidationError` e imprimiendo los campos y los mensajes de error.

**Diferencia con `example.py`:** Este modelo representa un formato interno ya organizado, en lugar de reproducir directamente las claves devueltas por Finnhub (`c`, `h`, `l`, `o`, `pc`). Demuestra validaciones de campos declarativas y conversión automática de tipos; no realiza solicitudes HTTP.

**Nota sobre `source`:** Los ejemplos pasan `source` al crear `CotacaoAtivo`, pero este campo no está declarado en el modelo. Por defecto, Pydantic ignora los campos adicionales, por lo que `source='bloomberg'` no genera el error descrito en el comentario del ejemplo. Para validar la fuente, sería necesario declarar `source` en el modelo (por ejemplo, con `Literal['awesomeapi', 'finnhub']`). Tal como está, el intento inválido falla debido al código corto y al valor negativo, no a `source`. Ejecutar con:

```powershell
python .\example2.py
```

### `example3.py` - Respuesta de cambio de divisas con múltiples pares

Consulta la API pública AwesomeAPI para obtener cotizaciones de USD-BRL, EUR-BRL y GBP-BRL. `CotacaoMoeda` describe cada cotización. Los validadores de campo `converter_numero` y `converter_data`, ejecutados en modo `before`, ajustan los valores antes de la validación normal de Pydantic:

- `bid` y `pctChange` pueden llegar como texto numérico y se convierten a `float`.

- `timestamp` puede llegar como texto con una marca de tiempo Unix y se convierte a `datetime` con `datetime.fromtimestamp`.

`PainelCambio`, basado en `RootModel`, representa la respuesta completa: un diccionario cuyas claves son pares de códigos (como `USDBRL`) y cuyos valores son comillas.