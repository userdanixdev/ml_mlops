# Kubernetes

O **Kubernetes (K8s)** é uma plataforma de código aberto utilizada para orquestrar containers. Sua principal função é automatizar a implantação, o gerenciamento, a escalabilidade e a recuperação de aplicações executadas em containers.

Enquanto o **Docker** permite construir e executar containers, o **Kubernetes** atua em uma camada superior, gerenciando esses containers de maneira automatizada.

Em ambientes com múltiplos serviços e instâncias, essa capacidade torna-se especialmente importante, pois permite controlar a disponibilidade das aplicações, distribuir requisições e administrar os recursos computacionais.

## Uso do Kubernetes para o projeto MLOps

Neste projeto, o **Docker** foi utilizado para containerizar os serviços responsáveis pela disponibilização e gerenciamento da solução de **Machine Learning.** As imagens dos serviços foram publicadas no **Docker Hub**, permitindo que sejam utilizadas em diferentes ambientes sem a necessidade de reconstruir as aplicações.

Com a introdução do **Kubernetes**, o projeto avança da execução de containers para a orquestração dos serviços. Essa etapa permite explorar recursos importantes para aplicações de Machine Learning em produção, como:

- **Escalabilidade horizontal:** aumentar ou reduzir a quantidade de instâncias da API conforme a necessidade.
- **Self-healing:** recriar Pods quando falhas são identificadas.
- **Balanceamento de carga:** distribuir requisições entre instâncias disponíveis.
- **Gerenciamento declarativo:** definir o estado desejado da infraestrutura por meio de arquivos YAML.
- **Atualizações controladas:** atualizar aplicações sem precisar gerenciar manualmente cada instância.
- **Persistência:** manter dados importantes mesmo quando os Pods são recriados.

> Dessa forma, o Kubernetes complementa a infraestrutura construída com **Docker**, aproximando o projeto de um cenário de implantação e operação de aplicações de **Machine Learning** em produção.

## Arquitetura do Kubernetes

Um cluster Kubernetes é composto por dois elementos principais:

![Kubernetes](images/kbernetes_fluxo.png)

### Control Plane

É responsável pelo gerenciamento e controle do **cluster**. Entre suas principais responsabilidades estão:

- **API Server:** recebe e processa as solicitações de gerenciamento do cluster.
- **Scheduler:** seleciona os Nodes onde os Pods serão executados.
- **Controller Manager:** executa os controladores responsáveis por manter o estado desejado dos recursos.
- **etcd:** armazena os dados de configuração e estado do cluster.

### Worker Nodes

São responsáveis pela execução das aplicações. Seus principais componentes incluem:

- **Kubelet:** agente responsável por garantir que os Pods definidos sejam executados no Node.
- **Container Runtime:** executa os containers.
- **Kube-proxy:** implementa regras de rede para os Services, quando utilizado no cluster.

## Principais recursos utilizados no Kubernetes

Durante a implementação, serão utilizados os seguintes recursos:

| Recurso | Responsabilidade |
|---|---|
| Cluster | Ambiente que reúne os recursos gerenciados pelo Kubernetes. |
| Node | Máquina responsável por executar os Pods ou controlar o cluster. |
| Pod | Menor unidade de execução do Kubernetes, contendo um ou mais containers. |
| Deployment | Gerencia a implantação, atualização e quantidade de réplicas dos Pods. |
| Service | Disponibiliza um ponto de acesso estável para os Pods. |
| Persistent Volume | Representa um recurso de armazenamento persistente. |
| Persistent Volume Claim | Solicita armazenamento persistente para uma aplicação. |

Para desenvolver e testar a orquestração sem depender inicialmente de uma infraestrutura em nuvem, foi escolhido o **Kubernetes** integrado ao **Docker Desktop**. Essa configuração permite executar um cluster local utilizando o `kind` (Kubernetes IN Docker), que utiliza containers **Docker** como **Nodes do Kubernetes.**

A criação do ambiente foi realizada pelo **Docker Desktop**, na seção Kubernetes, selecionando o provisionamento com `kind`.

A configuração planejada contempla dois Nodes:

- **1 Control Plane:** responsável pelo gerenciamento do cluster.
- **1 Worker Node:** destinado à execução das aplicações.

