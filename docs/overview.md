# Containerização do Projeto MLOps com Docker

Esta etapa teve como objetivo containerizar a aplicação **MLOps** desenvolvida com o conjunto de dados **Breast Cancer Wisconsin**, utilizando **Docker e Docker Compose.**

Até então, os componentes do projeto eram executados diretamente no ambiente local, utilizando **Python, Poetry** e os serviços instalados na máquina. A containerização foi adotada para separar os ambientes de execução, padronizar as dependências e permitir que os diferentes serviços funcionem de maneira independente e integrada.

A arquitetura implementada contempla dois serviços principais:

- **MLflow Server:** responsável pelo Tracking, Model Registry e disponibilização dos modelos registrados.
- **FastAPI:** responsável por disponibilizar os endpoints de inferência e consultar o modelo registrado no MLflow.

**Os dois serviços são executados em containers independentes e se comunicam por meio de uma rede gerenciada pelo Docker Compose.**

## Por que utilizar Docker?

O Docker foi escolhido para resolver problemas relacionados à dependência do ambiente local e à necessidade de reproduzir a aplicação em outros computadores. Antes da containerização, a execução dependia diretamente da configuração da máquina, incluindo:

- Versão do Python.
- Dependências instaladas pelo Poetry.
- Configurações do MLflow.
- Caminhos locais dos bancos de dados e artefatos.
- Configurações de execução da API.

**Com o Docker, cada serviço passa a ter seu próprio ambiente de execução, definido por uma imagem.**

Dessa forma, o docker proporciona, principalmente:

- Padronização das dependências.
- Facilidade de reprodução da aplicação.
- Facilidade de implantação em servidores.
- Base para a futura implantação com Kubernetes.

*É importante destacar que o Docker não substitui o desenvolvimento local com Poetry. O ambiente `.venv` continua sendo utilizado para desenvolvimento, testes e execução local, enquanto os containers representam o ambiente de execução da aplicação containerizada.*

## A Escolha do Docker Desktop

O ambiente de desenvolvimento utilizado é **Windows 10 Pro**. E existiam algumas possibilidades para utilizar **Docker** no Windows, como:

- Instalar e configurar manualmente o Docker Engine em um ambiente Linux.
- Utilizar WSL 2 com uma distribuição Linux e configurar o Docker Engine.
- Utilizar Docker Desktop com integração ao WSL 2.

Foi escolhida a terceira alternativa: **Docker Desktop com backend WSL 2**.

O **Docker Desktop** oferece uma interface gráfica para gerenciamento dos containers, imagens, volumes e configurações do **Docker.**
Além de simplificar a instalação e o gerenciamento do **Docker Engine** no Windows.

Alguns pontos que devemos destacar:

- Gerenciamento simplificado do Docker Engine.
- Integração com WSL 2.
- Interface gráfica para acompanhar os containers.
- Integração com Docker Compose.
- Facilidade para iniciar, parar e monitorar serviços.
- Menor necessidade de configuração manual do ambiente Linux.

Durante a instalação, foi necessário compreender a diferença entre essas tecnologias.

**WSL 2**

É a tecnologia do Windows que permite executar um ambiente Linux por meio de uma máquina virtual leve.

**Ubuntu**

É uma distribuição Linux que pode ser instalada dentro do WSL 2. Ela fornece um terminal Linux e ferramentas próprias desse sistema operacional.

**Docker Engine**

É o mecanismo responsável por criar e executar containers.

**Docker Desktop**

É a aplicação que gerencia o Docker Engine no Windows, utilizando o backend WSL 2.

> Uma distribuição Ubuntu não é obrigatória para utilizar Docker Desktop. O Docker Desktop consegue utilizar seu próprio ambiente WSL gerenciado, mesmo quando nenhuma distribuição Linux foi instalada pelo usuário.

## Imagens Docker

Uma **imagem Docker** é um pacote que reúne os arquivos, bibliotecas, dependências e instruções necessários para executar uma aplicação.

Ela funciona como um modelo a partir do qual os containers são criados. Em vez de instalar e configurar manualmente todas as dependências em cada máquina, podemos construir uma imagem com o ambiente já preparado e distribuí-la para outros computadores.

