# Containerização do Projeto MLOps com Docker

## 1. Objetivo da etapa

Esta etapa teve como objetivo containerizar a aplicação MLOps desenvolvida com o conjunto de dados Breast Cancer Wisconsin, utilizando Docker e Docker Compose.

Até então, os componentes do projeto eram executados diretamente no ambiente local, utilizando Python, Poetry e os serviços instalados na máquina.

A containerização foi adotada para separar os ambientes de execução, padronizar as dependências e permitir que os diferentes serviços funcionem de maneira independente e integrada.

A arquitetura implementada contempla dois serviços principais:

- **MLflow Server:** responsável pelo Tracking, Model Registry e disponibilização dos modelos registrados.
- **FastAPI:** responsável por disponibilizar os endpoints de inferência e consultar o modelo registrado no MLflow.

Os dois serviços são executados em containers independentes e se comunicam por meio de uma rede gerenciada pelo Docker Compose.

## 2. Por que utilizar Docker?

O Docker foi escolhido para resolver problemas relacionados à dependência do ambiente local e à necessidade de reproduzir a aplicação em outros computadores.

Antes da containerização, a execução dependia diretamente da configuração da máquina, incluindo:

- Versão do Python.
- Dependências instaladas pelo Poetry.
- Configurações do MLflow.
- Caminhos locais dos bancos de dados e artefatos.
- Configurações de execução da API.

Com o Docker, cada serviço passa a ter seu próprio ambiente de execução, definido por uma imagem.

Isso proporciona:

- Isolamento dos ambientes.
- Padronização das dependências.
- Facilidade de reprodução da aplicação.
- Separação entre os serviços.
- Facilidade de implantação em servidores.
- Base para a futura implantação com Kubernetes.

É importante destacar que o Docker não substitui o desenvolvimento local com Poetry. O ambiente `.venv` continua sendo utilizado para desenvolvimento, testes e execução local, enquanto os containers representam o ambiente de execução da aplicação containerizada.

## 3. Escolha do Docker Desktop

O ambiente de desenvolvimento utilizado é Windows 10 Pro.

Existiam algumas possibilidades para utilizar Docker no Windows:

- Instalar e configurar manualmente o Docker Engine em um ambiente Linux.
- Utilizar WSL 2 com uma distribuição Linux e configurar o Docker Engine.
- Utilizar Docker Desktop com integração ao WSL 2.

Foi escolhida a terceira alternativa: **Docker Desktop com backend WSL 2**.

### 3.1. Por que Docker Desktop?

O Docker Desktop oferece uma interface gráfica para gerenciamento dos containers, imagens, volumes e configurações do Docker.

Também simplifica a instalação e o gerenciamento do Docker Engine no Windows.

Entre as vantagens consideradas:

- Gerenciamento simplificado do Docker Engine.
- Integração com WSL 2.
- Interface gráfica para acompanhar os containers.
- Integração com Docker Compose.
- Facilidade para iniciar, parar e monitorar serviços.
- Menor necessidade de configuração manual do ambiente Linux.

### 3.2. Relação entre WSL 2, Ubuntu e Docker Desktop

Durante a instalação, foi necessário compreender a diferença entre essas tecnologias.

**WSL 2**

É a tecnologia do Windows que permite executar um ambiente Linux por meio de uma máquina virtual leve.

**Ubuntu**

É uma distribuição Linux que pode ser instalada dentro do WSL 2. Ela fornece um terminal Linux e ferramentas próprias desse sistema operacional.

**Docker Engine**

É o mecanismo responsável por criar e executar containers.

**Docker Desktop**

É a aplicação que gerencia o Docker Engine no Windows, utilizando o backend WSL 2.

Uma distribuição Ubuntu não é obrigatória para utilizar Docker Desktop. O Docker Desktop consegue utilizar seu próprio ambiente WSL gerenciado, mesmo quando nenhuma distribuição Linux foi instalada pelo usuário.

No projeto, optamos por utilizar Docker Desktop sem instalar uma distribuição Ubuntu separadamente.

### 3.3. Verificação do ambiente

O ambiente foi verificado utilizando:

```powershell
wsl --list --verbose
```

Inicialmente, não havia nenhuma distribuição Linux instalada.

Mesmo assim, após iniciar corretamente o Docker Desktop e habilitar seu funcionamento com WSL 2, o Docker Engine passou a funcionar.

As versões identificadas durante a configuração foram:

