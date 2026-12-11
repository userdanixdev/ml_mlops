## **Replicação de aplicações**

Imagine que sua **API FastAPI** recebe muitas requisições simultâneas. Em vez de executar apenas um **Pod**, você pode configurar três réplicas no Deployment:

```yaml
spec:
  replicas: 3
```

**O Kubernetes manterá três Pods da API em execução. Mais precisamente, o Deployment é responsável por garantir que a quantidade desejada de Pods esteja em execução.**


```text
                 API Deployment
                 (3 réplicas)
                       |
          +------------+------------+
          |            |            |
        Pod 1         Pod 2         Pod 3
        FastAPI       FastAPI       FastAPI
          |            |            |
          +------------+------------+
                       |
                  API Service
                       |
             Distribuição de tráfego
```

*Já o **Service** fornece um endereço estável e distribui as requisições entre os Pods disponíveis.*

Os recursos do Kubernetes possuem responsabilidades diferentes:

| Recurso | Responsabilidade |
|---|---|
| **Deployment** | Cria, replica e mantém os Pods em execução. |
| **Pod** | Executa os containers da aplicação. |
| **Service** | Fornece um endereço estável e distribui o tráfego entre os Pods selecionados. |
| **PVC** | Permite persistir dados independentemente do ciclo de vida dos Pods. |

No projeto, os recursos possuem as seguintes responsabilidades:

- `api-deployment`: controla as réplicas da aplicação FastAPI.
- `api-service`: permite acessar a API e encaminhar requisições aos Pods.
- `mlflow-deployment`: controla a execução do MLflow.
- `mlflow-service`: permite a comunicação com o MLflow.

## **E se um Pod apresentar falha?**

Uma das principais vantagens do **Kubernetes** é a capacidade de manter a quantidade desejada de réplicas em execução. 

Imagine que existam três réplicas da **API** e uma delas apresente uma falha. O **Kubernetes** identifica que a quantidade de **Pods** em execução está abaixo do valor definido no **Deployment** e tenta criar outro **Pod** para restabelecer o estado desejado. 

## **Posso aumentar e diminuir as réplicas?**

O **Kubernetes** permite alterar manualmente a quantidade de réplicas de uma aplicação. Para aumentar a quantidade de réplicas da **API** para cinco, utilize:

```powershell
kubectl scale deployment api-deployment --replicas=5
```

Para retornar a duas réplicas:

```powershell
kubectl scale deployment api-deployment --replicas=2
```

O Kubernetes permite gerenciar aplicações distribuídas em containers, oferecendo recursos de replicação, recuperação de falhas, comunicação entre serviços e escalabilidade horizontal. No projeto **MLOps**, essas funcionalidades permitem expandir a aplicação **FastAPI** conforme a demanda, mantendo o gerenciamento dos componentes **MLflow** e **FastAPI** de maneira independente.

**É importante destacar que a replicação de Pods não significa necessariamente maior capacidade de processamento:** os recursos disponíveis no cluster, como CPU e memória, também precisam comportar as réplicas adicionais.

## **Escalabilidade Horizontal**

A escalabilidade horizontal consiste em aumentar ou diminuir a quantidade de réplicas de uma aplicação, permitindo distribuir a carga de trabalho entre diferentes Pods.

No **Kubernetes**, essa operação pode ser realizada por meio do recurso **Deployment**, que gerencia um ReplicaSet responsável por manter a quantidade desejada de **Pods** em execução.

### **Aumentando a quantidade de réplicas**

Inicialmente, a aplicação FastAPI estava executando com apenas uma réplica:

```powershell
kubectl get deployments
```

Para demonstrar a escalabilidade horizontal, a quantidade de réplicas da API foi aumentada de uma para três utilizando o comando:

```powershell
kubectl scale deployment api-deployment --replicas=3
```

O comando retornou:

```text
deployment.apps/api-deployment scaled
```

Em seguida, foi realizada a verificação dos Pods:

```powershell
kubectl get pods -o wide
```

**Resultado obtido:**

```text
NAME                                 READY   STATUS    IP
api-deployment-b59cbdc95-5hw7c       1/1     Running   10.244.1.3
api-deployment-b59cbdc95-clq2w       1/1     Running   10.244.1.4
api-deployment-b59cbdc95-cx2kp       1/1     Running   10.244.1.5
mlflow-deployment-6b8dc56ff8-kpzft   1/1     Running   10.244.1.2
```

**O resultado demonstra que o Kubernetes criou duas novas réplicas da API, mantendo três Pods em execução, cada um com seu próprio endereço IP interno.**

A configuração também pode ser confirmada pelo Deployment:

```powershell
kubectl get deployment api-deployment
```

```text
NAME             READY   UP-TO-DATE   AVAILABLE
api-deployment   3/3     3            3
```

> O indicador `3/3` confirma que as três réplicas desejadas estão disponíveis.

### **Relação entre Deployment, ReplicaSet e Pods**

O Deployment não gerencia diretamente os containers. Ele gerencia um ReplicaSet, que é responsável por criar e manter a quantidade desejada de Pods.

A estrutura de gerenciamento pode ser representada da seguinte maneira:

![Relacao_deploy_replica_pods](images/relacao_deploy_replicaset_.jpeg)

> Dessa forma, quando a quantidade de réplicas é alterada no **Deployment**, o **ReplicaSet** ajusta a quantidade de **Pods** para corresponder ao estado desejado.

### **Verificando o Service e os Endpoints**

Após aumentar a quantidade de réplicas, foi necessário verificar como o Service da API reconheceu os novos Pods. No projeto, o Service está identificado pelo nome `api` e utiliza o tipo `ClusterIP`. 

Para consultar suas configurações, foi executado:

```powershell
kubectl describe service api
```

**Resultado obtido:**

```text
Name:        api
Namespace:   default
Selector:    app=mlops-api
Type:        ClusterIP
IP:          10.96.3.235
Port:        8000/TCP
TargetPort:  8000/TCP

Endpoints:
10.244.1.3:8000
10.244.1.4:8000
10.244.1.5:8000
```

O resultado demonstra que o **Service** continua utilizando um único endereço **IP** interno, `10.96.3.235`, enquanto seus **Endpoints** apontam para os três Pods da **API.**

> Isso demonstra que o Service reconheceu as três réplicas por meio do seletor `app=mlops-api`.

### **Arquitetura após a replicação**

*A arquitetura resultante pode ser representada da seguinte forma:*


![arquitetura](images/arquitetura_afeter_replication.jpeg)

> O **Deployment** controla a quantidade de réplicas, enquanto o **ReplicaSet** mantém os **Pods** correspondentes. Já o **Service** fornece um endereço interno estável e encaminha o tráfego para os **Pods** selecionados que estejam aptos a receber requisições.

**É importante destacar que não foi necessário criar novos Services para atender às réplicas adicionais.** O mesmo Service passou a reconhecer os três Pods, mantendo seu endereço ClusterIP.

### **Considerações**

O experimento demonstrou, na prática, a escalabilidade horizontal da **API FastAPI** no **Kubernetes.**

A aplicação passou de uma para três réplicas sem a necessidade de criar novos **Deployments** ou **Services**. Além disso, foi possível verificar que cada Pod recebeu um endereço **IP próprio**, enquanto o **Service** manteve um único endereço interno para acesso à aplicação.

Essa configuração estabelece a base para os próximos experimentos, nos quais serão avaliadas a recuperação automática de falhas e a capacidade do **Kubernetes** de manter a quantidade desejada de réplicas.
