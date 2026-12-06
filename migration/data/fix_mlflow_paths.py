
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "migration" / "data" / "mlflow_project_cancer.db"

OLD_PATHS = [
    "file:///C:/Users/Daniel/projetos/ml_mlops/mlruns",
    "file:C:/Users/Daniel/projetos/ml_mlops/mlruns",
]

NEW_PATH = "file:///mlflow/mlruns"


def migrate_paths():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Banco não encontrado: {DB_PATH}")

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("BEGIN")

        tables = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
        """).fetchall()

        updated = 0

        for (table,) in tables:
            columns = connection.execute(
                f'PRAGMA table_info("{table}")'
            ).fetchall()

            for column in columns:
                column_name = column[1]

                for old_path in OLD_PATHS:
                    cursor = connection.execute(
                        f'''
                        UPDATE "{table}"
                        SET "{column_name}" =
                            REPLACE("{column_name}", ?, ?)
                        WHERE typeof("{column_name}") = 'text'
                        AND instr("{column_name}", ?) > 0
                        ''',
                        (old_path, NEW_PATH, old_path)
                    )

                    updated += cursor.rowcount

        connection.commit()

        print(f"Registros atualizados: {updated}")

        print("\nExperimentos:")
        for row in connection.execute("""
            SELECT experiment_id, name, artifact_location
            FROM experiments
        """):
            print(row)

        print("\nExecuções:")
        for row in connection.execute("""
            SELECT run_uuid, artifact_uri
            FROM runs
        """):
            print(row)

        print("\nMigração concluída!")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    migrate_paths()
