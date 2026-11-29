from pathlib import Path
import pandas as pd
from scipy.stats import ks_2samp
from datetime import datetime


def detect_data_drift():
    reference_path = Path("data/monitoring/reference_data.csv")
    current_path = Path("data/monitoring/current_data.csv")

    reference_data = pd.read_csv(reference_path)
    current_data = pd.read_csv(current_path)

    drift_results = {}

    for column in reference_data.columns:
        stat, p_value = ks_2samp(reference_data[column], current_data[column])
        drift_results[column] = {
            "statistic": stat,
            "p_value": p_value,
            "drift_detected": p_value < 0.05
        }


    drift_results = pd.DataFrame.from_dict(drift_results,orient="index")

    drift_results = drift_results.reset_index().rename(columns={"index": "feature"}) 

    return drift_results


def generate_drift_report(drift_results):
    report_path = Path("reports/data_drift_report.md")
    report_path.parent.mkdir(parents=True, exist_ok=True)

    total_features = len(drift_results)
    drift_detected = drift_results["drift_detected"].sum()
    no_drift = total_features - drift_detected

    results_table = drift_results.to_markdown(index=False)

    report = f"""# Relatório de Data Drift

**Data da execução:** {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}

## Resumo

- Features analisadas: {total_features}
- Features com drift detectado: {drift_detected}
- Features sem drift detectado: {no_drift}
- Nível de significância: 0.05

## Resultados da análise

{results_table}

## Interpretação

O teste Kolmogorov-Smirnov (KS) foi utilizado para comparar
as distribuições dos dados de referência e dos dados simulados.

Features com p-value inferior a 0.05 foram classificadas
como apresentando evidência estatística de Data Drift.

Este resultado indica diferença estatística entre as distribuições,
não necessariamente impacto prático ou degradação do modelo.
"""

    report_path.write_text(report, encoding="utf-8")

    print(f"\nRelatório gerado em: {report_path}")

    return report_path
