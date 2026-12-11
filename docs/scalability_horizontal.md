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

O **Deployment** não gerencia diretamente os containers. Ele gerencia um **ReplicaSet**, que é responsável por criar e manter a quantidade desejada de **Pods.**

A estrutura de gerenciamento pode ser representada da seguinte maneira:

![Relacao_deploy_replica_pods](images/relacao_deploy_replicaset_.jpeg)

> Dessa forma, quando a quantidade de réplicas é alterada no **Deployment**, o **ReplicaSet** ajusta a quantidade de **Pods** para corresponder ao estado desejado.