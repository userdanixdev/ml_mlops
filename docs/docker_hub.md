# Docker Hub

O **Docker Hub** é um serviço de registro de imagens Docker **(*Container Registry*)** que permite armazenar, compartilhar e distribuir imagens de containers.

Enquanto o **GitHub** é utilizado para versionar e compartilhar o código-fonte do projeto, o **Docker Hub** permite disponibilizar as imagens já construídas, facilitando sua distribuição e execução em diferentes ambientes.

**Dessa forma, outra pessoa pode obter a imagem publicada e executar a aplicação sem precisar reproduzir manualmente todo o processo de construção do ambiente.**

> O Docker Hub oferece um plano gratuito que atende às necessidades de projetos pessoais e de portfólio.
Existem também planos pagos, voltados principalmente para equipes, organizações e necessidades maiores de armazenamento e distribuição. Para este projeto, a utilização de repositórios públicos no plano gratuito é suficiente. As imagens poderão ser acessadas por outras pessoas sem a necessidade de uma assinatura paga.

*No projeto, o código permanece no GitHub, enquanto as imagens construídas a partir dos Dockerfiles podem ser publicadas no Docker Hub.*

## Organização das imagens do projeto

A aplicação possui dois serviços principais:

- **MLflow:** responsável pelo gerenciamento de experimentos, métricas, artefatos e modelos.
- **FastAPI:** responsável por disponibilizar a API de inferência.

Cada serviço possui sua própria imagem Docker. Para centralizar a distribuição, as duas imagens foram publicadas em um único repositório no Docker Hub, utilizando tags distintas para identificar cada serviço.

A organização adotada foi:

```text
Docker Hub
│
└── danielmartinsfranca/project_mlops_mlflow_project_cancer
    │
    ├── api
    └── mlflow
```

![Docker_i](images/hub_docker_tag_images.png)

As imagens estão disponíveis em:

[Imagem da API](https://hub.docker.com/r/danielmartinsfranca/project_mlops_mlflow_project_cancer/tags?name=api){ .md-button}
[Imagem do MLflow](https://hub.docker.com/r/danielmartinsfranca/project_mlops_mlflow_project_cancer/tags?name=mlflow){ .md-button}

**As tags permitem identificar os serviços dentro do mesmo repositório, simplificando a organização e a distribuição das imagens.**

## Configuração do Docker Compose

Após a publicação, o arquivo `compose.yaml` foi atualizado para utilizar diretamente as imagens hospedadas no Docker Hub.

A configuração dos serviços passou a referenciar as respectivas imagens:

```yaml
services:
  mlflow:
    image: danielmartinsfranca/project_mlops_mlflow_project_cancer:mlflow

  api:
    image: danielmartinsfranca/project_mlops_mlflow_project_cancer:api
```

**Com essa configuração, não é mais necessário construir as imagens localmente para executar os serviços. O Docker Compose pode obtê-las diretamente do Docker Hub.**

> É importante destacar que o Docker Hub armazena as imagens, não os containers em execução. Os containers são instâncias criadas localmente ou em servidores a partir dessas imagens.

## Considerações:

A publicação das imagens no **Docker Hub** complementa o versionamento do código-fonte realizado no **GitHub**. E com essa estrutura, o projeto disponibiliza tanto sua implementação quanto as imagens **Docker** necessárias para executar os serviços de **MLflow** e **FastAPI.**

> A utilização do **Docker Compose** permite obter e iniciar os serviços de maneira integrada, reduzindo a necessidade de configurações manuais em novos ambientes. Essa organização também estabelece uma base para as próximas etapas do projeto, especialmente a implantação em ambientes externos e a orquestração dos containers com **Kubernetes.**