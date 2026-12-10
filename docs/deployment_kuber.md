# Deployments e Services no Kubernetes

Nesta etapa, os serviços MLflow e FastAPI foram implantados no Kubernetes utilizando os recursos **Deployment** e **Service**.

O objetivo é executar os componentes da arquitetura MLOps em containers independentes, permitindo o gerenciamento dos Pods, a recuperação de aplicações, a atualização das implantações e a comunicação entre serviços.

Para compreender essa arquitetura, é importante distinguir as responsabilidades dos dois recursos:

- **Deployment:** gerencia os Pods da aplicação, definindo a quantidade de réplicas desejada e controlando sua criação, atualização e substituição em caso de falhas.
- **Service:** fornece um ponto de acesso estável aos Pods, utilizando seletores (*selectors*) para identificar as aplicações e encaminhar o tráfego para suas portas correspondentes.

Enquanto o Deployment mantém as aplicações em execução, o Service facilita sua comunicação dentro do cluster, independentemente das alterações nos endereços IP dos Pods.

A arquitetura implantada possui dois componentes principais:

- **MLflow:** responsável pelo Tracking, Model Registry e armazenamento dos artefatos.
- **FastAPI:** responsável por disponibilizar o modelo de Machine Learning por meio de uma API de inferência.

## Deployment do MLflow

O MLflow é executado por meio do recurso `mlflow-deployment`.

Sua configuração utiliza uma imagem publicada no Docker Hub e um volume persistente para armazenar o banco SQLite e os artefatos.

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
| Réplicas | 1 |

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

O volume persistente é montado em `/mlflow`, permitindo armazenar tanto o banco de metadados quanto os arquivos dos artefatos fora do ciclo de vida do container.

Dessa forma, os dados permanecem disponíveis mesmo quando o Pod é recriado.

## 2. Service do MLflow

Para disponibilizar o servidor MLflow aos demais componentes do cluster, foi criado o recurso Service denominado `mlflow`.

Manifesto `mlflow-service.yaml`:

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
    - name: http
      protocol: TCP
      port: 5000
      targetPort: 5000
```

O Service utiliza o tipo `ClusterIP`, que disponibiliza um endereço interno ao cluster Kubernetes.

Seu funcionamento depende do seletor:

```yaml
selector:
  app: mlflow
```

Esse seletor identifica os Pods que possuem o label `app: mlflow`, definido no Deployment do MLflow.

O tráfego recebido na porta `5000` do Service é encaminhado para a porta `5000` dos Pods selecionados.

A API FastAPI utiliza o endereço:

```text
http://mlflow:5000
```

Esse endereço é resolvido pelo DNS interno do Kubernetes, permitindo a comunicação entre os componentes sem depender diretamente dos IPs dos Pods.

Para acessar a interface do MLflow durante o desenvolvimento, foi utilizado:

```powershell
kubectl port-forward service/mlflow 5001:5000
```

## 3. Deployment da API FastAPI

A API de inferência é executada pelo recurso `api-deployment`.

Sua configuração utiliza a imagem publicada no Docker Hub e um volume persistente para armazenar o banco de dados das predições.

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

O Deployment utiliza as seguintes variáveis de ambiente:

```yaml
env:
  - name: MLFLOW_TRACKING_URI
    value: http://mlflow:5000
  - name: DATABASE_PATH
    value: /app/data/api/api_predictions.db
