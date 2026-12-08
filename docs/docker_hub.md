# Docker Hub

## Introdução

O **Docker Hub** é um serviço de registro de imagens Docker (*Container Registry*) que permite armazenar, compartilhar e distribuir imagens de containers.

Enquanto o GitHub é utilizado para versionar e compartilhar o código-fonte do projeto, o Docker Hub permite disponibilizar as imagens já construídas, facilitando sua distribuição e execução em diferentes ambientes.

Dessa forma, outra pessoa pode obter a imagem publicada e executar a aplicação sem precisar reproduzir manualmente todo o processo de construção do ambiente.

## Docker Hub é gratuito?

O Docker Hub oferece um plano gratuito que atende às necessidades de projetos pessoais e de portfólio.

Entre os recursos disponíveis no plano gratuito estão:

- Repositórios públicos ilimitados.
- Até 1 repositório privado.
- Armazenamento e distribuição de imagens Docker.
- Possibilidade de publicar diferentes versões de uma imagem utilizando tags.

Existem também planos pagos, voltados principalmente para equipes, organizações e necessidades maiores de armazenamento e distribuição.

Para este projeto, a utilização de repositórios públicos no plano gratuito é suficiente. As imagens poderão ser acessadas por outras pessoas sem a necessidade de uma assinatura paga.

*Observação: os limites e benefícios dos planos podem ser alterados pelo Docker.*

## Relação entre GitHub e Docker Hub

Os dois serviços possuem finalidades diferentes e complementares:

| Serviço | Responsabilidade |
|---|---|
| GitHub | Armazenar e versionar o código-fonte, documentação e arquivos de configuração |
| Docker Hub | Armazenar e distribuir as imagens Docker |
| Docker Engine | Criar e executar containers a partir das imagens |

No projeto, o código permanece no GitHub, enquanto as imagens construídas a partir dos Dockerfiles podem ser publicadas no Docker Hub.

## Organização das imagens do projeto

A aplicação possui dois serviços principais:

- **MLflow:** responsável pelo gerenciamento de experimentos, métricas e modelos.
- **FastAPI:** responsável por disponibilizar a API de inferência.

Cada serviço possui sua própria imagem Docker, que pode ser publicada em um repositório separado no Docker Hub.

Exemplo de organização:

```text
Docker Hub
│
├── usuario/mlops-mlflow
│   ├── latest
│   └── v1.0
│
└── usuario/mlops-api
    ├── latest
    └── v1.0
```

As tags permitem identificar versões diferentes das imagens, facilitando o controle das publicações e atualizações.

## Processo de publicação

O processo de disponibilização das imagens envolve algumas etapas:

1. Criar uma conta no Docker Hub.
2. Criar os repositórios para as imagens da aplicação.
3. Autenticar o Docker localmente.
4. Construir as imagens.
5. Identificar as imagens com o nome de usuário e o repositório correspondente.
6. Enviar as imagens para o Docker Hub (*push*).

Exemplo de autenticação:

```bash
docker login
```

Identificação das imagens:

```bash
docker tag ml_mlops-api usuario/mlops-api:latest
docker tag ml_mlops-mlflow usuario/mlops-mlflow:latest
```

Publicação:

```bash
docker push usuario/mlops-api:latest
docker push usuario/mlops-mlflow:latest
```

Os comandos utilizam `usuario` como exemplo. Ele deverá ser substituído pelo nome de usuário cadastrado no Docker Hub.

## Distribuição e execução

Depois de publicadas, as imagens podem ser obtidas em qualquer ambiente que possua Docker instalado.

Por exemplo:

```bash
docker pull usuario/mlops-api:latest
docker pull usuario/mlops-mlflow:latest
```

A partir dessas imagens, o Docker Engine pode criar e executar os respectivos containers.

É importante destacar que o Docker Hub armazena as imagens, não os containers em execução. Os containers são instâncias criadas localmente ou em servidores a partir dessas imagens.

## Considerações finais

A utilização do Docker Hub complementa a estratégia de versionamento e distribuição do projeto.

Com o código-fonte no GitHub e as imagens no Docker Hub, torna-se possível compartilhar tanto a implementação quanto os ambientes já empacotados da aplicação.

Essa organização também prepara o projeto para etapas futuras de implantação em ambientes externos, como servidores e clusters Kubernetes.