from pathlib import Path
import pandas as pd


def simulate_data_drift():
    reference_path = Path("data/monitoring/reference_data.csv")
    current_path = Path("data/monitoring/current_data.csv")

    reference_data = pd.read_csv(reference_path)

    current_data = reference_data.copy()

    # Introdução de alterações nas distribuições
    current_data["mean radius"] *= 1.20
    current_data["mean texture"] *= 1.15
    current_data["mean area"] *= 1.25

    current_path.parent.mkdir(parents=True, exist_ok=True)
    current_data.to_csv(current_path, index=False)

    print(f"Dados simulados armazenados em: {current_path}")
    print(f"Dimensões: {current_data.shape}")

    return current_data