```

A API carrega o modelo registrado no MLflow por meio do alias `champion`:

```python
MODEL_NAME = "breast-cancer-classifier"
MODEL_ALIAS = "champion"
MODEL_URI = f"models:/{MODEL_NAME}@{MODEL_ALIAS}"
```

Durante a inicialização da aplicação, o modelo é carregado e disponibilizado para as requisições de inferência.

O Deployment também utiliza um volume persistente montado em `/app/data/api`, garantindo a persistência do banco de dados das predições.

## 4. Service da API FastAPI

Inicialmente, o acesso à API era realizado diretamente pelo Deployment, utilizando `kubectl port-forward`.

Posteriormente, foi criado um Service próprio para a FastAPI, denominado `api`.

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

Assim, o Service identifica automaticamente os Pods da FastAPI e encaminha as requisições recebidas na porta `8000` para a porta `8000` dos containers.

Com essa configuração, a API passa a possuir um endereço interno estável:

```text
http://api:8000
```

Esse endereço pode ser utilizado por outros componentes do cluster para acessar a aplicação.

Para acessar a documentação Swagger durante os testes, foi utilizado:

```powershell
kubectl port-forward service/api 8002:8000
```

A documentação ficou disponível em:

```text
http://localhost:8002/docs
```

O retorno HTTP `200 OK` confirmou a disponibilidade da documentação da API por meio do Service Kubernetes.

## 5. Diferença entre o acesso pelo Deployment e pelo Service

A utilização do comando `port-forward` diretamente no Deployment e posteriormente no Service permitiu observar a diferença entre esses recursos.

**Acesso pelo Deployment:**

```powershell
kubectl port-forward deployment/api-deployment 8002:8000
```

Nesse caso, o Kubernetes encaminha o tráfego para um Pod associado ao Deployment.

**Acesso pelo Service:**

```powershell
kubectl port-forward service/api 8002:8000
```

Nesse caso, o encaminhamento é realizado por meio do Service, que utiliza seus seletores para identificar os Pods disponíveis.

A principal vantagem do Service é fornecer um ponto de acesso estável, sem que os consumidores precisem conhecer os IPs individuais dos Pods.

Isso também facilita a escalabilidade: caso o Deployment passe a executar múltiplas réplicas, o Service poderá encaminhar o tráfego para os Pods selecionados.

## 6. Verificação dos recursos

Os recursos implantados podem ser consultados por meio dos seguintes comandos:

```powershell
kubectl get deployments
kubectl get pods -o wide
kubectl get services
kubectl get endpoints
```

Durante a validação, os Deployments e Pods apresentaram os seguintes estados:

| Deployment | Réplicas desejadas | Disponíveis |
|---|---:|---:|
| `api-deployment` | 1 | 1 |
| `mlflow-deployment` | 1 | 1 |

Os Services foram identificados com a seguinte configuração:

| Nome | Tipo | Porta |
|---|---|---:|
| `mlflow` | ClusterIP | 5000 |
| `api` | ClusterIP | 8000 |

A consulta dos endpoints confirmou que o Service `api` identificou o Pod da FastAPI:

```text
NAME   ENDPOINTS
api    10.244.1.10:8000
```

Isso demonstra que o seletor do Service corresponde corretamente ao label do Pod.

## 7. Atualização do Deployment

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

Esse procedimento permite recriar os Pods gerenciados pelo Deployment, mantendo a configuração declarada no manifesto.

Também é útil quando se deseja reinicializar a aplicação após alterações externas, como a atualização do alias `champion` no MLflow Model Registry, para que a API execute novamente seu processo de inicialização e carregamento do modelo.

## Resultado

A implantação no Kubernetes permitiu separar o gerenciamento do MLflow e da API de inferência em Deployments independentes, cada um associado ao seu próprio Service.

Os Deployments são responsáveis por manter os Pods em execução e controlar suas atualizações, enquanto os Services fornecem endereços estáveis para a comunicação entre os componentes.

A comunicação interna ocorre por meio dos endereços DNS:

- MLflow: `http://mlflow:5000`.
- FastAPI: `http://api:8000`.

O acesso externo durante o desenvolvimento continua sendo realizado por `kubectl port-forward`, pois ambos os Services utilizam o tipo `ClusterIP`.

Essa organização estabelece a base para as próximas etapas de escalabilidade, exposição dos serviços e gerenciamento da aplicação em ambiente orquestrado.