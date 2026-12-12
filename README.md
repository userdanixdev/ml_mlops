![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Poetry](https://img.shields.io/badge/Poetry-Dependency%20Management-60A5FA?logo=poetry&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-Machine%20Learning-F7931E?logo=scikitlearn&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Numerical%20Computing-013243?logo=numpy&logoColor=white)
![MLflow](https://img.shields.io/badge/MLflow-Experiment%20Tracking-0194E2?logo=mlflow&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Inference%20API-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Containerization-2496ED?logo=docker&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Orchestration-326CE5?logo=kubernetes&logoColor=white)

# Projeto MLOps - Breast Cancer Wisconsin

Este projeto implementa um pipeline de **Machine Learning** com práticas de **MLOps**, abrangendo as principais etapas do ciclo de vida de um modelo: desde a preparação dos dados e treinamento até o versionamento, monitoramento e disponibilização de inferências.

Utilizando o dataset **Breast Cancer Wisconsin**, disponibilizado pelo **Scikit-learn**, são desenvolvidos modelos de classificação capazes de identificar tumores como **benignos** ou **malignos**.

*A solução integra ferramentas de desenvolvimento, experimentação, gerenciamento de modelos, construção de APIs e infraestrutura, aplicando conceitos de automação, rastreabilidade, reprodutibilidade e escalabilidade.*

## Tecnologias e Ferramentas

- **Python 3.13:** linguagem principal utilizada no desenvolvimento do projeto.
- **Poetry:** gerenciamento de dependências e ambientes virtuais.
- **Scikit-learn:** preparação dos dados, treinamento, otimização e avaliação dos modelos.
- **Pandas e NumPy:** manipulação, análise e operações numéricas sobre os dados.
- **Matplotlib e Seaborn:** visualização de dados, métricas e resultados do monitoramento.
- **SciPy:** aplicação de testes estatísticos para detecção de Data Drift.
- **MLflow:** rastreamento de experimentos, registro e gerenciamento do ciclo de vida dos modelos.
- **FastAPI:** desenvolvimento e disponibilização da API de inferência.
- **Pydantic:** validação e estruturação dos dados de entrada e saída da API.
- **Uvicorn:** servidor ASGI para execução da aplicação.
- **Docker:** criação e execução de containers para os serviços do projeto.
- **Kubernetes:** orquestração dos containers, gerenciamento de deployments e escalabilidade dos serviços.


## Pipeline MLOps

![fluxo](docs/images/fluxo_pipeline_mlops.jpeg)

> O ambiente de desenvolvimento foi configurado com as bibliotecas necessárias para análise de dados, treinamento de modelos, rastreamento de experimentos, desenvolvimento da API e testes automatizados.

## Arquitetura do Projeto

```text
ml_mlops/
│
├── data/
│   ├── api/
│   │   └── api_predictions.db
│   └── monitoring/
│       ├── current_data.csv
│       └── reference_data.csv
│
├── deploy_kubernetes/
│   ├── api-deployment.yaml
│   ├── api-migration-pod.yaml
│   ├── api-pvc.yaml
│   ├── api-service.yaml
│   ├── mlflow-deployment.yaml
│   ├── mlflow-migration-pod.yaml
│   ├── mlflow-pvc.yaml
│   └── mlflow-service.yaml
│
├── docs/
│   ├── images/
│   ├── stylesheets/
│   └── *.md
│
├── migration/
│   ├── backup/
│   │   ├── mlflow_project_cancer.db
│   │   └── mlruns/
│   └── data/
│       ├── fix_mlflow_paths.py
│       ├── mlflow_project_cancer.db
│       └── mlruns/
│
├── mlruns/                  # Experimentos e artefatos MLflow
│
├── models/
│   ├── model_1_random_forest.joblib
│   ├── model_2_logistic_regression.joblib
│   ├── model_3_random_forest_optimized.joblib
│   └── model_4_random_forest_halving_optimized.joblib
│
├── reports/
│   ├── figures/
│   │   └── monitoring/
│   ├── model_evaluation/
│   ├── optimization/
│   ├── dataset_overview.md
│   ├── data_drift_report.md
│   ├── model_metrics.csv
│   └── preprocessing_report.md
│
├── src/
│   └── mlops/
│       ├── api/
│       │   ├── check_db.py
│       │   ├── database.py
│       │   ├── init_db.py
│       │   ├── main.py
│       │   ├── models.py
│       │   └── schemas.py
│       │
│       ├── data/
│       │   └── load_dataset.py
│       │
│       ├── evaluation/
│       │   └── model_selection.py
│       │
│       ├── monitoring/
│       │   ├── check_mlflow.py
│       │   ├── detect_data_drift.py
│       │   ├── main.py
│       │   ├── reference_data.py
│       │   ├── simulate_data_drift.py
│       │   └── visualize_data_drift.py
│       │
│       ├── optimization/
│       │   ├── halving_search.py
│       │   └── randomized_search.py
│       │
│       ├── preprocessing/
│       │   └── pre_process.py
│       │
│       ├── tracking/
│       │   ├── mlflow_config.py
│       │   ├── register_models.py
│       │   ├── register_runs_models.py
│       │   └── track_data_drift.py
│       │
│       ├── training/
│       │   ├── logistic_regression/
│       │   │   └── train.py
│       │   └── random_forest/
│       │       └── train.py
│       │
│       ├── utils/
│       │   ├── save_metrics.py
│       │   └── save_model.py
│       │
│       ├── visualization/
│       │   ├── visualize_halving_best_model.py
│       │   ├── visualize_halving_search.py
│       │   ├── visualize_models.py
│       │   ├── visualize_randomized_parameters.py
│       │   └── visualize_randomized_search.py
│       │
│       ├── main.py
│       └── main_logistic_reg.py
│
├── .gitignore
├── mkdocs.yml
├── pyproject.toml
├── poetry.lock
└── README.md
```

### Algumas observações importantes:
- **deploy_kubernetes/**  contém os manifests reais de Deployment, Service e PVC da API e do MLflow.
- **migration/** mantém os arquivos relacionados à migração e aos backups do MLflow.
- **mlruns/** armazena os experimentos e artefatos gerados pelo MLflow.
- **reports/** concentra os resultados de treinamento, otimização, avaliação e monitoramento.
- **src/mlops/** apresenta a separação modular das etapas do pipeline.

> Não incluí .venv,  `__pycache__` e arquivos .pyc, pois são dependências e arquivos temporários, não componentes da arquitetura lógica do projeto.

## Considerações Finais

*O projeto permitiu aplicar, de forma prática, conceitos fundamentais de Machine Learning e MLOps, integrando diferentes ferramentas ao longo do ciclo de vida de um modelo. A utilização de Docker e Kubernetes possibilitou avançar para a implantação e o gerenciamento dos serviços em containers, explorando também conceitos de orquestração e escalabilidade. Além de consolidar conhecimentos técnicos, o projeto demonstra como estruturar uma solução de Machine Learning considerando aspectos importantes para ambientes de produção, como organização, rastreabilidade, reprodutibilidade e escalabilidade.*

## Autor

**Daniel Martins França**

- GitHub: [@userdanixdev](https://github.com/userdanixdev)
- Repositório: [ml_mlops](https://github.com/userdanixdev/ml_mlops)

## Como Executar o Projeto

A aplicação pode ser executada de duas maneiras: por **Docker Compose** (recomendado), utilizando imagens publicadas no Docker Hub, ou localmente com **Poetry**, para desenvolvimento e execução dos componentes do pipeline.

### 1. Execução com Docker Compose (Recomendada)

**Pré-requisitos:**
- [Git](https://git-scm.com/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado e em execução.

**1. Clone o repositório:**

```bash
git clone https://github.com/userdanixdev/ml_mlops.git
cd ml_mlops
```

**2. Baixe as imagens e inicialize os serviços:**

```bash
docker compose pull
docker compose up -d
```

O Docker Compose inicializará dois containers:

- **MLflow:** gerenciamento de experimentos, métricas, artefatos e Model Registry.
- **FastAPI:** disponibilização do modelo registrado para realização de predições.

As imagens são obtidas diretamente do Docker Hub, dispensando a necessidade de executar novamente o treinamento dos modelos.

**3. Acesse os serviços:**

| Serviço | Endereço |
|---|---|
| FastAPI – Swagger UI | http://localhost:8001/docs |
| FastAPI – ReDoc | http://localhost:8001/redoc |
| MLflow – Tracking e Model Registry | http://localhost:5000 |

**4. Realize uma predição:**

Acesse a documentação interativa da API:

http://localhost:8001/docs

Localize o endpoint `POST /predict`, clique em **Try it out**, informe os atributos exigidos pelo schema e clique em **Execute**.

**5. Verifique os containers:**

```bash
docker compose ps
```

Para acompanhar os logs:

```bash
docker compose logs -f
```

**6. Encerre a aplicação:**

```bash
docker compose down
```

> **Persistência:** o projeto utiliza diretórios locais para armazenar o banco de dados e os artefatos do MLflow (`migration/data/`), além do banco de predições da API (`data/api/`). Os dados permanecem disponíveis mesmo após a remoção dos containers.

---

### 📦 Imagens Docker (Docker Hub)

As imagens da aplicação estão publicadas no Docker Hub e podem ser baixadas individualmente, sem necessidade de clonar o repositório.

**Repositório:** [project_mlops_mlflow_project_cancer](https://hub.docker.com/r/danielmartinsfranca/project_mlops_mlflow_project_cancer)

| Imagem | Finalidade |
|---|---|
| `:mlflow` | Servidor MLflow e Model Registry |
| `:api` | API de inferência com FastAPI |

Para baixar as imagens manualmente:

```bash
docker pull danielmartinsfranca/project_mlops_mlflow_project_cancer:mlflow

docker pull danielmartinsfranca/project_mlops_mlflow_project_cancer:api
```

**Após o download, as imagens ficam disponíveis localmente no Docker e podem ser utilizadas pelo Docker Compose para inicializar os serviços.**

**Uma distinção importante:** baixar as imagens individualmente não é suficiente para executar toda a aplicação. O MLflow e a API dependem das configurações de rede, variáveis de ambiente e persistência definidas no compose.yaml.

### 2. Execução Local com Poetry (Desenvolvimento)

Para desenvolvimento, manutenção do código-fonte e execução dos componentes do pipeline, utilize o ambiente gerenciado pelo Poetry.

**Pré-requisitos:**
- Python 3.13+
- [Poetry](https://python-poetry.org/docs/#installation)

**1. Clone o repositório e instale as dependências:**

```bash
git clone https://github.com/userdanixdev/ml_mlops.git
cd ml_mlops
poetry install
```

**2. Inicialize o servidor MLflow:**

```bash
poetry run mlflow server \
  --backend-store-uri sqlite:///migration/data/mlflow_project_cancer.db \
  --artifacts-destination migration/data/mlruns \
  --host 127.0.0.1 \
  --port 5000
```

**3. Execute a API FastAPI em outro terminal:**

Configure a conexão com o servidor MLflow:

```bash
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000
export MLFLOW_ARTIFACTS_DIR=migration/data/mlruns
export DATABASE_PATH=data/api/api_predictions.db
```

Inicie a aplicação:

```bash
poetry run uvicorn mlops.api.main:app \
  --host 127.0.0.1 \
  --port 8001 \
  --reload
```

**4. Acesse os serviços:**

- API: http://localhost:8001/docs
- MLflow: http://localhost:5000

**Observação:** A execução local utiliza o código-fonte do projeto e requer a configuração adequada dos diretórios de persistência e das variáveis de ambiente. Para conhecer e testar a aplicação completa, recomenda-se utilizar Docker Compose.

Um detalhe que precisamos validar
Antes de considerar o README definitivamente fechado, há três pontos técnicos:
1. O comando uvicorn mlops.api.main:app pressupõe que o Poetry disponibilize o pacote src/mlops no ambiente Python.
2. O caminho migration/data/mlruns no modo local deve ser compatível com a configuração de armazenamento de artefatos utilizada pela API.
3. O comando de inicialização local do MLflow pressupõe que migration/data/ já exista.
Minha sugestão: manter o Docker Compose como caminho principal para recrutadores e visitantes. O Poetry fica como alternativa para desenvolvedores que desejam explorar o código, modificar os modelos e executar o pipeline.