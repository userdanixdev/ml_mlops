# Vertical
A escalabilidade vertical consiste em aumentar ou reduzir os recursos computacionais disponíveis para os containers, principalmente **CPU** e **memória RAM.** Diferentemente da escalabilidade horizontal, que altera a quantidade de réplicas de uma aplicação, a escalabilidade vertical modifica os recursos destinados a cada Pod.

Antes de configurar os limites de recursos, é importante verificar a capacidade computacional disponível no cluster **Kubernetes.** 

Para identificar os **Nodes** e suas características, foi executado:

```powershell
kubectl get nodes -o wide
```

O cluster apresentou dois Nodes:

- `desktop-control-plane`: responsável pelo plano de controle do Kubernetes.
- `desktop-worker`: responsável pela execução das aplicações.

![nodes_verifications](images/verification_nodes.png)

O ambiente utiliza **Debian GNU/Linux 13**, kernel **Linux** executado sobre **WSL2** e containerd como runtime de containers.

> Essa configuração demonstra que, embora o sistema operacional principal seja **Windows**, o Kubernetes está sendo executado em um ambiente **Linux** disponibilizado pelo **Docker Desktop**, utilizando o **Kind** para criar os **Nodes**.

Para consultar os recursos disponíveis no **Worker Node**, foi utilizado:

```text
kubectl describe node desktop-worker

Name:               desktop-worker
Roles:              <none>
Labels:             beta.kubernetes.io/arch=amd64
                    beta.kubernetes.io/os=linux
                    kubernetes.io/arch=amd64
                    kubernetes.io/hostname=desktop-worker
                    kubernetes.io/os=linux
Annotations:        node.alpha.kubernetes.io/ttl: 0
                    volumes.kubernetes.io/controller-managed-attach-detach: true
CreationTimestamp:  Wed, 09 Dec 2026 16:38:40 -0300
Taints:             <none>
Unschedulable:      false
Lease:
  HolderIdentity:  desktop-worker
  AcquireTime:     <unset>
  RenewTime:       Fri, 11 Dec 2026 13:02:23 -0300
Conditions:
  Type             Status  LastHeartbeatTime                 LastTransitionTime                Reason                       Message
  ----             ------  -----------------                 ------------------                ------                       -------
  MemoryPressure   False   Fri, 11 Dec 2026 13:02:08 -0300   Wed, 09 Dec 2026 16:38:40 -0300   KubeletHasSufficientMemory   kubelet has sufficient memory available
  DiskPressure     False   Fri, 11 Dec 2026 13:02:08 -0300   Wed, 09 Dec 2026 16:38:40 -0300   KubeletHasNoDiskPressure     kubelet has no disk pressure
  PIDPressure      False   Fri, 11 Dec 2026 13:02:08 -0300   Wed, 09 Dec 2026 16:38:40 -0300   KubeletHasSufficientPID      kubelet has sufficient PID available
  Ready            True    Fri, 11 Dec 2026 13:02:08 -0300   Wed, 09 Dec 2026 16:38:58 -0300   KubeletReady                 kubelet is posting ready status
Addresses:
  InternalIP:  172.19.0.2
  Hostname:    desktop-worker
Capacity:
  cpu:                4
  ephemeral-storage:  1055762868Ki
  hugepages-2Mi:      0
  memory:             5780004Ki
  pods:               110
Allocatable:
  cpu:                4
  ephemeral-storage:  1055762868Ki
  hugepages-2Mi:      0
  memory:             5780004Ki
  pods:               110
System Info:
  Machine ID:                 4ce05df33c074f9aa87af61398d3e793
  System UUID:                4ce05df33c074f9aa87af61398d3e793
  Boot ID:                    7d5c9072-d6ba-4db9-b4b8-40b5f7e4f49d
  Kernel Version:             6.18.58.1-microsoft-standard-WSL2
  OS Image:                   Debian GNU/Linux 13 (trixie)
  Operating System:           linux
  Architecture:               amd64
  Container Runtime Version:  containerd://2.3.1
  Kubelet Version:             v1.36.1
PodCIDR:                      10.244.1.0/24
PodCIDRs:                     10.244.1.0/24
ProviderID:                   kind://docker/desktop/desktop-worker
Non-terminated Pods:          (6 in total)
  Namespace       Name                                  CPU Requests  CPU Limits  Memory Requests  Memory Limits  Age
  ---------       ----                                  ------------  ----------  ---------------  -------------  ---
  default         api-deployment-b59cbdc95-5hw7c        0 (0%)        0 (0%)      0 (0%)           0 (0%)         39h
  default         api-deployment-b59cbdc95-clq2w        0 (0%)        0 (0%)      0 (0%)           0 (0%)         14h
  default         api-deployment-b59cbdc95-cx2kp        0 (0%)        0 (0%)      0 (0%)           0 (0%)         14h
  default         mlflow-deployment-6b8dc56ff8-kpzft    0 (0%)        0 (0%)      0 (0%)           0 (0%)         43h
  kube-system     kindnet-pq2pn                         100m (2%)     100m (2%)   50Mi (0%)        50Mi (0%)      44h
  kube-system     kube-proxy-m2n2g                      0 (0%)        0 (0%)      0 (0%)           0 (0%)         44h
Allocated resources:
  (Total limits may be over 100 percent, i.e., overcommitted.)
  Resource           Requests   Limits
  --------           --------   ------
  cpu                100m (2%)  100m (2%)
  memory             50Mi (0%)  50Mi (0%)
  ephemeral-storage  0 (0%)     0 (0%)
  hugepages-2Mi      0 (0%)     0 (0%)
Events:
  Type    Reason          Age   From             Message
  ----    ------          ----  ----             -------
  Normal  RegisteredNode  57m   node-controller  Node desktop-worker event: Registered Node desktop-worker in Controller
Entre as informações retornadas, destacam-se:

| Recurso | Capacidade disponível |
|---|---:|
| CPU | 4 cores |
| Memória RAM | 5.780.004 KiB (aproximadamente 5,51 GiB) |
| Pods | 110 |
```

