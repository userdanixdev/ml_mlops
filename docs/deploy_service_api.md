A **API** de inferência é executada pelo recurso `api-deployment`. E sua configuração utiliza a imagem publicada no **Docker Hub** e um volume persistente para armazenar o banco de dados das predições.

| Configuração | Valor |
|---|---|
| Deployment | `api-deployment` |
| Imagem | `danielmartinsfranca/project_mlops_mlflow_project_cancer:api` |
| Container Port | `8000` |
| Tracking URI | `http://mlflow:5000` |
| Model Name | `breast-cancer-classifier` |
| Model Alias | `champion` |
| Banco de predições | `api_predictions.db` |
| PVC | `api-data-pvc` |
| Réplicas | 1 |

O **Deployment** utiliza as seguintes variáveis de ambiente:

```yaml
env:
  - name: MLFLOW_TRACKING_URI
    value: http://mlflow:5000
  - name: DATABASE_PATH
    value: /app/data/api/api_predictions.db
```

A **API** carrega o modelo registrado no MLflow por meio do alias `champion`:

```python
MODEL_NAME = "breast-cancer-classifier"
MODEL_ALIAS = "champion"
MODEL_URI = f"models:/{MODEL_NAME}@{MODEL_ALIAS}"
```
> Durante a inicialização da aplicação, o modelo é carregado e disponibilizado para as requisições de inferência.  O **Deployment** também utiliza um volume persistente montado em `/app/data/api`, garantindo a persistência do banco de dados das predições.

## Service da API FastAPI

Inicialmente, o acesso à **API** era realizado diretamente pelo **Deployment**, utilizando `kubectl port-forward`. 

**Posteriormente, foi criado um Service próprio para a FastAPI, denominado `api`.**

Manifesto `api-service.yaml`:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: api
spec:
  type: ClusterIP
  selector:
    app: mlops-api
  ports:
    - name: http
      protocol: TCP
      port: 8000
      targetPort: 8000
```

O Service utiliza o seletor:

```yaml
selector:
  app: mlops-api
```

Esse valor corresponde ao label definido no template do `api-deployment`.

**Assim, o Service identifica automaticamente os Pods da FastAPI e encaminha as requisições recebidas na porta `8000` para a porta `8000` dos containers.**

Com essa configuração, a API passa a possuir um endereço interno estável:

```text
http://api:8000
```

Esse endereço pode ser utilizado por outros componentes do cluster para acessar a aplicação.

A documentação ficou disponível em:

```text
http://localhost:8002/docs
```

> O retorno **HTTP** `200 OK` confirmou a disponibilidade da documentação da **API** por meio do **Service Kubernetes.**
