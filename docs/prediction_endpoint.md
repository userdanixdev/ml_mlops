# API de Inferência com FastAPI 

Após a implementação das etapas de preparação dos dados, treinamento, otimização, registro e monitoramento dos modelos, o projeto avança para a disponibilização do modelo de Machine Learning por meio de uma API.

Nesta etapa, foi desenvolvida uma API utilizando **FastAPI**, responsável por receber novas amostras, validar os dados, executar previsões com o modelo registrado no MLflow e retornar os resultados ao cliente.

Além da disponibilização do modelo, foi implementado um mecanismo de persistência utilizando **SQLite e SQLAlchemy**, permitindo armazenar as características recebidas e os resultados das previsões. Também foi desenvolvido um endpoint para consultar o histórico de inferências.

> O objetivo é aproximar o projeto de uma aplicação de Machine Learning que possa ser disponibilizada e utilizada por outros sistemas.

## FastAPI

O **FastAPI** é um framework Python utilizado para desenvolver APIs, permitindo disponibilizar funcionalidades de uma aplicação por meio de endpoints **HTTP**.

> Neste projeto, sua função é disponibilizar o modelo de classificação de tumores como um serviço de inferência.

Com essa abordagem, outros sistemas podem enviar novas amostras à API sem precisar conhecer os detalhes internos do treinamento ou carregar diretamente os arquivos do modelo.

A aplicação foi organizada no módulo `src/mlops/api/`, com os seguintes arquivos:

```text
src/
└── mlops/
    └── api/
        ├── __init__.py
        ├── main.py
        ├── schemas.py
        ├── database.py
        ├── models.py
        ├── init_db.py
        └── check_db.py
```

Cada arquivo possui uma responsabilidade:

- `main.py`: inicialização da API e definição dos endpoints.
- `schemas.py`: definição e validação dos dados de entrada e saída.
- `database.py`: configuração da conexão e gerenciamento das sessões SQLite.
- `models.py`: definição das tabelas por meio do SQLAlchemy.
- `init_db.py`: inicialização da estrutura do banco de dados.
- `check_db.py`: consulta dos registros armazenados para verificação.

## Validação dos dados com Pydantic

O **Pydantic** é uma biblioteca **Python** utilizada para validar e estruturar dados, garantindo que as informações recebidas pela API estejam de acordo com os formatos esperados.

> No projeto, foi utilizado para definir os dados de entrada e saída da inferência.

### Schema de entrada

O conjunto **Breast Cancer Wisconsin** possui 30 características utilizadas pelo modelo.

Para evitar a necessidade de declarar manualmente cada campo, foi implementada uma geração dinâmica do schema com base nas colunas do próprio conjunto de dados.

A função `get_feature_names()` recupera os nomes das características, enquanto `create_model()` constrói dinamicamente o modelo de validação.

```python
def get_feature_names():
    data = load_dataset()
    X, _ = separate_features_target(data)
    return X.columns.tolist()


feature_names = get_feature_names()

fields = {
    feature.replace(" ", "_"): (FiniteFloat, ...)
    for feature in feature_names
}

PredictionInput = create_model(
    "PredictionInput",
    __config__=ConfigDict(extra="forbid"),
    **fields
)
```

Alguns recursos utilizados merecem destaque:

- `create_model()`: cria uma classe Pydantic dinamicamente.
- `FiniteFloat`: aceita valores numéricos finitos, incluindo inteiros e decimais, rejeitando valores como `NaN` e infinito.
- `...`: indica que o campo é obrigatório.
- `extra="forbid"`: impede o recebimento de campos não definidos no schema.

> Os nomes das características são convertidos para `snake_case`, facilitando o envio dos dados por meio de JSON.


### Schema de saída

Para estruturar a resposta da inferência, foi criado o modelo `PredictionOutput`:

```python
class PredictionOutput(BaseModel):
    prediction: int
    predicted_class: str
    model_name: str
    model_version: str
```

A resposta contém a classificação numérica, a classe correspondente e a identificação do modelo utilizado.