*Esses valores representam os recursos que o **Kubernetes** reconhece como disponíveis no **Node**, não necessariamente toda a capacidade física do computador.*

A análise também permitiu identificar os recursos declarados pelos **Pods** em execução. No momento da inspeção, os containers da **API FastAPI** e do **MLflow** não possuíam configurações explícitas de `requests` e `limits`.

O resumo apresentado pelo Kubernetes foi:

| Recurso | Requests | Limits |
|---|---:|---:|
| CPU | 100m (2%) | 100m (2%) |
| Memória | 50Mi (0%) | 50Mi (0%) |

> Esses valores correspondem aos recursos declarados pelos componentes do cluster que possuíam configurações explícitas. A ausência de `requests` e `limits` nos containers da aplicação não significa que eles não estejam consumindo **CPU** ou memória. Significa apenas que não foram definidos valores específicos para esses recursos nos manifests dos **Deployments.**

## Requests e Limits

No **Kubernetes**, os parâmetros `requests` e `limits` permitem definir como os recursos computacionais serão disponibilizados e controlados para cada container.

- **Requests:** representam a quantidade de **CPU** e memória solicitada pelo container. São utilizados pelo Kubernetes durante o agendamento dos Pods nos Nodes.
- **Limits:** estabelecem o limite máximo de recursos que o **container** pode utilizar.

Exemplo de configuração:

```yaml
resources:
  requests:
    cpu: "250m"
    memory: "256Mi"
  limits:
    cpu: "500m"
    memory: "512Mi"
```

> Nesse exemplo, o container solicita **250 milésimos de CPU e 256 MiB de memória**, podendo utilizar até **500 milésimos de CPU e 512 MiB** de memória. Como a **API FastAPI** está configurada com três réplicas, esses valores seriam aplicados individualmente a cada **Pod**. Portanto, o consumo agregado solicitado pela **API** seria multiplicado pela quantidade de réplicas.

# Metrics Server

Nesta etapa, foi instalado e configurado o **Metrics Server** no Kubernetes, permitindo consultar o consumo de **CPU e memória dos Nodes e **Pods** do cluster. O objetivo foi obter métricas reais de utilização dos recursos computacionais para orientar o dimensionamento vertical dos componentes da arquitetura MLOps.

A instalação foi realizada utilizando o manifesto oficial do projeto:

```powershell
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
```

> **Após a instalação, o Deployment apresentou falhas de inicialização e indisponibilidade das métricas.**

Durante a análise dos logs do Metrics Server, foi identificado que a comunicação com os Kubelets dos Nodes apresentava erros de validação dos certificados TLS:

```text
tls: failed to verify certificate:
x509: cannot validate certificate for 172.19.0.4
because it doesn't contain any IP SANs
```

