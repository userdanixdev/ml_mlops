Foram criados dois Dockerfiles, um para cada serviço.

### Dockerfile da FastAPI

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

### Dockerfile do MLflow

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

> O **Dockerfile** do MLflow utiliza a mesma versão base do Python e instala as dependências do projeto. O serviço disponibiliza a interface do **MLflow** e sua **API** de comunicação na porta interna `5000`. O comando definitivo de inicialização é sobrescrito pelo Docker Compose, permitindo informar o banco SQLite, o destino dos artefatos e as configurações de acesso.

## Migração e backup de segurança do MLflow

Esta foi uma das partes mais importantes da containerização. O projeto já possuía um histórico de experimentos, execuções e modelos registrados no MLflow. Portanto, não seria adequado iniciar um ambiente vazio e perder os registros existentes.

Também havia um problema de compatibilidade entre os caminhos de armazenamento utilizados na máquina antiga e os caminhos necessários dentro dos containers. O banco de dados original do MLflow continha referências a caminhos da máquina anterior.

Um exemplo identificado foi:

```text
file:C:/Users/fdani/ml_mlops/mlruns/1
```

Entretanto, o novo ambiente estava localizado em:

```text
C:/Users/Daniel/projetos/ml_mlops
```

> Esses caminhos não poderiam ser utilizados diretamente dentro dos containers Docker, pois representam diretórios diferentes. O MLflow utiliza referências de armazenamento para localizar os artefatos associados às execuções e aos modelos. Assim, mesmo com o banco de dados disponível, os caminhos antigos poderiam impedir o acesso aos artefatos.

*Em vez de recriar os experimentos e registrar os modelos novamente, foi realizada uma migração preservando os dados existentes.*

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

> Essa separação permite preservar os arquivos originais sem realizar alterações diretamente sobre o backup.

Foi utilizado o script:

```text
migration/data/fix_mlflow_paths.py
```

> Sua finalidade foi atualizar as referências de armazenamento presentes no banco de dados para que correspondessem ao caminho utilizado dentro dos containers.

O caminho adotado foi:

```text
/mlflow/mlruns
```

Consequentemente, as referências passaram a utilizar o formato:

```text
file:///mlflow/mlruns
```

> As referências dos experimentos e das execuções foram ajustadas para esse novo ambiente. Durante a execução do script, foram corrigidas 15 referências de caminhos. Durante a implementação, também foi identificado um problema na determinação do diretório raiz do projeto.

O script estava localizado em:

```text
migration/data/fix_mlflow_paths.py
```

Por isso, foi necessário ajustar o cálculo do diretório raiz utilizando:

```python
PROJECT_ROOT = Path(__file__).resolve().parents[2]
```

Isso permitiu localizar corretamente a raiz do projeto a partir da localização real do script.

**Não foi necessário executar novamente os processos de otimização, treinamento ou registro dos modelos. Essa decisão evitou processamento desnecessário e preservou o histórico de experimentos já produzido.**

## Arquitetura implementada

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

> A porta interna da API é `8000`, mas a porta publicada no Windows é `8001`. A comunicação entre os serviços ocorre pela rede interna do Docker Compose, utilizando o nome `mlflow` para localizar o servidor MLflow.

## Principais comandos utilizados no PowerShell:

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

## Considerações sobre persistência e segurança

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

> É importante manter cópias de segurança independentes dos dados persistentes, especialmente do banco SQLite e dos artefatos do MLflow.

Nesta etapa, os serviços foram disponibilizados localmente por meio das portas publicadas no Windows.

Isso significa que os endereços:

```text
http://localhost:5000
http://localhost:8001/docs
```

são acessíveis na própria máquina.

**A containerização, por si só, não torna a aplicação publicamente acessível pela internet. Para permitir acesso externo, será necessário configurar uma infraestrutura de disponibilização, considerando rede, firewall, segurança, exposição de portas e hospedagem. Essa necessidade deverá ser tratada em uma etapa posterior de implantação.**

## Considerações:

A etapa de containerização foi concluída com sucesso.

Foram implementados:

- Ambiente Docker Desktop com backend WSL 2.
- Dois Dockerfiles independentes.
- Gerenciamento dos serviços com Docker Compose.
- Migração do banco de dados e dos artefatos do MLflow.
- Backup de segurança dos dados originais.
- Correção dos caminhos de armazenamento.
- Persistência dos dados por meio de volumes.
- Comunicação entre FastAPI e MLflow.
- Acesso ao MLflow UI pelo navegador.
- Acesso ao Swagger da FastAPI pelo navegador.
- Teste de inferência com o modelo registrado.

*Dessa forma, a aplicação passou a possuir um ambiente de execução containerizado e reproduzível, estabelecendo a base necessária para a próxima etapa do projeto: a orquestração dos containers com Kubernetes.*

---