**Durante essa etapa, são preparados os componentes necessários para o funcionamento do ambiente, incluindo o Control Plane, os Nodes e os serviços internos do Kubernetes.**

## Verificação do ambiente

Após a inicialização do Kubernetes pelo **Docker Desktop**, foram executados comandos utilizando o `kubectl` para verificar a disponibilidade dos **Nodes**, o funcionamento dos componentes internos e o contexto ativo do cluster.

#### Verificação dos Nodes

Comando executado:

```powershell
kubectl get nodes
```

Resultado:

```text
NAME                    STATUS   ROLES           AGE     VERSION
desktop-control-plane   Ready    control-plane   4m32s   v1.36.1
desktop-worker          Ready    <none>          4m20s   v1.36.1
```

O resultado confirma a disponibilidade dos dois Nodes configurados:

- `desktop-control-plane`: responsável pelo gerenciamento do cluster.
- `desktop-worker`: responsável pela execução das aplicações.

> Ambos apresentam o status `Ready`, indicando que estão disponíveis para receber e executar workloads.

Comando executado:

```powershell
kubectl get pods -A
```

Resultado:

```text
NAMESPACE            NAME                                            READY   STATUS    RESTARTS   AGE
kube-system          coredns-589f44dc88-s9sq8                        1/1     Running   0          4m31s
kube-system          coredns-589f44dc88-vx55j                        1/1     Running   0          4m31s
kube-system          etcd-desktop-control-plane                      1/1     Running   0          4m39s
kube-system          kindnet-pq2pn                                   1/1     Running   0          4m28s
kube-system          kindnet-wxbrh                                   1/1     Running   0          4m31s
kube-system          kube-apiserver-desktop-control-plane            1/1     Running   0          4m39s
kube-system          kube-controller-manager-desktop-control-plane   1/1     Running   0          4m39s
kube-system          kube-proxy-m2n2g                                1/1     Running   0          4m28s
kube-system          kube-proxy-tk4rt                                1/1     Running   0          4m31s
kube-system          kube-scheduler-desktop-control-plane            1/1     Running   0          4m39s
local-path-storage   local-path-provisioner-855c7b7774-9c2c2         1/1     Running   0          4m31s
```

*Todos os Pods apresentados estão com status `Running`, sem reinicializações registradas.*

Entre os componentes identificados, destacam-se:

- **CoreDNS:** responsável pela resolução de nomes dentro do cluster.
- **etcd:** armazenamento dos dados e do estado do cluster.
- **API Server:** ponto de comunicação entre usuários, ferramentas e Kubernetes.
- **Controller Manager:** executa os controladores que mantêm o estado desejado dos recursos.
- **Scheduler:** responsável pela alocação dos Pods nos Nodes.
- **Kube-proxy:** implementa regras de rede utilizadas pelos Services.
- **Kindnet:** componente responsável pela conectividade de rede entre os Nodes.
- **Local Path Provisioner:** permite provisionar volumes de armazenamento locais.

A verificação confirmou que:

- Os dois Nodes foram inicializados corretamente.
- Ambos estão disponíveis com status `Ready`.
- Os componentes internos do Kubernetes estão em execução.
- O contexto ativo está configurado corretamente.
- O ambiente está preparado para receber as aplicações containerizadas do projeto.

> O cluster **Kubernetes** local foi inicializado e validado com sucesso. Com isso, a infraestrutura está pronta para avançar para a implantação dos serviços **FastAPI** e **MLflow**, utilizando as imagens previamente publicadas no **Docker Hub.**

## 7. Próximas etapas

Com o ambiente Kubernetes preparado, o próximo passo será configurar os recursos necessários para implantar os serviços do projeto.

A implementação contemplará:

1. Criação dos arquivos YAML de configuração.
2. Deployment da API FastAPI.
3. Configuração de duas réplicas da API.
4. Criação do Service para disponibilizar a API.
5. Deployment do MLflow.
6. Configuração de armazenamento persistente para os dados do MLflow.
7. Testes de escalabilidade e recuperação de Pods.

Ao final dessa etapa, os serviços que anteriormente eram executados por meio do Docker Compose estarão sendo gerenciados pelo Kubernetes.

