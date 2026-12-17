
import sqlite3
from pathlib import Path


# Database file location
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "agentra.db"


def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS workflows (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            task TEXT NOT NULL,

            status TEXT NOT NULL,

            failed_agent TEXT,

            execution_time REAL,

            total_agent_executions INTEGER,

            retries INTEGER,

            revisions INTEGER,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()

    connection.close()

    print("AGENTRA database initialized successfully!")
    

def save_workflow(result):

    connection = get_connection()

    cursor = connection.cursor()

    metrics = result.get("metrics", {})

    cursor.execute("""
        INSERT INTO workflows (
            task,
            status,
            failed_agent,
            execution_time,
            total_agent_executions,
            retries,
            revisions
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        result.get("task"),
        result.get("status"),
        result.get("failed_agent"),
        metrics.get("execution_time_seconds"),
        metrics.get("total_agent_executions"),
        metrics.get("retries"),
        metrics.get("revisions")
    ))

    connection.commit()

    workflow_id = cursor.lastrowid

    connection.close()

    print(f"Workflow saved successfully! ID: {workflow_id}")

    return workflow_id


def get_all_workflows():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM workflows
        ORDER BY id DESC
    """)

    workflows = cursor.fetchall()

    connection.close()

    return [dict(workflow) for workflow in workflows]


def get_workflow_statistics():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) AS total_workflows,

            SUM(
                CASE WHEN status = 'completed'
                THEN 1 ELSE 0 END
            ) AS completed_workflows,

            SUM(
                CASE WHEN status = 'failed'
                THEN 1 ELSE 0 END
            ) AS failed_workflows,

            AVG(execution_time) AS average_execution_time,

            SUM(retries) AS total_retries,

            SUM(revisions) AS total_revisions

        FROM workflows
    """)

    statistics = cursor.fetchone()

    connection.close()

    return dict(statistics)


def delete_workflow(workflow_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM workflows
        WHERE id = ?
    """, (workflow_id,))

    connection.commit()

    deleted = cursor.rowcount > 0

    connection.close()

    return deleted