```text
Docker: 29.10.1
Docker Compose: v5.8.1
```

A instalação e o funcionamento do Docker foram confirmados pelo terminal PowerShell integrado ao VS Code.

## 4. Estrutura da containerização

Foram criados dois Dockerfiles, um para cada serviço.

### 4.1. Dockerfile da FastAPI

Arquivo: `Dockerfile`

```dockerfile
FROM python:3.13-slim

WORKDIR /app

RUN pip install --no-cache-dir poetry

COPY pyproject.toml poetry.lock ./

RUN poetry config virtualenvs.create false \
    && poetry install --only main --no-root --no-interaction --no-ansi

COPY src/ ./src/

ENV PYTHONPATH=/app/src

EXPOSE 8000

CMD ["uvicorn", "mlops.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Explicação:**

- `FROM`: define a imagem base Python 3.13.
- `WORKDIR`: define o diretório de trabalho dentro do container.
- `RUN`: instala o Poetry.
- `COPY`: copia os arquivos de dependências.
- `poetry config virtualenvs.create false`: instala as dependências diretamente no ambiente do container.
- `poetry install`: instala as dependências principais do projeto.
- `COPY src/`: copia o código-fonte da aplicação.
- `PYTHONPATH`: permite localizar os módulos do projeto.
- `EXPOSE`: documenta a porta utilizada pela aplicação.
- `CMD`: inicia o servidor Uvicorn.

A API utiliza a porta interna `8000`.

### 4.2. Dockerfile do MLflow

Arquivo: `Dockerfile.mlflow`

```dockerfile
FROM python:3.13-slim

WORKDIR /app

RUN pip install --no-cache-dir poetry

COPY pyproject.toml poetry.lock ./

RUN poetry config virtualenvs.create false \
    && poetry install --only main --no-root --no-interaction --no-ansi

EXPOSE 5000

CMD ["mlflow", "server", "--host", "0.0.0.0", "--port", "5000"]
```

**Explicação:**

O Dockerfile do MLflow utiliza a mesma versão base do Python e instala as dependências do projeto.

O serviço disponibiliza a interface do MLflow e sua API de comunicação na porta interna `5000`.

O comando definitivo de inicialização é sobrescrito pelo Docker Compose, permitindo informar o banco SQLite, o destino dos artefatos e as configurações de acesso.

### 4.3. Arquivo .dockerignore

Foi utilizado o arquivo `.dockerignore` para impedir que arquivos desnecessários fossem enviados ao contexto de construção das imagens.

Entre os itens excluídos:

```text
.venv/
.env
.env.*
.git/
__pycache__/
*.pyc
.pytest_cache/
.mypy_cache/
.ruff_cache/
site/
```

Essa configuração evita copiar o ambiente virtual local, arquivos sensíveis e arquivos temporários para as imagens.

Os dados necessários à execução, como os modelos e os artefatos do MLflow, não foram excluídos indiscriminadamente.

## 5. Migração e backup de segurança do MLflow

Esta foi uma das partes mais importantes da containerização.

O projeto já possuía um histórico de experimentos, execuções e modelos registrados no MLflow.

Portanto, não seria adequado iniciar um ambiente vazio e perder os registros existentes.

Também havia um problema de compatibilidade entre os caminhos de armazenamento utilizados na máquina antiga e os caminhos necessários dentro dos containers.

### 5.1. Problema encontrado

O banco de dados original do MLflow continha referências a caminhos da máquina anterior.

Um exemplo identificado foi:

```text
file:C:/Users/fdani/ml_mlops/mlruns/1
```

Entretanto, o novo ambiente estava localizado em:

```text
C:/Users/Daniel/projetos/ml_mlops
```

Esses caminhos não poderiam ser utilizados diretamente dentro dos containers Docker, pois representam diretórios diferentes.

O MLflow utiliza referências de armazenamento para localizar os artefatos associados às execuções e aos modelos.

Assim, mesmo com o banco de dados disponível, os caminhos antigos poderiam impedir o acesso aos artefatos.

### 5.2. Estratégia adotada

Em vez de recriar os experimentos e registrar os modelos novamente, foi realizada uma migração preservando os dados existentes.

Foi criada a seguinte estrutura:

```text
migration/
│
├── backup/
│   ├── mlflow_project_cancer.db
│   └── mlruns/
│
└── data/
    ├── mlflow_project_cancer.db
    ├── mlruns/
    └── fix_mlflow_paths.py
