from mlops.monitoring.reference_data import prepare_reference_data
from mlops.monitoring.simulate_data_drift import simulate_data_drift
from mlops.monitoring.detect_data_drift import detect_data_drift
from mlops.monitoring.detect_data_drift import generate_drift_report
from mlops.monitoring.visualize_data_drift import visualize_data_drift
from mlops.tracking.track_data_drift import track_data_drift

def main():
    print("\n=== MONITORAMENTO DE DATA DRIFT ===")
    print("\n Preparação dos dados de referência")
    reference_data = prepare_reference_data()

    print("\nVerificação dos dados de referência")
    print("-" * 40)
    print(reference_data.head())
    print("\nDimensões:", reference_data.shape)

    print("\nSimulação de Data Drift")
    current_data = simulate_data_drift()

    print("\nVerificação dos dados simulados")
    print("-" * 40)
    print(current_data.head())
    print("\nDimensões:", current_data.shape)

    print("\nDetecção estatística de Data Drift")
    drift_results = detect_data_drift()

    print("\nResultados da detecção")
    print("-" * 40)
    print(drift_results)

    print("\nGeração do relatório Markdown")
    generate_drift_report(drift_results)

    print("\n Visualização das features com Data Drift")
    visualize_data_drift(drift_results)

    print("\nRegistro do monitoramento no MLflow")
    track_data_drift(
        drift_results,
        simulation_parameters={
            "monitoring_type": "simulated",
            "statistical_test": "ks_2samp",
            "dataset": "Breast Cancer Wisconsin"
        }
    )

if __name__ == "__main__":
    main()