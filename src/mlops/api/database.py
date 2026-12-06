
from pathlib import Path
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


# Diretório raiz do projeto
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Caminho do banco de dados da API
DATABASE_DIR = PROJECT_ROOT / "data" / "api"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = Path(
    os.getenv(
        "DATABASE_PATH",
        str(DATABASE_DIR / "api_predictions.db")
    )
)

DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

# URL de conexão SQLite
DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

# Criação do engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

# Gerenciador de sessões
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Base para os modelos das tabelas
Base = declarative_base()


def get_db():
    """Disponibiliza uma sessão do banco de dados."""

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