```

**Diretório `migration/backup/`**

Contém uma cópia de segurança do banco de dados e dos artefatos originais.

**Diretório `migration/data/`**

Contém a cópia de trabalho utilizada na migração e posteriormente montada nos containers.

Essa separação permite preservar os arquivos originais sem realizar alterações diretamente sobre o backup.

### 5.3. Preservação dos dados

O banco de dados utilizado na migração foi:

```text
migration/data/mlflow_project_cancer.db
```

Os artefatos foram organizados em:

```text
migration/data/mlruns/
```

A estrutura original da raiz do projeto foi preservada.

Os arquivos originais não foram substituídos pela cópia migrada.

### 5.4. Ajuste dos caminhos dos artefatos

Foi utilizado o script:

```text
migration/data/fix_mlflow_paths.py
```

Sua finalidade foi atualizar as referências de armazenamento presentes no banco de dados para que correspondessem ao caminho utilizado dentro dos containers.

O caminho adotado foi:

```text
/mlflow/mlruns
```

Consequentemente, as referências passaram a utilizar o formato:

```text
file:///mlflow/mlruns
```

As referências dos experimentos e das execuções foram ajustadas para esse novo ambiente.

Durante a execução do script, foram corrigidas 15 referências de caminhos.

### 5.5. Correção do caminho do script de migração

Durante a implementação, também foi identificado um problema na determinação do diretório raiz do projeto.

O script estava localizado em:

```text
migration/data/fix_mlflow_paths.py
```

Por isso, foi necessário ajustar o cálculo do diretório raiz utilizando:

```python
PROJECT_ROOT = Path(__file__).resolve().parents[2]
```

Isso permitiu localizar corretamente a raiz do projeto a partir da localização real do script.

### 5.6. Preservação do Model Registry

A migração preservou o histórico do MLflow e os modelos registrados.

O nome utilizado no Model Registry é:

```text
breast-cancer-classifier
```

Foram preservadas quatro versões registradas, incluindo o alias:

```text
champion
```

Não foi necessário executar novamente os processos de otimização, treinamento ou registro dos modelos.

Essa decisão evitou processamento desnecessário e preservou o histórico de experimentos já produzido.

## 6. Docker Compose

Depois de criar os Dockerfiles, foi utilizado o Docker Compose para gerenciar os serviços em conjunto.

Arquivo: `compose.yaml`

```yaml
services:
  mlflow:
    build:
      context: .
      dockerfile: Dockerfile.mlflow

    container_name: mlflow-server

    command: >
      mlflow server
      --backend-store-uri sqlite:////mlflow/mlflow_project_cancer.db
      --artifacts-destination /mlflow/mlruns
      --host 0.0.0.0
      --port 5000
      --allowed-hosts mlflow:5000,localhost:*,127.0.0.1:*

    ports:
      - "5000:5000"

    volumes:
      - ./migration/data/mlflow_project_cancer.db:/mlflow/mlflow_project_cancer.db
      - ./migration/data/mlruns:/mlflow/mlruns

    healthcheck:
      test:
        - CMD
        - python
        - -c
        - "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"

      interval: 10s
      timeout: 5s
      retries: 10
      start_period: 20s

    restart: unless-stopped

  api:
    build:
      context: .
      dockerfile: Dockerfile

    container_name: mlops-api

    ports:
      - "8001:8000"

    environment:
      MLFLOW_TRACKING_URI: http://mlflow:5000
      MLFLOW_ARTIFACTS_DIR: /mlflow/mlruns
      DATABASE_PATH: /app/data/api/api_predictions.db

    volumes:
      - ./migration/data/mlruns:/mlflow/mlruns
      - ./data/api:/app/data/api

    depends_on:
      mlflow:
        condition: service_healthy

    restart: unless-stopped
```

### 6.1. Serviço MLflow

O serviço utiliza o Dockerfile `Dockerfile.mlflow`.

Seu banco de dados é disponibilizado por meio de um volume:

```yaml
- ./migration/data/mlflow_project_cancer.db:/mlflow/mlflow_project_cancer.db
```

Os artefatos também são disponibilizados por meio de um volume:

```yaml
- ./migration/data/mlruns:/mlflow/mlruns
```

Isso permite que o container acesse os dados migrados sem precisar armazenar uma segunda cópia independente dentro de sua imagem.

A porta utilizada é:

```yaml
ports:
  - "5000:5000"
```

### 6.2. Serviço FastAPI

A API utiliza o Dockerfile principal.

Sua configuração de porta é:

```yaml
ports:
  - "8001:8000"
