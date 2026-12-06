from contextlib import asynccontextmanager

import mlflow
import pandas as pd

from fastapi import FastAPI, HTTPException, Request
from mlflow import MlflowClient

from mlops.api.schemas import (
    PredictionInput,
    PredictionOutput,
    PredictionHistory,
    feature_names,
)
from mlops.tracking.mlflow_config import TRACKING_URI

from fastapi import Depends
from sqlalchemy.orm import Session

from mlops.api.database import Base, engine, get_db
from mlops.api.models import PredictionLog


MODEL_NAME = "breast-cancer-classifier"
MODEL_ALIAS = "champion"
MODEL_URI = f"models:/{MODEL_NAME}@{MODEL_ALIAS}"

CLASS_NAMES = {
    0: "malignant",
    1: "benign",
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicializa o banco e carrega o modelo antes de iniciar a API."""

    # Inicializa as tabelas do SQlite
    Base.metadata.create_all(bind=engine)
    mlflow.set_tracking_uri(TRACKING_URI)

    client = MlflowClient()

    # Recupera a versão associada ao alias champion
    model_version = client.get_model_version_by_alias(
        MODEL_NAME,
        MODEL_ALIAS,
    )

    # Carrega o modelo uma única vez
    app.state.model = mlflow.pyfunc.load_model(MODEL_URI)
    app.state.model_version = model_version.version

    print(f"Modelo carregado: {MODEL_NAME}")
    print(f"Versão: {model_version.version}")

    yield


app = FastAPI(
    title="Breast Cancer Prediction API",
    description="API para classificação de tumores utilizando Machine Learning.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.post("/predict", response_model=PredictionOutput)
def predict(data: PredictionInput, request: Request,db: Session = Depends(get_db),):
    """Recebe características e retorna a previsão do modelo."""

    try:
        # Converte os campos recebidos para os nomes originais do dataset
        payload = data.model_dump()

        ordered_data = {
            feature: payload[feature.replace(" ", "_")]
            for feature in feature_names
        }

        # Cria o DataFrame na ordem esperada pelo modelo
        input_data = pd.DataFrame(
            [ordered_data],
            columns=feature_names,
        )

        # Executa a previsão
        model = request.app.state.model
        prediction = int(model.predict(input_data)[0])

        if prediction not in CLASS_NAMES:
            raise ValueError(f"Classe de previsão inesperada: {prediction}")
        log = PredictionLog(
                    input_data=payload,
                    prediction=prediction,
                    predicted_class=CLASS_NAMES[prediction],
                    model_name=MODEL_NAME,
                    model_version=str(request.app.state.model_version),
         )
        
        db.add(log)
        db.commit()
        # Retorna a resposta após a persistência
        return PredictionOutput(
            prediction=prediction,
            predicted_class=CLASS_NAMES[prediction],
            model_name=MODEL_NAME,
            model_version=str(request.app.state.model_version),
        )
    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erro durante a execução da previsão.",
        ) from error 

@app.get("/predictions", response_model=list[PredictionHistory])
def get_predictions(db: Session = Depends(get_db)):
    """Retorna o histórico de previsões armazenadas no SQLite."""

    try:
        predictions = (
            db.query(PredictionLog)
            .order_by(PredictionLog.id.desc())
            .all()
        )

        return predictions

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Erro ao consultar o histórico de previsões.",
        ) from error    
    
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "mlops.api.main:app",
        host="127.0.0.1",
        port=8001,
        reload=True
    )