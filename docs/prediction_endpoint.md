O principal endpoint implementado é:

`POST /predict`

O método **HTTP POST** é utilizado porque o cliente envia um conjunto de dados no corpo da requisição.

A entrada é composta pelas 30 características do conjunto Breast Cancer Wisconsin, incluindo atributos como exemplos reais:

- `mean_radius`
- `mean_texture`
- `mean_perimeter`
- `mean_area`

### Gerenciamento do ciclo de vida com Lifespan

No arquivo `main.py`, foi utilizado o recurso `lifespan` do **FastAPI** para controlar as etapas de inicialização e encerramento da aplicação.

Durante a inicialização (*startup*), a aplicação:

1. Configura o endereço de conexão com o MLflow Tracking.
2. Cria um cliente utilizando `MlflowClient`.
3. Recupera a versão do modelo associada ao alias `champion`.
4. Carrega o modelo registrado e disponibiliza o objeto em memória.

O modelo permanece carregado durante o funcionamento da **API**, evitando uma nova consulta ao Registry a cada requisição.

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Carrega o modelo registrado antes de iniciar a API."""

    mlflow.set_tracking_uri(TRACKING_URI)

    client = MlflowClient()

    # Recupera a versão associada ao alias champion
    model_version = client.get_model_version_by_alias(
        MODEL_NAME,
        MODEL_ALIAS,
    )

    # Carrega o modelo uma única vez
    app.state.model = mlflow.pyfunc.load_model(MODEL_URI)
    app.state.model_version = model_version.version

    print(f"Modelo carregado: {MODEL_NAME}")
    print(f"Versão: {model_version.version}")

    yield


app = FastAPI(
    title="Breast Cancer Prediction API",
    description="API para classificação de tumores utilizando Machine Learning.",
    version="1.0.0",
    lifespan=lifespan,
)
```

O recurso `yield` separa a etapa de inicialização da etapa de encerramento (*shutdown*), permitindo também adicionar procedimentos de finalização quando necessário.

### Processamento da requisição

Quando uma requisição chega ao endpoint, o processamento ocorre da seguinte maneira:

1. **Recebimento e validação:** o FastAPI recebe os dados e utiliza o `PredictionInput` para verificar os campos obrigatórios e os tipos numéricos.
2. **Conversão dos dados:** os valores recebidos são convertidos em um dicionário por meio de `model_dump()`.
3. **Organização das características:** os nomes em formato `snake_case`, utilizados pela API, são convertidos novamente para os nomes originais das colunas do dataset.
4. **Preparação do DataFrame:** os dados são organizados em um DataFrame do Pandas, preservando a ordem original das características.
5. **Inferência:** o modelo carregado em memória executa `model.predict()` e retorna a classificação.
6. **Interpretação:** o resultado numérico é associado à respectiva classe, conforme o mapeamento definido na aplicação.
7. **Resposta:** o resultado é estruturado pelo `PredictionOutput` e retornado em formato JSON.

**As classificações correspondem às categorias do conjunto de dados: maligno e benigno.**

> Assim, a resposta também apresenta o nome e a versão do modelo utilizado, permitindo identificar qual versão do artefato realizou a previsão.

O endpoint também possui tratamento de exceções para evitar que falhas durante a execução sejam retornadas sem controle. Erros relacionados aos valores processados podem resultar em uma resposta HTTP `400`, enquanto falhas inesperadas durante a inferência são tratadas como erros internos, com resposta HTTP `500`.

> As validações realizadas pelo **Pydantic** também permitem que requisições com estrutura ou tipos incompatíveis sejam rejeitadas antes da execução da função de previsão.

O FastAPI disponibiliza automaticamente uma interface interativa por meio do Swagger UI. Essa documentação permite visualizar os endpoints, consultar os campos exigidos e enviar requisições para testar o funcionamento da API. No projeto, a aplicação é executada localmente por meio do Uvicorn:

```powershell
poetry run uvicorn mlops.api.main:app --reload --port 8001
```
![UI_Swagger](images/api_swagger.png)

> O desenvolvimento e os testes da API serão realizados inicialmente em ambiente local, antes de avançar para a containerização e implantação.

### Teste de inferência pelo Swagger

O JSON abaixo pode ser utilizado como exemplo de entrada na interface Swagger, no endpoint `POST /predict`.

```json
{
  "mean_radius": 17.99,
  "mean_texture": 10.38,
  "mean_perimeter": 122.8,
  "mean_area": 1001.0,
}
```
**Observação:** o exemplo contém uma amostra ilustrativa para fins de teste da API. Todas as 30 características são obrigatórias para a execução da inferência.

Para realizar o teste, basta copiar o conteúdo completo, inseri-lo no campo **Request body** e clicar em **Execute**.

Após o envio, a API processará as 30 características, executará a previsão com o modelo registrado no MLflow e apresentará a resposta diretamente na interface. 

O resultado retornado incluirá a classificação prevista, o nome do modelo e sua respectiva versão.

## Persistência e monitoramento

Persistência:

    Criamos a tabela chamada `prediction_logs`:

Ela terá:
Informação	Finalidade
id	Identificador único do registro
created_at	Data e hora da requisição
30 características	Valores recebidos pela API
prediction	Resultado numérico
predicted_class	Classe prevista
model_name	Nome do modelo utilizado
model_version	Versão responsável pela previsão

Vamos utilizar SQLAlchemy, que permite trabalhar com bancos relacionais por meio de classes e objetos Python, sem precisar escrever manualmente todas as instruções SQL.

O SQLite será responsável pelo armazenamento local, e o SQLAlchemy fará a comunicação entre nossa aplicação e o banco.

Configurar a conexão com SQLite.
Criar a estrutura da tabela prediction_logs.
Integrar a gravação dos dados ao endpoint /predict.
Testar pelo Swagger e verificar os registros no banco.
Preparar a recuperação dos dados para o monitoramento de Data Drift.


# Persistência de Dados com SQLite e SQLAlchemy

Após implementar e testar o funcionamento da API de inferência com FastAPI, o projeto avança para uma nova etapa: a configuração de um mecanismo de persistência para armazenar os dados recebidos e os resultados das previsões.

Até este momento, as requisições enviadas ao endpoint `/predict` são processadas pelo modelo e retornadas ao cliente em formato JSON. Entretanto, ainda não existe um mecanismo para manter um histórico dessas operações.

Para preparar essa integração, foi configurada uma conexão com **SQLite**, utilizando **SQLAlchemy** como ferramenta de comunicação entre a aplicação Python e o banco de dados.

## Por que utilizar persistência?

A persistência permite armazenar informações geradas durante a execução da aplicação, mantendo um histórico que poderá ser consultado posteriormente.

No contexto deste projeto, o armazenamento dos dados de inferência será importante para:

- Manter um histórico das requisições recebidas pela API.
- Registrar as características utilizadas em cada previsão.
- Armazenar os resultados das classificações.
- Identificar a versão do modelo responsável por cada previsão.
- Disponibilizar dados para análises posteriores.
- Alimentar futuras etapas de monitoramento de Data Drift.

Dessa forma, a API poderá evoluir de um serviço que apenas executa previsões para uma aplicação capaz de manter registros das suas operações.

## Tecnologias utilizadas

### SQLite

O SQLite é um sistema de gerenciamento de banco de dados relacional que armazena suas informações em um arquivo local.

Sua utilização neste projeto foi escolhida pela simplicidade de configuração e pela possibilidade de manter os dados persistidos sem a necessidade de instalar ou administrar um servidor de banco de dados separado.

Outra vantagem é permitir que a aplicação seja desenvolvida e testada localmente, mantendo uma estrutura que poderá ser adaptada futuramente para outras soluções de armazenamento.

### SQLAlchemy

O SQLAlchemy é uma biblioteca Python utilizada para trabalhar com bancos de dados relacionais.

Ele oferece recursos para estabelecer conexões, gerenciar sessões e mapear estruturas Python para tabelas do banco de dados.

Neste projeto, será utilizado para organizar a comunicação entre o FastAPI e o SQLite, evitando que toda a interação com o banco precise ser realizada por instruções SQL escritas manualmente.

## Organização da conexão

Para manter a configuração do banco separada da lógica de inferência, foi criado o arquivo `database.py` dentro do módulo da API.

A estrutura atual é:

```text
src/
└── mlops/
    └── api/
        ├── __init__.py
        ├── main.py
        ├── schemas.py
        └── database.py
```

O arquivo `database.py` concentra as configurações necessárias para disponibilizar a conexão e as sessões do banco de dados.

### Definição do caminho do banco

O caminho do arquivo SQLite é definido utilizando a biblioteca `pathlib`, permitindo localizar o diretório raiz do projeto e criar automaticamente a pasta destinada ao armazenamento.

O banco foi configurado no seguinte caminho:

```text
data/
└── api/
    └── api_predictions.db
```

Foi escolhido um banco separado daquele utilizado pelo MLflow.

Essa separação mantém independentes os dados de experimentação e gerenciamento dos modelos e os registros operacionais gerados pela API.

### Criação do Engine

O `create_engine()` é utilizado para configurar a conexão com o banco de dados.

No caso do SQLite, também foi utilizado:

`check_same_thread=False`

Essa configuração permite que a conexão seja utilizada em diferentes threads, conforme necessário na integração com o FastAPI.

### Gerenciamento de sessões

O `sessionmaker()` é utilizado para criar uma fábrica de sessões do banco de dados.

As sessões serão responsáveis por executar operações como inserção, consulta, atualização e exclusão de registros.

Também foram configuradas as opções:

- `autocommit=False`: evita confirmar automaticamente as operações.
- `autoflush=False`: evita enviar automaticamente alterações pendentes ao banco antes das operações de consulta.

### Base declarativa

A classe `Base`, criada por meio de `declarative_base()`, será utilizada como base para definir as estruturas das tabelas utilizando o mapeamento objeto-relacional do SQLAlchemy.

Isso permitirá representar as tabelas do banco por meio de classes Python.

### Função get_db()

Também foi criada a função `get_db()`, responsável por disponibilizar uma sessão do banco de dados.

A função utiliza `yield` para entregar a sessão ao componente que precisar realizar operações e, ao final, executa `db.close()` para garantir o fechamento do recurso.

Esse mecanismo poderá ser integrado ao sistema de injeção de dependências do FastAPI.

## Teste da conexão

Após a configuração, foi executado um teste para verificar se a aplicação conseguia estabelecer uma conexão com o SQLite.

O comando utilizado foi:

```powershell
poetry run python -c "from mlops.api.database import engine; connection = engine.connect(); print('Conexão SQLite estabelecida com sucesso!'); connection.close()"
```

O resultado esperado é:

```text
Conexão SQLite estabelecida com sucesso!
```

O teste confirma que o SQLAlchemy consegue estabelecer a conexão com o banco de dados configurado.

## Controle de versionamento

Como o arquivo SQLite será gerado e atualizado durante a execução da aplicação, ele não deve ser enviado ao repositório Git.

Para isso, foi acrescentada a seguinte regra ao `.gitignore`:

```gitignore
data/api/*.db
```

Dessa maneira, os arquivos de banco de dados gerados localmente permanecem fora do versionamento do projeto.

## Próximas etapas

A configuração da conexão representa a preparação da infraestrutura de persistência. As próximas atividades serão:

1. Criar a tabela responsável por armazenar os registros das previsões.
2. Definir os campos para as 30 características, os resultados, a identificação do modelo e a data da requisição.
3. Integrar a sessão SQLite ao endpoint `/predict`.
4. Registrar as entradas e previsões após a execução bem-sucedida da inferência.
5. Recuperar os dados armazenados para futuras análises de Data Drift.

## Considerações

A configuração do SQLite com SQLAlchemy estabelece a base necessária para introduzir persistência na API de inferência.

A separação entre o banco de experimentação do MLflow e o banco operacional da API também contribui para uma organização mais clara dos componentes do projeto.

Nesta etapa, foram configurados o caminho do banco, o mecanismo de conexão, o gerenciamento de sessões e a base para definição das tabelas.

A criação da estrutura de armazenamento e sua integração ao fluxo de inferência permanecem como próximas atividades de desenvolvimento.

Com essa preparação, o projeto começa a incorporar uma característica importante de aplicações MLOps: a capacidade de manter registros das operações realizadas pelo modelo após sua disponibilização.



A implementação atual já contempla o recebimento dos dados, a execução da inferência e o retorno estruturado das previsões.

Uma próxima evolução será integrar a API a um banco de dados SQLite para armazenar as características recebidas e os resultados das classificações.

Essa persistência permitirá manter um histórico das requisições e utilizar os dados coletados em análises posteriores de Data Drift.

A proposta inicial é utilizar SQLite no ambiente local, mantendo a possibilidade de evolução para uma solução de banco de dados gerenciada em nuvem durante a implantação.

É importante destacar que essa integração com o banco de dados ainda faz parte das próximas etapas de desenvolvimento.

## Considerações

A disponibilização do modelo por meio de uma API representa uma etapa importante no ciclo de vida de um projeto MLOps.

Com a implementação do FastAPI, Pydantic e MLflow Model Registry, o projeto já possui uma estrutura capaz de receber novas amostras, validar os dados, executar previsões e identificar a versão do modelo utilizado.

A geração dinâmica dos schemas também contribui para reduzir a duplicação de código e manter a estrutura de entrada alinhada às características do conjunto de dados.

As próximas etapas contemplarão a persistência das requisições em banco de dados, a integração com o monitoramento de Data Drift e a preparação da aplicação para implantação utilizando Docker e Kubernetes.

Dessa forma, o projeto evolui do treinamento e gerenciamento de modelos para sua disponibilização como serviço, aproximando-se de uma arquitetura de Machine Learning em ambiente de produção.