```

Isso significa:

- Porta `8001`: porta disponibilizada no Windows.
- Porta `8000`: porta utilizada pela aplicação dentro do container.

A API recebe as seguintes variáveis de ambiente:

```yaml
MLFLOW_TRACKING_URI: http://mlflow:5000
MLFLOW_ARTIFACTS_DIR: /mlflow/mlruns
DATABASE_PATH: /app/data/api/api_predictions.db
```

O endereço `http://mlflow:5000` é utilizado porque, dentro da rede do Docker Compose, os serviços conseguem se comunicar utilizando o nome do serviço como endereço de rede.

Não é necessário utilizar `localhost` para a comunicação interna entre os containers.

O diretório de artefatos é compartilhado:

```yaml
- ./migration/data/mlruns:/mlflow/mlruns
```

Esse compartilhamento é importante porque a API precisa acessar os artefatos do modelo registrado no MLflow.

O banco de dados de histórico de predições da API também possui persistência:

```yaml
- ./data/api:/app/data/api
```

Assim, os registros não ficam restritos ao ciclo de vida do container.

### 6.3. Dependência entre os serviços

Foi utilizada a configuração:

```yaml
depends_on:
  mlflow:
    condition: service_healthy
```

Isso faz com que o Docker Compose aguarde o MLflow passar pela verificação de saúde antes de iniciar a API.

O MLflow possui um healthcheck que consulta:

```text
http://localhost:5000/health
```

Dessa maneira, a API não depende apenas da ordem de inicialização dos containers, mas também da disponibilidade do serviço MLflow.

## 7. Problemas encontrados e soluções

Durante a configuração, alguns problemas foram identificados e corrigidos.

### 7.1. Docker Desktop não estava iniciado

**Problema:**

Durante a primeira tentativa de construção das imagens, o Docker apresentou erro porque o Docker Desktop não estava iniciado corretamente.

**Causa:**

O terminal não conseguia se comunicar com o Docker Engine.

**Solução:**

Foi necessário abrir o Docker Desktop e aguardar a inicialização do ambiente.

Após clicar em `Try again` na interface do Docker Desktop, o Engine iniciou corretamente.

### 7.2. Ausência de distribuição Linux no WSL

**Problema:**

Ao executar:

```powershell
wsl --list --verbose
```

foi identificado que nenhuma distribuição Linux estava instalada.

**Causa:**

O WSL 2 estava disponível, mas o Ubuntu não havia sido instalado.

**Solução:**

Não foi necessário instalar uma distribuição Linux separadamente.

O Docker Desktop utiliza seu próprio ambiente gerenciado pelo WSL 2, permitindo executar os containers sem a instalação de Ubuntu.

### 7.3. Erro de cabeçalho HTTP no MLflow

**Problema:**

Durante a inicialização da API, o container apresentou falhas de comunicação com o MLflow.

O erro identificado foi:

```text
Invalid Host header - possible DNS rebinding attack detected
```

O problema estava relacionado à validação do cabeçalho HTTP `Host` realizada pelo servidor MLflow.

**Causa:**

A API utilizava o endereço:

```text
http://mlflow:5000
```

Entretanto, o MLflow não estava permitindo esse nome de host nas requisições.

**Solução:**

Foi adicionada a seguinte opção ao comando de inicialização do MLflow no Docker Compose:

```text
--allowed-hosts mlflow:5000,localhost:*,127.0.0.1:*
```

Com isso, foram permitidos os hosts utilizados na comunicação interna e no acesso local.

Após a alteração, os containers foram recriados sem necessidade de reconstruir as imagens.

Comando utilizado:

```powershell
docker compose up -d --force-recreate
```

### 7.4. Comando executado no diretório incorreto

**Problema:**

O comando:

```powershell
docker compose ps
```

retornou:

```text
no configuration file provided
```

**Causa:**

O terminal estava localizado em:

```text
C:\Windows\System32
```

O Docker Compose não encontrou o arquivo `compose.yaml` porque o comando foi executado fora da raiz do projeto.

**Solução:**

Foi necessário retornar ao diretório correto:

```powershell
cd C:\Users\Daniel\projetos\ml_mlops
```

Depois disso, os comandos do Docker Compose passaram a localizar a configuração normalmente.

### 7.5. Interrupção de energia durante a construção das imagens

**Problema:**

O computador sofreu uma interrupção de energia durante o processo de configuração.

