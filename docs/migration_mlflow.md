# Migração dos dados do MLflow para o Kubernetes

Durante a implantação do **MLflow** no **Kubernetes**, foi necessário migrar os dados existentes do ambiente **Docker Compose** para o novo ambiente, preservando os experimentos, as execuções (*runs*), os parâmetros, as métricas e os artefatos registrados anteriormente.

> Assim garantimos a continuidade do histórico de experimentação do projeto, sem precisar executar novamente os treinamentos ou perder os registros armazenados.

A migração contemplou dois componentes principais:

- **Banco de dados SQLite:** armazena os metadados do MLflow, incluindo experimentos, execuções, parâmetros e métricas.
- **Diretório de artefatos (`mlruns`):** armazena arquivos associados às execuções, como modelos, gráficos e outros resultados.

No ambiente anterior, os dados estavam organizados no projeto da seguinte maneira:

```text
ml_mlops/
│
├── migration/
│   └── data/
│       ├── mlflow_project_cancer.db
│       └── mlruns/
│
└── deploy_kubernetes/
    ├── mlflow-pvc.yaml
    └── mlflow-deployment.yaml
```

Os arquivos possuíam as seguintes responsabilidades:

| Arquivo ou diretório | Responsabilidade |
|---|---|
| `mlflow_project_cancer.db` | Banco SQLite com os metadados do MLflow |
| `mlruns/` | Diretório com os artefatos das execuções |

> Essa separação é importante porque o banco de dados e os artefatos precisam estar disponíveis para que o **MLflow** consiga recuperar integralmente o histórico de experimentação.

## Armazenamento persistente no Kubernetes

Diferentemente de um contêiner convencional, que pode ser recriado sem preservar seus arquivos internos, o **Kubernetes** permite utilizar volumes persistentes para manter os dados independentemente do ciclo de vida dos **Pods**.

Para isso, foi criado um **PersistentVolumeClaim (PVC)**.

Arquivo: `deploy_kubernetes/mlflow-pvc.yaml`

```yaml
apiVersion: v1
kind: PersistentVolumeClaim

metadata:
  name: mlflow-data-pvc

spec:
  accessModes:
    - ReadWriteOnce

  storageClassName: standard

  resources:
    requests:
      storage: 5Gi
```

O **PVC** solicita um volume de 5 GiB utilizando a **StorageClass** `standard`.

> O modo de acesso `ReadWriteOnce` permite montar o volume para leitura e escrita em um único Node por vez.

Aplicação do manifesto:

```powershell
kubectl apply -f deploy_kubernetes/mlflow-pvc.yaml
```

A verificação foi realizada com:

```powershell
kubectl get pvc
```

> Após a associação do volume, o **PVC** apresentou o estado `Bound`, indicando que o armazenamento persistente estava provisionado.

*Como o volume persistente estava disponível dentro do cluster, foi necessário criar um Pod temporário para realizar a transferência dos arquivos entre o computador local e o armazenamento do Kubernetes.*

> Antes da migração, o Deployment do MLflow foi temporariamente escalado para zero réplicas.

```powershell
kubectl scale deployment mlflow-deployment --replicas=0
```

Essa medida evitou que o **MLflow** acessasse ou modificasse o banco **SQLite** durante a cópia.

A interrupção foi confirmada com:

```powershell
kubectl get pods
```

Com o servidor parado, foi criado o **Pod** temporário de migração.

Arquivo: `deploy_kubernetes/mlflow-migration-pod.yaml`

```yaml
apiVersion: v1
kind: Pod

metadata:
  name: mlflow-migration

spec:
  restartPolicy: Never

  containers:
    - name: migration
      image: python:3.13-slim
      command:
        - sleep
        - infinity

      volumeMounts:
        - name: mlflow-data
          mountPath: /mlflow

  volumes:
    - name: mlflow-data
      persistentVolumeClaim:
        claimName: mlflow-data-pvc
```

O **Pod** utiliza uma imagem **Python** leve e monta o mesmo **PVC** utilizado pelo **MLflow** no caminho `/mlflow`.

Aplicação:

```powershell
kubectl apply -f deploy_kubernetes/mlflow-migration-pod.yaml
```

Verificação:

```powershell
kubectl get pods
```

> Com o Pod em estado `Running`, o volume estava disponível para receber os arquivos.