As imagens são construídas a partir de um arquivo chamado **Dockerfile**, que contém as instruções necessárias para montar esse ambiente. Entre essas instruções, podemos definir:

- Imagem-base, como uma versão específica do Python.
- Diretório de trabalho da aplicação.
- Instalação das dependências.
- Cópia dos arquivos do projeto.
- Comando utilizado para iniciar o serviço.

> Uma característica importante é que as imagens são organizadas em camadas (*layers*). Cada instrução de construção pode gerar uma nova camada, permitindo que o Docker reutilize partes já construídas quando possível.

No contexto deste projeto, foram construídas duas imagens independentes:

- **Imagem da FastAPI:** contém o ambiente Python, as dependências e o código necessário para executar a API de inferência.
- **Imagem do MLflow:** contém o ambiente necessário para executar o servidor MLflow.

**Isso permite que cada serviço tenha suas próprias dependências e configurações, sem precisar compartilhar o mesmo ambiente de execução.**

## Containers Docker

Um **container** é uma instância criada a partir de uma imagem **Docker**. É nele que a aplicação efetivamente é executada.

Enquanto a imagem representa o modelo do ambiente, o container representa sua execução.

Ao criar um container, o Docker utiliza a imagem como base e disponibiliza um ambiente isolado, com seus próprios processos, configurações de execução e sistema de arquivos gravável.

*É importante compreender que um container não é uma máquina virtual completa. Os containers compartilham o kernel do sistema operacional disponibilizado pelo ambiente Docker, mas mantêm isolamento entre os processos e recursos de cada execução.*

No projeto, temos dois containers:

- **mlops-api:** criado a partir da imagem da FastAPI, executa o servidor de inferência e disponibiliza a aplicação na porta 8001 do computador.
- **mlflow-server:** criado a partir da imagem do MLflow, executa o servidor de gerenciamento dos experimentos e modelos, disponibilizado na porta 5000 do computador.

**Esses containers são independentes, mas conseguem se comunicar por meio da rede criada pelo Docker Compose.**

### Diferença entre imagem e container

A relação pode ser entendida por meio de uma analogia: a imagem funciona como um modelo de construção, enquanto o container é a estrutura criada a partir desse modelo.

Uma mesma imagem pode gerar diversos containers. Por exemplo, podemos utilizar a imagem da API para criar duas ou mais instâncias da aplicação, cada uma executando em seu próprio container.

| Imagem | Container |
|---|---|
| É o modelo da aplicação. | É a instância em execução. |
| É construída a partir de um Dockerfile. | É criado a partir de uma imagem. |
| Pode ser armazenada no Docker Hub. | É executado e gerenciado pelo Docker Engine. |
| Pode gerar vários containers. | Pode ser iniciado, parado ou removido. |
| Não representa uma aplicação em execução. | Executa efetivamente a aplicação. |

**Essa separação é importante porque não precisamos reconstruir a imagem sempre que criamos um novo container.** Podemos utilizar a mesma imagem para iniciar diferentes instâncias da aplicação.

## Distribuição das imagens e execução dos containers

Outro conceito importante é a diferença entre *armazenar imagens* e *executar containers.*

O **Docker Hub** é um serviço de registro de imagens Docker. Ele permite publicar imagens em repositórios e disponibilizá-las para download em outras máquinas.

Por outro lado, os **containers** não são armazenados no **Docker Hub.** Eles são criados localmente ou em servidores a partir das imagens disponíveis.

No contexto deste projeto, a distribuição poderá funcionar da seguinte maneira:

1. O código e os arquivos de configuração são mantidos no **GitHub.**
2. As imagens da **FastAPI** e do **MLflow** são construídas a partir dos respectivos **Dockerfiles.**
3. As imagens podem ser publicadas no **Docker Hub.**
4. Em outra máquina, as imagens podem ser baixadas com `docker pull`.
5. O **Docker Compose** utiliza essas imagens para criar e iniciar os **containers**.

Dessa forma, outra pessoa poderá executar a aplicação sem precisar reconstruir todo o ambiente a partir do código-fonte.

> É importante destacar que o **Docker Hub** armazena as imagens, não os dados persistentes da aplicação. Os bancos SQLite e os artefatos do MLflow precisam ser disponibilizados separadamente, por meio dos diretórios persistentes configurados no **Docker Compose.**