**Resultado:**

Apesar da interrupção, as imagens que já haviam sido construídas permaneceram disponíveis no ambiente Docker.

Não foi necessário reconstruí-las apenas por causa da interrupção.

Esse episódio reforçou a importância de manter os dados persistentes fora do ciclo de vida dos containers e das imagens.

## 8. Construção das imagens

As imagens foram construídas com:

```powershell
docker compose build
```

Foram geradas duas imagens:

```text
ml_mlops-api:latest
ml_mlops-mlflow:latest
```

Tamanhos aproximados observados durante a construção:

| Imagem | Tamanho de conteúdo |
|---|---:|
| API | 694 MB |
| MLflow | 692 MB |

O tamanho apresentado pelo armazenamento do Docker Desktop foi aproximadamente 2,08 GB para cada imagem.

Esses valores podem variar conforme a versão das dependências, camadas armazenadas e o ambiente Docker.

## 9. Inicialização dos serviços

Para iniciar os serviços em segundo plano, foi utilizado:

```powershell
docker compose up -d
```

O parâmetro `-d` permite executar os containers em segundo plano, liberando o terminal.

Para recriar os containers após uma alteração na configuração:

```powershell
docker compose up -d --force-recreate
```

Esse comando foi utilizado após a correção do erro de cabeçalho HTTP do MLflow.

## 10. Verificação dos containers

Para verificar os serviços em execução:

```powershell
docker compose ps
```

O resultado obtido foi:

```text
NAME            IMAGE             SERVICE   STATUS
mlflow-server   ml_mlops-mlflow   mlflow    Up (healthy)
mlops-api       ml_mlops-api      api       Up
```

O MLflow apresentou o estado `healthy`, indicando que seu healthcheck estava funcionando.

A API apresentou o estado `Up`, indicando que o container estava em execução.

A API não possuía um healthcheck próprio configurado nessa etapa. Portanto, `Up` não deve ser interpretado como uma verificação completa de saúde da aplicação.

## 11. Acesso aos serviços pelo navegador

Mesmo com os serviços executando dentro de containers, foi possível acessá-los diretamente pelo navegador do Windows.

Isso ocorre porque as portas internas dos containers foram mapeadas para portas da máquina hospedeira.

### 11.1. MLflow UI

Endereço:

http://localhost:5000

O acesso permite visualizar:

- Experimentos.
- Execuções.
- Parâmetros.
- Métricas.
- Artefatos.
- Model Registry.
- Versões registradas.

### 11.2. FastAPI Swagger

Endereço:

http://localhost:8001/docs

A interface Swagger permite visualizar e testar os endpoints disponibilizados pela API.

O endpoint de inferência utilizado foi:

```text
POST /predict
```

O endpoint de histórico de predições também faz parte da aplicação:

```text
GET /predictions
```

## 12. Teste de inferência dentro dos containers

Após iniciar os serviços, foi realizado um teste de inferência por meio da interface Swagger.

Foi utilizado um exemplo contendo os 30 atributos do conjunto de dados Breast Cancer Wisconsin.

A requisição foi enviada ao endpoint:

```text
POST /predict
```

O resultado retornado pela API foi:

```json
{
  "prediction": 0,
  "predicted_class": "malignant",
  "model_name": "breast-cancer-classifier",
  "model_version": "2"
}
```

### 12.1. O que foi validado?

O teste confirmou que:

1. A FastAPI recebeu a requisição HTTP.
2. Os 30 atributos foram processados pela aplicação.
3. A API conseguiu se comunicar com o servidor MLflow.
4. O modelo registrado foi carregado corretamente.
5. A versão 2 do modelo `breast-cancer-classifier` foi utilizada.
6. A inferência foi executada com sucesso.
7. A resposta foi devolvida ao Swagger.

O resultado confirmou a integração entre os serviços containerizados.

**Observação:** a classificação retornada pelo modelo é uma demonstração técnica da inferência e não representa um diagnóstico médico.

## 13. Arquitetura implementada

A arquitetura final desta etapa pode ser representada da seguinte maneira:

```text
                    WINDOWS
                       |
                       |
                Docker Desktop
                     WSL 2
                       |
                Docker Engine
                       |
                 Docker Compose
                       |
             Rede interna Docker
                       |
          +------------+------------+
          |                         |
          |                         |
    MLflow Server              FastAPI
     Container                 Container
          |                         |
          |                         |
     Porta 5000                Porta 8000
          |                         |
          |                         |
   SQLite + MLruns          API + Modelo
          |                         |
          +------------+------------+
                       |
                 Volumes Docker
                       |
             Persistência no Windows


Acesso pelo navegador:

MLflow UI:
http://localhost:5000

FastAPI Swagger:
http://localhost:8001/docs
```