*A transferência foi realizada utilizando o comando `kubectl cp`, que permite copiar arquivos entre o ambiente local e os contêineres do Kubernetes.*

O banco de dados original foi transferido para o volume persistente:

```powershell
kubectl cp .\migration\data\mlflow_project_cancer.db mlflow-migration:/mlflow/mlflow_project_cancer.db
```

Em seguida, foi transferido o diretório completo de artefatos:

```powershell
kubectl cp .\migration\data\mlruns mlflow-migration:/mlflow/mlruns
```

> Após a transferência, o conteúdo do volume foi conferido e o resultado confirmou a presença dos dois componentes.

*O banco **SQLite** apresentava aproximadamente 1,1 MB, enquanto o diretório de artefatos ocupava aproximadamente 31 MB.*

Antes de reativar o **MLflow**, foi realizada uma verificação da integridade do banco **SQLite.**

O procedimento utilizou o comando `PRAGMA integrity_check`, disponibilizado pelo próprio **SQLite.**

```powershell
kubectl exec mlflow-migration -- python -c "import sqlite3; c=sqlite3.connect('/mlflow/mlflow_project_cancer.db'); print('Integridade:', c.execute('PRAGMA integrity_check').fetchone()[0]); print('Experimentos:', c.execute('SELECT COUNT(*) FROM experiments').fetchone()[0]); print('Runs:', c.execute('SELECT COUNT(*) FROM runs').fetchone()[0])"
```

Resultado obtido:

```text
Integridade: ok
Experimentos: 2
Runs: 5
```

> Essas verificações permitiram confirmar que o banco e o diretório de artefatos estavam presentes no volume persistente.

## Reativação do MLflow

Após concluir a migração e as verificações, o **Pod** temporário foi removido:

```powershell
kubectl delete pod mlflow-migration
```

Em seguida, o **Deployment** original do **MLflow** foi reativado:

```powershell
kubectl scale deployment mlflow-deployment --replicas=1
```

O estado dos **Pods** foi acompanhado com:

```powershell
kubectl get pods -w
```

Os logs do **Deployment** foram consultados para confirmar a inicialização:

```powershell
kubectl logs deployment/mlflow-deployment
```

**O servidor iniciou normalmente, com a aplicação concluindo sua inicialização e disponibilizando o serviço na porta 5000.**

## Verificação da interface do MLflow

O acesso externo temporário foi realizado por meio do encaminhamento de porta:

```powershell
kubectl port-forward service/mlflow 5001:5000
```

A interface ficou disponível em:

```text
http://localhost:5001
```

> *Na interface, foram verificados os experimentos, as execuções e os artefatos anteriormente registrados. A validação visual confirmou que o histórico de experimentação foi preservado após a migração. E a migração foi concluída com sucesso, mantendo os dados anteriores disponíveis no ambiente Kubernetes.*

## Considerações sobre persistência

A utilização de um **PersistentVolumeClaim** permite que os dados permaneçam armazenados mesmo quando um **Pod** é removido ou recriado. Entretanto, é importante observar que o armazenamento utilizado neste projeto é baseado na **StorageClass** `standard`, provisionada pelo ambiente local do **Kubernetes.**

*O volume possui características de armazenamento local, não representando uma solução de armazenamento distribuído ou de alta disponibilidade. Além disso, a política de recuperação do volume deve ser considerada antes de excluir recursos persistentes. A exclusão de um **PVC** pode resultar na remoção dos dados associados, dependendo da política de recuperação configurada.*

**Por esse motivo, os arquivos originais em `migration/data/` foram mantidos como cópia de segurança.**

## Considerações finais:

A migração demonstrou como transportar um serviço de experiment tracking do **Docker Compose** para o Kubernetes sem perder seu histórico de execução. 

O procedimento envolveu a criação de armazenamento persistente, a utilização de um **Pod temporário** para transferência dos arquivos, a validação da integridade do banco **SQLite** e a reativação do serviço. Com isso, o **MLflow** passou a operar no cluster Kubernetes mantendo os experimentos, as execuções e os artefatos anteriormente registrados.

> Essa etapa estabelece a base para a continuidade da implantação dos demais componentes da arquitetura **MLOps**, incluindo a **API** de predição e sua comunicação com o servidor **MLflow.**