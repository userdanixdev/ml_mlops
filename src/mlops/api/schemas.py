
from pydantic import BaseModel, ConfigDict, FiniteFloat, create_model
from datetime import datetime
from mlops.data.load_dataset import load_dataset
from mlops.preprocessing.pre_process import separate_features_target


def get_feature_names():
    """Obtém automaticamente os nomes das características do dataset."""

    data = load_dataset()
    X, _ = separate_features_target(data)

    return X.columns.tolist()


# Obtém as características na ordem original do dataset
feature_names = get_feature_names()

# Gera os campos numéricos dinamicamente
fields = {
    feature.replace(" ", "_"): (FiniteFloat, ...)
    for feature in feature_names
}

# Cria o schema de entrada automaticamente
PredictionInput = create_model(
    "PredictionInput",
    __config__=ConfigDict(extra="forbid"),
    **fields
)


class PredictionOutput(BaseModel):
    """Define a estrutura da resposta da API."""

    prediction: int
    predicted_class: str
    model_name: str
    model_version: str

class PredictionHistory(BaseModel):
    """Representa um registro do histórico de previsões."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    input_data: dict[str, float]
    prediction: int
    predicted_class: str
    model_name: str
    model_version: str