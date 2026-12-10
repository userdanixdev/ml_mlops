Após a migração do ambiente MLflow para o Kubernetes, foi identificado um problema no carregamento do modelo pela API FastAPI.

O banco SQLite e os arquivos dos modelos estavam disponíveis no volume persistente (PVC), mas as referências dos artefatos registrados anteriormente utilizavam caminhos locais (`file://`).

Ao tentar carregar o modelo pelo Model Registry, a API apresentava o erro:

```text
mlflow.exceptions.MlflowException: No such artifact: ''
```

A causa estava relacionada à forma como os clientes MLflow resolviam as referências dos artefatos antigos, utilizando repositórios locais em vez do acesso HTTP disponibilizado pelo servidor.

### Configuração do Artifact Store

Para solucionar o problema, foi criado um novo experimento:

| Propriedade | Valor |
|---|---|
| Nome | Breast Cancer Wisconsin - Artifact Store |
| Experiment ID | 2 |
| Artifact Location | `mlflow-artifacts:/2` |

O servidor MLflow no Kubernetes utiliza o destino persistente configurado em:

```yaml
args:
  - server
  - --backend-store-uri
  - sqlite:////mlflow/mlflow_project_cancer.db
  - --artifacts-destination
  - /mlflow/mlruns
  - --host
  - 0.0.0.0
  - --port
  - "5000"
```

Essa configuração separa as responsabilidades:

- **Backend Store:** banco SQLite responsável pelos metadados dos experimentos, execuções e versões dos modelos.
- **Artifact Store:** armazenamento dos arquivos dos modelos e demais artefatos, disponibilizado pelo servidor MLflow por meio do mecanismo de proxy de artefatos.

O volume persistente continua montado em `/mlflow`, garantindo a persistência dos dados.

### Transferência do modelo existente

Não foi necessário treinar novamente o modelo.

Foi utilizado o artefato local já existente:

```text
models/model_2_logistic_regression.joblib
```

O modelo foi carregado e registrado em uma nova execução do experimento 2, utilizando o cliente Python do MLflow conectado ao servidor Kubernetes.

A nova execução gerou as seguintes referências:

| Propriedade | Valor |
|---|---|
| Run ID | `7e1529d9585841cebcc26762718a0f41` |
| Model ID | `m-90a6ce06a23d41939ad3b12adf522f8e` |
| Model URI | `models:/m-90a6ce06a23d41939ad3b12adf522f8e` |
| Artifact URI | `mlflow-artifacts:/2/7e1529d9585841cebcc26762718a0f41/artifacts` |

### Validação e atualização do Model Registry

Primeiramente, o modelo foi carregado diretamente pelo seu Model ID:

```python
model = mlflow.pyfunc.load_model(
    "models:/m-90a6ce06a23d41939ad3b12adf522f8e"
)
```

O carregamento foi concluído com sucesso e uma predição de teste foi executada.

Em seguida, o modelo foi registrado novamente no Model Registry, preservando o nome original:

```text
breast-cancer-classifier
```

A nova versão criada foi a **versão 5**, com status `READY`.

O carregamento também foi validado utilizando a referência convencional do Registry:

```python
model = mlflow.pyfunc.load_model(
    "models:/breast-cancer-classifier/5"
)
```

Após a validação, o alias `champion` foi atualizado para apontar para a versão 5.

```python
client.set_registered_model_alias(
    name="breast-cancer-classifier",
    alias="champion",
    version="5"
)
```

As versões anteriores foram preservadas. O experimento original também foi mantido, sem exclusão de histórico.

### Integração com a API FastAPI no Kubernetes

A API já utiliza o alias do Model Registry para carregar o modelo:

```python
MODEL_NAME = "breast-cancer-classifier"
MODEL_ALIAS = "champion"
MODEL_URI = f"models:/{MODEL_NAME}@{MODEL_ALIAS}"
```

Como o alias foi atualizado, não foi necessário modificar o código da aplicação nem reconstruir sua imagem Docker.

Foi realizado o restart do Deployment:

```powershell
kubectl rollout restart deployment/api-deployment

kubectl rollout status deployment/api-deployment
```

O Deployment concluiu a atualização com sucesso, e o novo Pod apresentou estado `Running`, com `READY 1/1` e nenhuma reinicialização.

### Validação de disponibilidade da API

A aplicação foi acessada por meio de port-forward:

```powershell
kubectl port-forward deployment/api-deployment 8002:8000
```

A documentação Swagger foi consultada em:

```text
http://localhost:8002/docs
```

O retorno HTTP `200 OK`, com servidor `uvicorn`, confirmou que a FastAPI estava acessível no Kubernetes.

### Resultado

Com essa correção, o projeto passou a utilizar o armazenamento de artefatos disponibilizado pelo servidor MLflow, evitando a dependência de caminhos locais antigos para carregar o novo modelo.

O fluxo validado foi:

1. Modelo existente carregado sem novo treinamento.
2. Nova execução criada no experimento com Artifact Store.
3. Artefatos enviados pelo servidor MLflow.
4. Nova versão 5 registrada no Model Registry.
5. Carregamento validado pelo Model ID e pela versão do Registry.
6. Alias `champion` atualizado para a versão 5.
7. Deployment da FastAPI reiniciado com sucesso.
8. Documentação Swagger acessível no Kubernetes.

O experimento original e as versões anteriores do modelo foram preservados.

**Observação:** o endpoint de documentação da API foi validado com HTTP 200. O teste de uma nova requisição HTTP de predição pelo endpoint `/predict` não foi realizado nesta etapa.