# Deployments e Services no Kubernetes

Nesta etapa, os serviços **MLflow** e **FastAPI** foram implantados no **Kubernetes** utilizando os recursos **Deployment** e **Service**.

O objetivo é executar os componentes da arquitetura **MLOps** em containers independentes, permitindo o gerenciamento dos **Pods**, a recuperação de aplicações, a atualização das implantações e a comunicação entre serviços.

Para compreender essa arquitetura, é importante distinguir as responsabilidades dos dois recursos:

- **Deployment:** gerencia os Pods da aplicação, definindo a quantidade de réplicas desejada e controlando sua criação, atualização e substituição em caso de falhas.
- **Service:** fornece um ponto de acesso estável aos Pods, utilizando seletores (*selectors*) para identificar as aplicações e encaminhar o tráfego para suas portas correspondentes.

**Enquanto o Deployment mantém as aplicações em execução, o Service facilita sua comunicação dentro do cluster, independentemente das alterações nos endereços IP dos Pods.**

A arquitetura implantada possui dois componentes principais:

- **MLflow:** responsável pelo Tracking, Model Registry e armazenamento dos artefatos.
- **FastAPI:** responsável por disponibilizar o modelo de Machine Learning por meio de uma API de inferência.

![ui_dploy_docker_desk](images/ui_docker_compose_deploy.png)

## Diferença entre o acesso pelo Deployment e pelo Service

A utilização do comando `port-forward` diretamente no **Deployment** e posteriormente no **Service** permitiu observar a diferença entre esses recursos.

**Acesso pelo Deployment:**

```powershell
kubectl port-forward deployment/api-deployment 8002:8000
```

> Nesse caso, o Kubernetes encaminha o tráfego para um Pod associado ao Deployment.

**Acesso pelo Service:**

```powershell
kubectl port-forward service/api 8002:8000
```

**Nesse caso, o encaminhamento é realizado por meio do Service, que utiliza seus seletores para identificar os Pods disponíveis.**

> A principal vantagem do **S**ervice é fornecer um ponto de acesso estável, sem que os consumidores precisem conhecer os **I**Ps individuais dos Pods. E isso também facilita a escalabilidade: caso o **Deployment** passe a executar múltiplas réplicas, o Service poderá encaminhar o tráfego para os Pods selecionados.

Os recursos implantados podem ser consultados por meio dos seguintes comandos:

```powershell
kubectl get deployments
kubectl get pods -o wide
kubectl get services
kubectl get endpoints
```

Durante a validação, os **Deployments** e **Pods** apresentaram os seguintes estados:

| Deployment | Réplicas desejadas | Disponíveis |
|---|---:|---:|
| `api-deployment` | 1 | 1 |
| `mlflow-deployment` | 1 | 1 |

Os **Services** foram identificados com a seguinte configuração:

| Nome | Tipo | Porta |
|---|---|---:|
| `mlflow` | ClusterIP | 5000 |
| `api` | ClusterIP | 8000 |

A consulta dos endpoints confirmou que o **Service** `api` identificou o **Pod** da **FastAPI:**

```text
NAME   ENDPOINTS
api    10.244.1.10:8000
```

Isso demonstra que o seletor do Service corresponde corretamente ao label do Pod.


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

> Esse procedimento permite recriar os **Pods** gerenciados pelo **Deployment**, mantendo a configuração declarada no manifesto. Também é útil quando se deseja reinicializar a aplicação após alterações externas, como a atualização do alias `champion` no **MLflow Model Registry**, para que a **API** execute novamente seu processo de inicialização e carregamento do modelo.

## Considerações:

A implantação no **Kubernetes** permitiu separar o gerenciamento do **MLflow** e da **API de inferência** em **Deployments independentes**, cada um associado ao seu próprio **Service.**

> Os **Deployments** são responsáveis por manter os **Pods** em execução e controlar suas atualizações, enquanto os **Services** fornecem endereços estáveis para a comunicação entre os componentes.

A comunicação interna ocorre por meio dos endereços DNS:

- MLflow: `http://mlflow:5000`.
- FastAPI: `http://api:8000`.


*Essa organização estabelece a base para as próximas etapas de escalabilidade, exposição dos serviços e gerenciamento da aplicação em ambiente orquestrado.*