from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, JSON, String
from mlops.api.database import Base


class PredictionLog(Base):
    """Registra o histórico de previsões realizadas pela API."""

    __tablename__ = "prediction_logs"

    id = Column(Integer, primary_key=True, index=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    input_data = Column(JSON, nullable=False)

    prediction = Column(Integer, nullable=False)
    predicted_class = Column(String(20), nullable=False)

    model_name = Column(String(100), nullable=False)
    model_version = Column(String(20), nullable=False)