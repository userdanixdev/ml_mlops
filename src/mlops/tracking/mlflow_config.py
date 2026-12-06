import mlflow
from pathlib import Path
import os

# Diretório raiz do projeto (ml_mlops)
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Diretório de armazenamento dos artefatos
MLFLOW_DIR = Path(
    os.getenv(
        "MLFLOW_ARTIFACTS_DIR",
        str(PROJECT_ROOT / "mlruns")
    )
)
MLFLOW_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACT_LOCATION = MLFLOW_DIR.as_uri()

# Banco SQLite na raiz do projeto
DB_PATH = PROJECT_ROOT / "mlflow_project_cancer.db"
TRACKING_URI = os.getenv(
    "MLFLOW_TRACKING_URI",
    f"sqlite:///{DB_PATH.as_posix()}"
)

# Nome do experimento
EXPERIMENT_NAME = "Breast Cancer Wisconsin "


def configure_mlflow():
    mlflow.set_tracking_uri(TRACKING_URI)

    experiment = mlflow.get_experiment_by_name(EXPERIMENT_NAME)

    if experiment is None:
        mlflow.create_experiment(
            name=EXPERIMENT_NAME,
            artifact_location=ARTIFACT_LOCATION
        )

    mlflow.set_experiment(EXPERIMENT_NAME)
    experiment = mlflow.get_experiment_by_name(EXPERIMENT_NAME)

    print("\nMLflow Tracking configurado com sucesso!")
    print(f"Tracking URI: {TRACKING_URI}")
    print(f"Experimento: {EXPERIMENT_NAME}")
    print(f"Artifact Location: {experiment.artifact_location}")


if __name__ == "__main__":
    configure_mlflow()