O mesmo problema ocorria no segundo **Node** do cluster. Como se trata de um ambiente local de desenvolvimento com **Docker Desktop** e Kubernetes, foi adicionada a seguinte configuração ao container do **Metrics Server:**

```text
--kubelet-insecure-tls
```

Essa opção desativa a validação dos certificados **TLS** apresentados pelos Kubelets durante a coleta de métricas.

A alteração foi aplicada ao Deployment:

```powershell
kubectl patch deployment metrics-server -n kube-system --type=strategic --patch-file $patchFile --request-timeout=30s
```

Após a aplicação, foi realizada a verificação dos argumentos configurados:

```powershell
kubectl get deployment metrics-server -n kube-system -o jsonpath="{.spec.template.spec.containers[0].args}"
```

**Observação:** a opção `--kubelet-insecure-tls` é utilizada neste laboratório local e não é recomendada para ambientes de produção, nos quais a validação dos certificados deve ser mantida.

A resolução envolveu a reinicialização do **Docker Desktop** e ajustes na configuração **TLS** do **Metrics Server.**
Para consultar o diagnóstico completo, os procedimentos realizados e a solução aplicada, acesse a issue:

[**Ver issue: Timeout no Handshake TLS da API do Kubernetes**](https://github.com/userdanixdev/ml_mlops/issues/2https://github.com/userdanixdev/ml_mlops/issues/2){ .md-button}

*Com o Pod em execução, foi possível consultar as métricas disponibilizadas pelo Metrics Server.*

Dessa forma exectando pelo terminal o comando:

```powershell
kubectl top nodes
```

Os resultados obtidos foram:

| Node | CPU | CPU (%) | Memória | Memória (%) |
|---|---:|---:|---:|---:|
| desktop-control-plane | 369m | 9% | 688Mi | 12% |
| desktop-worker | 190m | 4% | 3312Mi | 58% |

> Os resultados demonstraram maior utilização de memória no `desktop-worker`, indicando uma concentração dos recursos utilizados pelas aplicações nesse **Node.**

Para consultar o consumo individual dos componentes, foi executado:

```powershell
kubectl top pods -n default
```

Resultados obtidos:

| Pod | CPU | Memória |
|---|---:|---:|
| api-deployment-b59cbdc95-5hw7c | 4m | 220Mi |
| api-deployment-b59cbdc95-clq2w | 3m | 218Mi |
| api-deployment-b59cbdc95-cx2kp | 2m | 218Mi |
| mlflow-deployment-6b8dc56ff8-kpzft | 29m | 2441Mi |

> A análise demonstrou que o **MLflow** apresenta o maior consumo de memória entre os componentes monitorados, enquanto as três réplicas da FastAPI apresentam consumo semelhante.

### Configuração de Requests e Limits da API

Inicialmente, os **Pods** não possuíam valores definidos para **CPU Requests**, CPU Limits**, **Memory Requests** e **Memory Limits**. Para melhorar o gerenciamento dos recursos do cluster, foram configurados valores de solicitação e limite de consumo para os containers da **API.**

A configuração foi realizada diretamente no **Deployment** utilizando o comando:

```powershell
kubectl set resources deployment api-deployment `
  --requests=cpu=100m,memory=256Mi `
  --limits=cpu=500m,memory=512Mi
```

Os valores definidos foram:

| Recurso | Requests | Limits |
|---|---:|---:|
| CPU | 100m | 500m |
| Memória | 256Mi | 512Mi |

Como o **Deployment** possui três réplicas, a solicitação total de recursos para os **Pods** da **API** corresponde a:

- **CPU:** 300m.
- **Memória:** 768Mi.

Para acompanhar o rollout, foi utilizado:

```powershell
kubectl rollout status deployment/api-deployment --request-timeout=120s
```

**Resultado:**

```text
deployment "api-deployment" successfully rolled out
```

Posteriormente, as configurações foram verificadas utilizando:

```powershell
kubectl describe deployment api-deployment --request-timeout=120s
```

O resultado confirmou os valores configurados:

```text
Limits:
  cpu:     500m
  memory:  512Mi

Requests:
  cpu:     100m
  memory:  256Mi
```

Também foi confirmada a disponibilidade das três réplicas:

```text
Replicas: 3 desired | 3 updated | 3 total | 3 available | 0 unavailable
```

Após a atualização, foi utilizado o **Metrics Server** para consultar o consumo de **CPU** e memória dos **Pods:**

```powershell
kubectl top pods -n default --request-timeout=120s
```

**Resultado obtido:**

```text
NAME                                 CPU(cores)   MEMORY(bytes)
api-deployment-65bc9d8bc5-jsz8k      3m           214Mi
api-deployment-65bc9d8bc5-p4vns      3m           218Mi
api-deployment-65bc9d8bc5-vsjmj      3m           218Mi
mlflow-deployment-6b8dc56ff8-kpzft   26m          2442Mi
```

![escalabilidade](images/Escalabilidade%20Vertical%20do%20FastAPI%20no%20Kubernetes.png)

> A consulta demonstrou que as três réplicas da **API** continuaram em execução após a configuração, apresentando consumo aproximado de 3m de **CPU** e entre 214Mi e 218Mi de memória por **Pod.**

Para consultar os novos recursos no Worker Node, basta executar novamente o comando:

```
kubectl describe node desktop-worker
```

![vertical](images/vertical_control_.png)

### Nota:

A configuração de **Requests** e **Limits** permite estabelecer referências para o agendamento dos **Pods** e controlar o consumo de recursos computacionais dos containers. O experimento também demonstrou que é possível atualizar os recursos de um **Deployment** sem recriar manualmente sua configuração ou seus **Services**. Com essa alteração, a **API FastAPI** passou a possuir valores explícitos de solicitação e limite de **CPU** e **memória**, enquanto o **Metrics** Server permite acompanhar o consumo efetivo dos recursos.

> **Observação:** os valores configurados representam o dimensionamento inicial da aplicação e podem ser ajustados conforme o comportamento observado durante sua execução.

### Reversão da Escalabilidade Vertical da API

Após a realização dos testes de escalabilidade vertical da **API FastAPI**, foi realizada a reversão das configurações de recursos computacionais do **Deployment**. O objetivo foi restaurar a configuração original do container, removendo os valores explícitos de **CPU** e memória definidos nos campos `requests` e `limits`.

**Criação do arquivo de patch**

Foi criado um arquivo **JSON** para substituir a configuração de recursos do container por um objeto vazio.

Arquivo: `api-resources-patch.json`

```json
[
  {
    "op": "replace",
    "path": "/spec/template/spec/containers/0/resources",
    "value": {}
  }
]
```

**Aplicação da alteração**

O **patch** foi aplicado utilizando o tipo `json`:

```powershell
kubectl patch deployment api-deployment --type=json --patch-file .\api-resources-patch.json
```

**Verificação dos recursos**

Para confirmar a remoção das configurações explícitas, foi executado:

```powershell
kubectl get deployment api-deployment -o jsonpath="{.spec.template.spec.containers[0].resources}"
```

Resultado esperado:

```text
{}
```

**Resultado da reversão**

Foram removidas as seguintes configurações:

| Recurso | Configuração anterior |
|---|---:|
| CPU Request | 100m |
| CPU Limit | 500m |
| Memory Request | 256Mi |
| Memory Limit | 512Mi |

> Com a alteração, o container deixou de possuir solicitações e limites explícitos de **CPU** e memória, retornando ao comportamento original de alocação de recursos do Kubernetes. A quantidade de réplicas do **Deployment** foi preservada, sem alterações na **escalabilidade horizontal.**

**Dessa forma, a API FastAPI retornou à configuração original de recursos computacionais, encerrando os testes de escalabilidade vertical.**


## Considerações

Com essa alteração, as configurações explícitas de **CPU** e memória foram removidas, retornando ao comportamento original de alocação de recursos do **Kubernetes**. A quantidade de réplicas do **Deployment** foi mantida, não sendo realizada nenhuma alteração na escalabilidade horizontal. Dessa forma, a **API FastAPI** retornou à configuração original de recursos computacionais, encerrando os testes de escalabilidade vertical.

A instalação e configuração do **Metrics Server** foram concluídas com sucesso, permitindo a coleta de métricas de utilização de **CPU** e memória dos **Nodes** e **Pods**. 

**As primeiras medições identificaram o MLflow como o componente de maior consumo de memória e demonstraram que todos os Pods da aplicação estão concentrados no `desktop-worker`.**

A inspeção do **Worker Node** permitiu conhecer a capacidade computacional disponível para executar os componentes da arquitetura **MLOps.**
Essa análise é importante antes de configurar a escalabilidade vertical, pois os recursos definidos para os containers precisam ser compatíveis com a capacidade disponível no cluster.






