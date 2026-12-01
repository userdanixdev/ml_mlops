
import mlflow
from pathlib import Path


# Diretório de armazenamento dos artefatos
MLFLOW_DIR = Path("mlruns").resolve()
MLFLOW_DIR.mkdir(parents=True, exist_ok=True)

ARTIFACT_LOCATION = MLFLOW_DIR.as_uri()

# Banco SQLite para armazenar os metadados
TRACKING_URI = "sqlite:///mlflow_project_cancer.db"

# Nome do experimento
EXPERIMENT_NAME = "Breast Cancer Wisconsin - Rebuild"


def configure_mlflow():

    mlflow.set_tracking_uri(TRACKING_URI)

    # Verifica se o experimento já existe
    experiment = mlflow.get_experiment_by_name(
        EXPERIMENT_NAME
    )

    # Cria o experimento caso ainda não exista
    if experiment is None:

        mlflow.create_experiment(
            name=EXPERIMENT_NAME,
            artifact_location=ARTIFACT_LOCATION
        )

    mlflow.set_experiment(EXPERIMENT_NAME)

    experiment = mlflow.get_experiment_by_name(
        EXPERIMENT_NAME
    )

    print("\nMLflow Tracking configurado com sucesso!")
    print(f"Tracking URI: {TRACKING_URI}")
    print(f"Experimento: {EXPERIMENT_NAME}")
    print(f"Artifact Location: {experiment.artifact_location}")


if __name__ == "__main__":
    configure_mlflow()


# MLFLOW_DIR: diretório destinado aos artefatos dos experimentos. 
# Ainda precisamos configurar explicitamente seu uso.
# TRACKING_URI: informa que os metadados serão armazenados no banco SQLite mlflow_project_cancer.db.
# EXPERIMENT_NAME: identifica o projeto dentro da interface do MLflow.
# configure_mlflow(): configura a URI e seleciona ou cria o experimento.