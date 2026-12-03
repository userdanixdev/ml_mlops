from mlops.api.database import SessionLocal
from mlops.api.models import PredictionLog


def check_predictions():
    db = SessionLocal()

    try:
        predictions = (
            db.query(PredictionLog)
            .order_by(PredictionLog.id.desc())
            .all()
        )

        print(f"Total de previsões registradas: {len(predictions)}")

        for item in predictions:
            print("-" * 50)
            print(f"ID: {item.id}")
            print(f"Data: {item.created_at}")
            print(f"Classe prevista: {item.predicted_class}")
            print(f"Modelo: {item.model_name}")
            print(f"Versão: {item.model_version}")

    finally:
        db.close()


if __name__ == "__main__":
    check_predictions()