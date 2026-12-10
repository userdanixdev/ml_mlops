## Deployment e Service no Kubernetes

### Visão geral

Nesta etapa, os serviços MLflow e FastAPI foram implantados no Kubernetes utilizando recursos Deployment.

O objetivo é executar os componentes da arquitetura MLOps em containers independentes, permitindo gerenciamento dos Pods, reinicialização, atualização de aplicações e comunicação entre serviços.

A arquitetura implantada possui dois componentes principais:

- **MLflow:** responsável pelo Tracking, Model Registry e armazenamento dos artefatos.
- **FastAPI:** responsável por disponibilizar o modelo de Machine Learning por meio de uma API de inferência.

### 1. Deployment do MLflow

O MLflow é executado por meio do recurso `mlflow-deployment`.

Sua configuração utiliza a imagem publicada no Docker Hub e um volume persistente para armazenar o banco SQLite e os artefatos.

Principais características:

| Configuração | Valor |
|---|---|
| Deployment | `mlflow-deployment` |
| Imagem | `danielmartinsfranca/project_mlops_mlflow_project_cancer:mlflow` |
| Container Port | `5000` |
| Backend Store | SQLite |
| Banco | `mlflow_project_cancer.db` |
| Artifact Destination | `/mlflow/mlruns` |
| PVC | `mlflow-data-pvc` |

O servidor é inicializado com os seguintes argumentos:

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
  - --allowed-hosts
  - mlflow:5000,localhost:*,127.0.0.1:*
```

O volume persistente é montado em `/mlflow`, garantindo que o banco de metadados e os arquivos dos artefatos permaneçam disponíveis após a recriação dos Pods.

### 2. Service do MLflow

Para permitir a comunicação com o servidor MLflow dentro do cluster, foi criado o Service `mlflow`.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: mlflow
spec:
  type: ClusterIP
  selector:
    app: mlflow
  ports:
    - protocol: TCP
      port: 5000
      targetPort: 5000
```

O tipo `ClusterIP` disponibiliza o serviço internamente no cluster Kubernetes.

A API FastAPI utiliza o endereço:

```text
http://mlflow:5000
```

Esse endereço permite que os Pods da API acessem o servidor MLflow por meio do DNS interno do Kubernetes.

Para acessar a interface do MLflow durante o desenvolvimento, foi utilizado:

```powershell
kubectl port-forward service/mlflow 5001:5000
```

### 3. Deployment da API FastAPI

A API de inferência é executada pelo Deployment `api-deployment`.

| Configuração | Valor |
|---|---|
| Deployment | `api-deployment` |
| Imagem | `danielmartinsfranca/project_mlops_mlflow_project_cancer:api` |
| Container Port | `8000` |
| Tracking URI | `http://mlflow:5000` |
| Model Name | `breast-cancer-classifier` |
| Model Alias | `champion` |

A API carrega o modelo registrado no MLflow por meio do alias:

```python
MODEL_NAME = "breast-cancer-classifier"
MODEL_ALIAS = "champion"
MODEL_URI = f"models:/{MODEL_NAME}@{MODEL_ALIAS}"
```

Durante a inicialização da aplicação, o modelo é carregado e disponibilizado para as requisições de inferência.

O Deployment utiliza também um volume persistente para o banco de dados das predições da API.

### 4. Acesso à API

Nesta implementação, o Deployment da API não possui um Service Kubernetes próprio.

Para acessar a aplicação durante os testes, foi utilizado o encaminhamento de porta diretamente para o Deployment:

```powershell
kubectl port-forward deployment/api-deployment 8002:8000
```

A documentação Swagger ficou disponível em:

```text
http://localhost:8002/docs
```

O retorno HTTP `200 OK` confirmou a disponibilidade da documentação da API.

### 5. Verificação dos recursos

Os recursos podem ser consultados com:

```powershell
kubectl get deployments
kubectl get pods -o wide
kubectl get services
```

Durante a validação, os Pods apresentaram os seguintes estados:

| Pod | READY | STATUS |
|---|---|---|
| `api-deployment` | 1/1 | Running |
| `mlflow-deployment` | 1/1 | Running |

O Service MLflow foi identificado como:

| Nome | Tipo | Porta |
|---|---|---|
| `mlflow` | ClusterIP | 5000 |

### 6. Atualização do Deployment

Para aplicar uma reinicialização controlada da API, foi utilizado:

```powershell
kubectl rollout restart deployment/api-deployment
```

A conclusão da atualização foi verificada com:

```powershell
kubectl rollout status deployment/api-deployment
```

O Kubernetes confirmou:

```text
deployment "api-deployment" successfully rolled out
```

Esse procedimento também foi utilizado após a atualização do alias `champion` no MLflow Model Registry, permitindo que a API reinicializasse e carregasse a versão 5 do modelo.

### Resultado

A implantação no Kubernetes permitiu separar o gerenciamento do MLflow e da API de inferência em Deployments independentes.

A comunicação interna entre os serviços ocorre pelo Service ClusterIP do MLflow, enquanto o acesso de desenvolvimento à API é realizado por port-forward.

Essa organização estabelece a base para as próximas etapas de escalabilidade, exposição dos serviços e gerenciamento da aplicação em ambiente orquestrado.