A porta interna da API é `8000`, mas a porta publicada no Windows é `8001`.

A comunicação entre os serviços ocorre pela rede interna do Docker Compose, utilizando o nome `mlflow` para localizar o servidor MLflow.

## 14. Comandos utilizados nesta etapa

Principais comandos utilizados no PowerShell:

**Verificar Docker:**

```powershell
docker --version
docker compose version
```

**Verificar WSL:**

```powershell
wsl --list --verbose
```

**Validar a configuração do Compose:**

```powershell
docker compose config
```

**Construir as imagens:**

```powershell
docker compose build
```

**Iniciar os serviços:**

```powershell
docker compose up -d
```

**Recriar os containers:**

```powershell
docker compose up -d --force-recreate
```

**Verificar os containers:**

```powershell
docker compose ps
```

**Visualizar os logs:**

```powershell
docker compose logs
```

**Visualizar logs de um serviço específico:**

```powershell
docker compose logs mlflow
docker compose logs api
```

**Acompanhar os logs em tempo real:**

```powershell
docker compose logs -f
```

**Parar os serviços:**

```powershell
docker compose down
```

O comando `docker compose down` interrompe e remove os containers e a rede criada pelo Compose, mas não remove os diretórios locais utilizados como volumes.

Não utilizar `docker compose down -v` indiscriminadamente, pois a remoção de volumes pode causar perda de dados persistidos em volumes gerenciados pelo Docker.

## 15. Considerações sobre persistência e segurança

A containerização não significa que os dados precisam ficar armazenados dentro das imagens.

Neste projeto, foram utilizados volumes para manter os dados importantes fora do ciclo de vida dos containers.

Os principais caminhos utilizados foram:

| Finalidade | Caminho no Windows | Caminho no container |
|---|---|---|
| Banco MLflow | `migration/data/mlflow_project_cancer.db` | `/mlflow/mlflow_project_cancer.db` |
| Artefatos MLflow | `migration/data/mlruns/` | `/mlflow/mlruns/` |
| Banco da API | `data/api/` | `/app/data/api/` |

Essa organização permite recriar os containers sem precisar reconstruir o histórico de experimentos ou perder os dados persistidos nos diretórios locais.

O backup original foi mantido separadamente em:

```text
migration/backup/
```

É importante manter cópias de segurança independentes dos dados persistentes, especialmente do banco SQLite e dos artefatos do MLflow.

## 16. Limitação do acesso atual

Nesta etapa, os serviços foram disponibilizados localmente por meio das portas publicadas no Windows.

Isso significa que os endereços:

```text
http://localhost:5000
http://localhost:8001/docs
```

são acessíveis na própria máquina.

A containerização, por si só, não torna a aplicação publicamente acessível pela internet.

Para permitir acesso externo, será necessário configurar uma infraestrutura de disponibilização, considerando rede, firewall, segurança, exposição de portas e hospedagem.

Essa necessidade deverá ser tratada em uma etapa posterior de implantação.

## 17. Resultado final

A etapa de containerização foi concluída com sucesso.

Foram implementados:

- Ambiente Docker Desktop com backend WSL 2.
- Dois Dockerfiles independentes.
- Arquivo `.dockerignore`.
- Gerenciamento dos serviços com Docker Compose.
- Migração do banco de dados e dos artefatos do MLflow.
- Backup de segurança dos dados originais.
- Correção dos caminhos de armazenamento.
- Persistência dos dados por meio de volumes.
- Comunicação entre FastAPI e MLflow.
- Acesso ao MLflow UI pelo navegador.
- Acesso ao Swagger da FastAPI pelo navegador.
- Teste de inferência com o modelo registrado.

O teste final confirmou que a API conseguiu carregar a versão 2 do modelo `breast-cancer-classifier` e realizar uma predição com sucesso.

Dessa forma, a aplicação passou a possuir um ambiente de execução containerizado e reproduzível, estabelecendo a base necessária para a próxima etapa do projeto: a orquestração dos containers com Kubernetes.

---

**Status da etapa: concluída.**

**Próxima etapa do projeto:** Kubernetes — Deployment com duas réplicas e Service.