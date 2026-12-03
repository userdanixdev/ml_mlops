from mlops.api.database import Base, engine
from mlops.api.models import PredictionLog


def init_db():
    Base.metadata.create_all(bind=engine)
    print("Tabela prediction_logs criada com sucesso!")


if __name__ == "__main__":
    init_db()