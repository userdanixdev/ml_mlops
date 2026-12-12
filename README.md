![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Poetry](https://img.shields.io/badge/Poetry-Dependency%20Management-60A5FA?logo=poetry&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-Machine%20Learning-F7931E?logo=scikitlearn&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Numerical%20Computing-013243?logo=numpy&logoColor=white)
![MLflow](https://img.shields.io/badge/MLflow-Experiment%20Tracking-0194E2?logo=mlflow&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Inference%20API-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Containerization-2496ED?logo=docker&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Orchestration-326CE5?logo=kubernetes&logoColor=white)

# Projeto MLOps — Breast Cancer Wisconsin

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

