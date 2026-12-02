
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db_connection


def register_patient(name, email, password):
    conn = get_db_connection()

    hashed_password = generate_password_hash(password)

    try:
        cursor = conn.execute(
            """
            INSERT INTO patients (name, email, password)
            VALUES (?, ?, ?)
            """,
            (name, email, hashed_password)
        )
        conn.commit()
        return cursor.lastrowid

    finally:
        conn.close()


def login_patient(email, password):
    conn = get_db_connection()

    patient = conn.execute(
        "SELECT * FROM patients WHERE email = ?",
        (email,)
    ).fetchone()

    conn.close()

    if patient and check_password_hash(patient["password"], password):
        return dict(patient)

    return None


def get_patient(patient_id):
    conn = get_db_connection()

    patient = conn.execute(
        "SELECT id, name, email FROM patients WHERE id = ?",
        (patient_id,)
    ).fetchone()

    conn.close()

    return dict(patient) if patient else None


def add_symptom(patient_id, description, severity):
    conn = get_db_connection()

    timestamp = datetime.now(timezone.utc).isoformat(
        timespec="microseconds"
    )

    conn.execute(
        """
        INSERT INTO symptom_logs
        (patient_id, description, severity, timestamp)
        VALUES (?, ?, ?, ?)
        """,
        (patient_id, description, severity, timestamp)
    )

    conn.commit()
    conn.close()

    return timestamp


def get_symptoms(patient_id):
    conn = get_db_connection()

    logs = conn.execute(
        """
        SELECT * FROM symptom_logs
        WHERE patient_id = ?
        ORDER BY timestamp ASC, id ASC
        """,
        (patient_id,)
    ).fetchall()

    conn.close()

    return [dict(log) for log in logs]
