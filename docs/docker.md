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

Verifique a documentação técnica de Migração e Backup:

[Migração e Backup](https://github.com/userdanixdev/ml_mlops/tree/project_mlops/migration){ .md-button}

Caso queria acessar a documentação técnica do Docker, se encontra na raiz do proejeto:

[ Dockerfiles](https://github.com/userdanixdev/ml_mlops/tree/project_mlops){ .md-button}




