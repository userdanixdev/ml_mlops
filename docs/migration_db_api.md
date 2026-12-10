# Migração do banco de dados da API para o Kubernetes

Esta etapa tem como objetivo migrar o banco de dados **SQLite** utilizado pela **API** para um volume persistente no **Kubernetes**.

A **API** utiliza o banco `api_predictions.db` para armazenar o histórico das previsões realizadas pelo modelo. Como esse arquivo estava armazenado localmente no projeto, foi necessário transferi-lo para um **PersistentVolumeClaim** **(PVC)**, garantindo que os dados permaneçam disponíveis mesmo quando os Pods forem removidos ou recriados.

O banco do **MLflow** já havia sido migrado anteriormente. Portanto, a **API** possui um volume persistente independente, evitando misturar os dados dos dois serviços.

O banco original fica localizado em:

```text
data/
└── api/
    └── api_predictions.db
```

> A verificação confirmou que o banco estava íntegro e continha a tabela `prediction_logs`, responsável pelo histórico de previsões.

## PersistentVolumeClaim - PVC

Foi criado o arquivo `deploy_kubernetes/api-pvc.yaml`:

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: api-data-pvc
spec:
  accessModes:
    - ReadWriteOnce
  storageClassName: standard
  resources:
    requests:
      storage: 1Gi
```

O **PVC** solicita um volume de 1 GiB utilizando a **StorageClass** `standard`.

> O modo de acesso `ReadWriteOnce` permite que o volume seja montado para leitura e escrita por **Pods** em um único **Node** por vez.

Aplicação do manifesto:

```powershell
kubectl apply -f deploy_kubernetes/api-pvc.yaml
```

Verificação:

```powershell
kubectl get pvc
```

Resultado:

```text
NAME              STATUS   CAPACITY   ACCESS MODES   STORAGECLASS
api-data-pvc      Bound    1Gi        RWO            standard
mlflow-data-pvc   Bound    5Gi        RWO            standard
```

*Inicialmente, o **PVC** apresentou o status `Pending`. Isso ocorreu porque a **StorageClass** utiliza o modo `WaitForFirstConsumer`, aguardando um **Pod** consumir o volume para realizar o provisionamento e o vínculo do armazenamento. Após a criação do **Pod** temporário, o **PVC** passa para `Bound`.*

**Assim, para transferir o banco de dados para o volume persistente, foi criado um Pod temporário.**

Arquivo `deploy_kubernetes/api-migration-pod.yaml`:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: api-migration
spec:
  restartPolicy: Never
  containers:
    - name: migration
      image: python:3.13-slim
      command:
        - sleep
        - infinity
      volumeMounts:
        - name: api-data
          mountPath: /app/data/api
  volumes:
    - name: api-data
      persistentVolumeClaim:
        claimName: api-data-pvc
```

O **Pod** utiliza uma imagem **Python** leve e monta o **PVC** `api-data-pvc` no diretório `/app/data/api`.

Aplicação:

```powershell
kubectl apply -f deploy_kubernetes/api-migration-pod.yaml
```

Acompanhamento:

```powershell
kubectl get pods -w
```

*Após a inicialização, o **Pod** apresenta o status `Running`.*

Com o **Pod** em execução e o volume montado, foi utilizado o comando `kubectl cp` para copiar o banco local para dentro do Kubernetes:

```powershell
kubectl cp .\data\api\api_predictions.db api-migration:/app/data/api/api_predictions.db
```

Após a validação, o Pod utilizado exclusivamente para a migração pode ser removido:

```powershell
kubectl delete pod api-migration
```

A remoção desse **Pod** não exclui o banco de dados, pois os arquivos estão armazenados no **PVC** `api-data-pvc`. O volume persistente permanece disponível para ser utilizado pelo futuro **Deployment** da **API.**

> **Importante:** o **PVC** não deve ser removido durante essa etapa. A **StorageClass** utilizada possui política de recuperação `Delete`, portanto, excluir o **PVC** pode provocar a exclusão do volume e dos dados associados.

## Organização dos volumes persistentes

Ao final desta etapa, o Kubernetes possui dois volumes persistentes independentes:

| PVC | Capacidade | Dados armazenados |
|---|---:|---|
| `mlflow-data-pvc` | 5 GiB | Banco SQLite do MLflow e artefatos dos experimentos |
| `api-data-pvc` | 1 GiB | Banco SQLite do histórico de previsões da API |

*Essa separação mantém os dados de cada serviço organizados e permite que seus respectivos **Pods** sejam recriados sem perder o armazenamento persistente.*

> Com a migração concluída, o próximo passo consiste em configurar o Deployment da API para utilizar o PVC `api-data-pvc`.


> **Consideração sobre SQLite e múltiplas réplicas:** embora o volume `ReadWriteOnce` possa ser montado por múltiplos Pods no mesmo Node, o SQLite possui limitações para operações de escrita concorrentes. Portanto, a utilização de duas réplicas compartilhando o mesmo arquivo SQLite exige atenção à concorrência e ao posicionamento dos Pods. Para uma arquitetura mais robusta, um banco de dados como PostgreSQL é uma alternativa mais adequada.

## Considerações:

A migração do banco de dados da **API** foi concluída com sucesso. O arquivo `api_predictions.db` foi transferido para o volume persistente `api-data-pvc`, e sua integridade foi confirmada dentro do Kubernetes.

Com isso, tanto o **MLflow** quanto a **API** possuem armazenamento persistente independente, preparando a infraestrutura para a implantação dos serviços por meio de Deployments e Services.