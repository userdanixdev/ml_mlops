import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[3] / "mlflow_project_cancer.db"

NEW_ARTIFACT_LOCATION = (
    Path(__file__).resolve().parents[3] / "mlruns" / "1"
).as_uri()

connection = sqlite3.connect(DB_PATH)

cursor = connection.cursor()

cursor.execute("""
    UPDATE experiments
    SET artifact_location = ?
    WHERE experiment_id = ?
""", (NEW_ARTIFACT_LOCATION, "1"))

connection.commit()

print("Novo Artifact Location:")
print(NEW_ARTIFACT_LOCATION)

connection.close()