Também foi criado o schema `PredictionHistory`, responsável por estruturar os registros recuperados do banco de dados:

```python
class PredictionHistory(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    input_data: dict[str, float]
    prediction: int
    predicted_class: str
    model_name: str
    model_version: str
```

A configuração `from_attributes=True` permite que o Pydantic converta objetos do SQLAlchemy diretamente em respostas estruturadas.

## Integração com MLflow Model Registry

A API utiliza o modelo previamente registrado no MLflow Model Registry.

Foi definido o nome do modelo e o alias `champion`, responsável por identificar a versão selecionada para utilização na inferência.

```python
MODEL_NAME = "breast-cancer-classifier"
MODEL_ALIAS = "champion"
MODEL_URI = f"models:/{MODEL_NAME}@{MODEL_ALIAS}"
```

> Essa integração permite que a API utilize o modelo registrado sem precisar carregar diretamente um arquivo local de treinamento.

### Gerenciamento do ciclo de vida com Lifespan

No arquivo `main.py`, foi utilizado o recurso `lifespan` do **FastAPI** para controlar as etapas de inicialização e encerramento da aplicação.

Durante a inicialização (*startup*), a aplicação:

1. Configura o endereço de conexão com o **MLflow Tracking.**
2. Cria um cliente utilizando `MlflowClient`.
3. Recupera a versão do modelo associada ao alias `champion`.
4. Carrega o modelo registrado e disponibiliza o objeto em memória.

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Carrega o modelo registrado antes de iniciar a API."""

    mlflow.set_tracking_uri(TRACKING_URI)

    client = MlflowClient()

    model_version = client.get_model_version_by_alias(
        MODEL_NAME,
        MODEL_ALIAS,
    )

    app.state.model = mlflow.pyfunc.load_model(MODEL_URI)
    app.state.model_version = model_version.version

    print(f"Modelo carregado: {MODEL_NAME}")
    print(f"Versão: {model_version.version}")

    yield
```

*O modelo permanece carregado durante o funcionamento da API, evitando uma nova consulta ao Registry a cada requisição. O objeto é disponibilizado por meio de `app.state`, permitindo que os endpoints acessem o modelo e sua versão.*

> O recurso `yield` separa a etapa de inicialização da etapa de encerramento (*shutdown*), permitindo também adicionar procedimentos de finalização quando necessário.

## Endpoint de inferência: POST /predict

O principal endpoint implementado é:

`POST /predict`

O método **HTTP POST** é utilizado porque o cliente envia um conjunto de dados no corpo da requisição (*request body*).

A entrada é composta pelas 30 características do conjunto Breast Cancer Wisconsin, incluindo atributos como:

- `mean_radius`
- `mean_texture`
- `mean_perimeter`
- `mean_area`

> Todas as 30 características são obrigatórias para a execução da inferência.

### Processamento da requisição

Quando uma requisição chega ao endpoint, o processamento ocorre da seguinte maneira:

1. **Recebimento e validação:** o FastAPI recebe os dados e utiliza `PredictionInput` para verificar os campos obrigatórios e os tipos numéricos.
2. **Conversão dos dados:** os valores recebidos são convertidos em um dicionário por meio de `model_dump()`.
3. **Organização das características:** os nomes em formato `snake_case`, utilizados pela API, são convertidos novamente para os nomes originais das colunas do dataset.
4. **Preparação do DataFrame:** os dados são organizados em um DataFrame do Pandas, preservando a ordem original das características.
5. **Inferência:** o modelo carregado em memória executa `model.predict()` e retorna a classificação.
6. **Interpretação:** o resultado numérico é associado à respectiva classe.
7. **Persistência:** as características recebidas e os resultados da inferência são armazenados no SQLite.
8. **Resposta:** o resultado é estruturado pelo `PredictionOutput` e retornado em formato JSON.

O mapeamento das classes utilizado na aplicação é:

```python
CLASS_NAMES = {
    0: "malignant",
    1: "benign",
}
```

*Assim, o resultado numérico é associado às categorias **maligno e benigno**, conforme a codificação do conjunto de dados. A resposta também apresenta o nome e a versão do modelo utilizado, permitindo identificar qual versão do artefato realizou a previsão.*

## Teste de inferência pelo Swagger

O **FastAPI** disponibiliza automaticamente uma interface interativa por meio do **Swagger UI.**

Essa documentação permite visualizar os endpoints, consultar os campos exigidos e enviar requisições para testar o funcionamento da API.

No projeto, a aplicação é executada localmente por meio do Uvicorn:

```powershell
poetry run uvicorn mlops.api.main:app --reload --port 8001
```

![UI_Swagger](images/api_swagger.png)

O **JSON** de entrada deve conter todas as 30 características. Após o envio, a API processa os dados, executa a previsão com o modelo registrado no **MLflow** e apresenta a resposta diretamente na interface.

O resultado retornado inclui:

- Classificação numérica.
- Classe prevista.
- Nome do modelo.
- Versão do modelo.

Os testes realizados pelo **Swagger** confirmaram o funcionamento do endpoint, com respostas HTTP `200 OK`.

> O desenvolvimento e os testes da API foram realizados inicialmente em ambiente local, antes de avançar para a containerização e implantação.

## Persistência de dados com SQLite e SQLAlchemy

Após implementar o funcionamento da API de inferência, foi desenvolvido um mecanismo de persistência para armazenar os dados recebidos e os resultados das previsões.

Até então, as requisições enviadas ao endpoint `/predict` eram processadas pelo modelo e retornadas ao cliente em formato JSON, sem manter um histórico das operações.

**Com a integração do SQLite e SQLAlchemy, a aplicação passou a registrar as inferências realizadas.**

### Por que utilizar persistência?

A persistência permite armazenar informações geradas durante a execução da aplicação, mantendo um histórico que poderá ser consultado posteriormente. No contexto deste projeto, o armazenamento dos dados de inferência é importante para:

- Manter um histórico das requisições recebidas pela API.
- Registrar as características utilizadas em cada previsão.
- Armazenar os resultados das classificações.
- Identificar a versão do modelo responsável por cada previsão.
- Disponibilizar dados para análises posteriores.
- Preparar informações para futuras etapas de monitoramento de Data Drift.

> Dessa forma, a **API** evolui de um serviço que apenas executa previsões para uma aplicação capaz de manter registros das suas operações.

### SQLite

O **SQLite** é um sistema de gerenciamento de banco de dados relacional que armazena suas informações em um arquivo local.

Sua utilização neste projeto foi escolhida pela simplicidade de configuração e pela possibilidade de manter os dados persistidos sem a necessidade de instalar ou administrar um servidor de banco de dados separado.

### SQLAlchemy

O **SQLAlchemy** é uma biblioteca **Python** utilizada para trabalhar com bancos de dados relacionais. Ele oferece recursos para estabelecer conexões, gerenciar sessões e mapear estruturas Python para tabelas do banco de dados.

Neste projeto, foi utilizado para organizar a comunicação entre o **FastAPI** e o **SQLite** por meio do mapeamento objeto-relacional **(ORM).**

> Com o ORM, as tabelas podem ser representadas por classes Python, permitindo realizar operações de inserção e consulta sem escrever manualmente todas as instruções SQL.

### Separação entre o banco do MLflow e o banco da API

O projeto utiliza dois bancos de dados com responsabilidades distintas:

| Banco | Responsabilidade |
|---|---|
| `mlflow_project_cancer.db` | Armazenar informações de experimentos, execuções e gerenciamento dos modelos pelo MLflow. |
| `api_predictions.db` | Armazenar as requisições e os resultados das previsões realizadas pela API. |

O **MLflow** gerencia internamente a comunicação com seu banco de dados, utilizando **SQLAlchemy** em sua implementação.

Já na **API** o **SQLAlchemy** foi configurado diretamente para controlar a conexão, as sessões e as tabelas operacionais.

Essa separação mantém independentes os dados de experimentação e gerenciamento dos modelos e os registros operacionais gerados pela aplicação.

Para manter a configuração do banco separada da lógica de inferência, foi criado o arquivo `database.py`. O caminho do banco é definido utilizando a biblioteca `pathlib`, permitindo localizar o diretório raiz do projeto e criar automaticamente a pasta destinada ao armazenamento.

O banco foi configurado no seguinte caminho:

```text
data/
└── api/
    └── api_predictions.db
```

O `create_engine()` é utilizado para configurar a conexão com o banco de dados. No caso do SQLite, também foi utilizado:

`check_same_thread=False`

> Essa configuração permite que a conexão seja utilizada em diferentes threads, conforme necessário na integração com o FastAPI.

O `sessionmaker()` é utilizado para criar uma fábrica de sessões do banco de dados. As sessões são responsáveis por executar operações como inserção, consulta, atualização e exclusão de registros.

Também foram configuradas as opções:

- `autocommit=False`: evita confirmar automaticamente as operações.
- `autoflush=False`: evita enviar automaticamente alterações pendentes ao banco antes das operações de consulta.

A classe `Base`, criada por meio de `declarative_base()`, é utilizada como base para definir as estruturas das tabelas utilizando o mapeamento objeto-relacional do SQLAlchemy.

**Isso permite representar as tabelas do banco por meio de classes Python.**

Também foi criada a função `get_db()`, responsável por disponibilizar uma sessão do banco de dados. A função utiliza `yield` para entregar a sessão ao componente que precisar realizar operações e, ao final, executa `db.close()` para garantir o fechamento do recurso.

> Esse mecanismo foi integrado ao sistema de injeção de dependências do FastAPI por meio de `Depends(get_db)`.

## Criação da tabela prediction_logs

Para armazenar o histórico das previsões, foi criada a tabela `prediction_logs`, definida no arquivo `models.py`.

A estrutura é representada pela classe `PredictionLog`, que herda da classe declarativa `Base`.

Os campos definidos foram:

| Campo | Tipo / finalidade |
|---|---|
| `id` | Identificador único do registro. |
| `created_at` | Data e hora da previsão. |
| `input_data` | As 30 características recebidas, armazenadas em JSON. |
| `prediction` | Resultado numérico da classificação. |
| `predicted_class` | Classe prevista. |
| `model_name` | Nome do modelo utilizado. |
| `model_version` | Versão responsável pela previsão. |

As 30 características foram agrupadas no campo `input_data`, utilizando o tipo `JSON` do **SQLAlchemy**, em vez de criar uma coluna independente para cada característica.

**Essa decisão mantém a estrutura da tabela mais simples, preservando todos os valores recebidos pela API.**

A inicialização é realizada pelo seguinte comando:

```powershell
poetry run python -m mlops.api.init_db
```

Após criar a tabela, a sessão do banco foi integrada ao endpoint de inferência. O **FastAPI** disponibiliza a sessão por meio de:

```python
db: Session = Depends(get_db)
```

Após a execução bem-sucedida da previsão, é criado um objeto `PredictionLog` com as informações recebidas e o resultado produzido pelo modelo.

```python
log = PredictionLog(
    input_data=payload,
    prediction=prediction,
    predicted_class=CLASS_NAMES[prediction],
    model_name=MODEL_NAME,
    model_version=str(request.app.state.model_version),
)

db.add(log)
db.commit()
```

Nesse processo:

- `PredictionLog()` cria o objeto que representa o registro.
- `db.add(log)` adiciona o registro à sessão.
- `db.commit()` confirma a transação e grava as informações no SQLite.

A resposta ao cliente é retornada após a confirmação da persistência.
Caso ocorra uma falha durante a operação, `db.rollback()` desfaz as alterações pendentes.

## Teste da persistência

Após a integração, foram realizadas requisições pelo **Swagger** utilizando o endpoint `POST /predict`. As requisições retornaram HTTP `200 OK`, indicando que a API executou as previsões e respondeu corretamente.

Para verificar se os dados foram efetivamente armazenados, foi criado o arquivo `check_db.py`, responsável por consultar a tabela `prediction_logs`.

A consulta pode ser executada pelo terminal:

```powershell
poetry run python -m mlops.api.check_db
```

O teste realizado retorna:

```text
Total de previsões registradas: 3
--------------------------------------------------
ID: 3
Data: 2026-12-03 21:51:13.399973
Classe prevista: malignant
Modelo: breast-cancer-classifier
Versão: 2
--------------------------------------------------
ID: 2
Data: 2026-12-03 21:51:09.625798
Classe prevista: malignant
Modelo: breast-cancer-classifier
Versão: 2
--------------------------------------------------
ID: 1
Data: 2026-12-03 21:50:14.638490
Classe prevista: malignant
Modelo: breast-cancer-classifier
Versão: 2
```

O resultado confirmou que as três requisições realizadas foram armazenadas corretamente. Dessa forma, foi validada a integração entre **FastAPI, SQLAlchemy e SQLite.**

## Consulta do histórico: GET /predictions

Além de armazenar as previsões, foi desenvolvido um segundo endpoint para recuperar os registros diretamente pela API.

O endpoint implementado é:

`GET /predictions`

Sua função é consultar a tabela `prediction_logs` e retornar o histórico de inferências em formato **JSON**. A consulta utiliza o modelo `PredictionLog` do **SQLAlchemy** e o schema `PredictionHistory` do Pydantic para estruturar a resposta. 

![get_predicitons](images/get_predictions.png)

O processamento da consulta ocorre da seguinte maneira:

1. O FastAPI disponibiliza uma sessão do banco por meio de `Depends(get_db)`.
2. O SQLAlchemy consulta a tabela `prediction_logs`.
3. A consulta organiza os registros do mais recente para o mais antigo.
4. O resultado é retornado como uma lista.
5. O Pydantic valida e estrutura os objetos para a resposta JSON.

A consulta foi realizada por meio do endpoint `GET /predictions`.

O retorno apresentou os três registros armazenados anteriormente, incluindo:

- Identificador da previsão.
- Data e hora do registro.
- As 30 características recebidas.
- Resultado numérico.
- Classe prevista.
- Nome do modelo.
- Versão utilizada.

**O teste confirmou que os dados persistidos podem ser recuperados diretamente pela API, sem necessidade de consultar o banco manualmente.**

## Considerações

A implementação da API de inferência e da persistência representa uma evolução importante no projeto **MLOps.**

Com a utilização do **FastAPI, Pydantic e MLflow Model Registry**, a aplicação passou a receber novas amostras, validar os dados, executar previsões e identificar a versão do modelo utilizado.

A integração com **SQLite** e **SQLAlchemy** acrescentou a capacidade de registrar e consultar o histórico das inferências, mantendo as características recebidas, os resultados e a identificação do modelo responsável por cada previsão.

Até esta etapa, foram implementadas e testadas as seguintes funcionalidades:

- Disponibilização do modelo registrado no MLflow por meio do FastAPI.
- Validação dinâmica das 30 características com Pydantic.
- Carregamento do modelo durante a inicialização da aplicação.
- Execução de inferências pelo endpoint `POST /predict`.
- Persistência das entradas e previsões no SQLite.
- Consulta dos registros pelo endpoint `GET /predictions`.
- Identificação do nome e da versão do modelo em cada registro.

A persistência também prepara a aplicação para futuras análises de Data Drift, pois os dados recebidos pela API passam a ser armazenados e poderão ser utilizados como fonte de dados para monitoramento.

A próxima etapa será a **containerização da aplicação utilizando Docker**, preparando o ambiente para uma implantação mais consistente e reproduzível.

Posteriormente, o projeto avançará para a orquestração com Kubernetes, dando continuidade à construção de uma arquitetura MLOps.

Confira a documentação técnica completa aqui:

[FastAPI](https://github.com/userdanixdev/ml_mlops/tree/project_mlops/src/mlops/api){ .md-button}