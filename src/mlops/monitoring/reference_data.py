from pathlib import Path
from mlops.data.load_dataset import load_dataset
from mlops.preprocessing.pre_process import (
    separate_features_target,
    train_test_split_data
)

def prepare_reference_data():
    data = load_dataset()

    X, y = separate_features_target(data)

    X_train, X_test, y_train, y_test = train_test_split_data(X, y)

    reference_path = Path("data/monitoring/reference_data.csv")
    reference_path.parent.mkdir(parents=True, exist_ok=True)

    X_train.to_csv(reference_path, index=False)

    print(f"Dados de referência armazenados em: {reference_path}")
    print(f"Dimensões: {X_train.shape}")

    return X_train
