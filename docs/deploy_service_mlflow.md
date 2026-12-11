O **MLflow** é executado por meio do recurso `mlflow-deployment`. Sua configuração utiliza uma imagem publicada no **Docker Hub** e um volume persistente para armazenar o banco **SQLite** e os artefatos.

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

> O volume persistente é montado em `/mlflow`, permitindo armazenar tanto o banco de metadados quanto os arquivos dos artefatos fora do ciclo de vida do container.

**Dessa forma, os dados permanecem disponíveis mesmo quando o Pod é recriado.**

## Service do MLflow

Para disponibilizar o servidor **MLflow** aos demais componentes do cluster, foi criado o recurso **Service** denominado `mlflow`.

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

O **Service** utiliza o tipo `ClusterIP`, que disponibiliza um endereço interno ao cluster Kubernetes.

Seu funcionamento depende do seletor:

```yaml
selector:
  app: mlflow
```

> Esse seletor identifica os **Pods** que possuem o label `app: mlflow`, definido no **Deployment** do MLflow. E o tráfego é recebido na porta `5000` do Service.

A API FastAPI utiliza o endereço:

```text
http://mlflow:5000
```

*Esse endereço é resolvido pelo **DNS** interno do **Kubernetes**, permitindo a comunicação entre os componentes sem depender diretamente dos IPs dos **Pods**.*

Para acessar a interface do **MLflow** durante o desenvolvimento, foi utilizado:

```powershell
kubectl port-forward service/mlflow 5001:5000
```
