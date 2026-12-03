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