import re
from pathlib import Path

import mlflow
import pandas as pd

from mlops.tracking.mlflow_config import configure_mlflow


def track_data_drift(
    drift_results,
    simulation_parameters=None,
    report_path=None
):

    configure_mlflow()

    output_dir = Path("reports/figures/monitoring")
    output_dir.mkdir(parents=True, exist_ok=True)

    # CSV com resultados detalhados
    csv_path = output_dir / "drift_results.csv"

    drift_results.to_csv(
        csv_path,
        index=False
    )

    # Métricas gerais
    total_features = len(drift_results)

    drift_count = int(
        drift_results["drift_detected"].sum()
    )

    no_drift_count = total_features - drift_count

    drift_percentage = (
        (drift_count / total_features) * 100
        if total_features > 0
        else 0
    )
# Aqui iniciamos a run no mlflow, registrando métricas, parâmetros e artefatos relacionados à análise de drift de dados.
    with mlflow.start_run(
        run_name="Data Drift Monitoring"
    ):

        # Métricas gerais
        mlflow.log_metrics({
            "total_features": total_features,
            "drift_detected_count": drift_count,
            "no_drift_count": no_drift_count,
            "drift_percentage": drift_percentage
        })
# Essas métricas ficarão visíveis na interface web do MLflow.
# Elas também poderão ser consultadas posteriormente para comparar diferentes Runs de monitoramento.        

        # Parâmetros da simulação
        if simulation_parameters:

            mlflow.log_params(
                simulation_parameters
            )

        # Métricas individuais por feature
        for _, row in drift_results.iterrows():

            feature = re.sub(
                r"[^a-zA-Z0-9_-]",
                "_",
                str(row["feature"])
            )

            mlflow.log_metric(
                f"ks_{feature}",
                float(row["statistic"])
            )

            mlflow.log_metric(
                f"p_value_{feature}",
                float(row["p_value"])
            )

            mlflow.log_param(
                f"drift_{feature}",
                bool(row["drift_detected"])
            )

        # Registro dos gráficos
        figure_files = list(
            output_dir.glob("*.png")
        )

        for figure in figure_files:

            mlflow.log_artifact(
                str(figure),
                artifact_path="monitoring/figures"
            )

        # Registro do CSV
        mlflow.log_artifact(
            str(csv_path),
            artifact_path="monitoring/reports"
        )

        # Registro do relatório Markdown, se informado
        if report_path:

            report_path = Path(report_path)

            if report_path.exists():

                mlflow.log_artifact(
                    str(report_path),
                    artifact_path="monitoring/reports"
                )

        print("\nData Drift registrado no MLflow.")
        print(f"Features analisadas: {total_features}")
        print(f"Features com drift: {drift_count}")
        print(f"Features sem drift: {no_drift_count}")
        print(f"Percentual com drift: {drift_percentage:.2f}%")