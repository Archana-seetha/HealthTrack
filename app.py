
import os
from functools import wraps
from datetime import datetime, timedelta, timezone

from flask import (
    Flask, request, jsonify, render_template,
    redirect, url_for, session
)

from database import create_table, get_db_connection
from models import (
    register_patient,
    login_patient,
    get_patient,
    add_symptom,
    get_symptoms
)

app = Flask(__name__)

# Set a secret key in your environment before deployment.
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "development-only-change-this-secret"
)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE") == "1"
)

create_table()


# Protect routes that require login
def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "patient_id" not in session:
            if request.path.startswith("/api/"):
                return jsonify({"error": "Please log in first"}), 401
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


# Registration page
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            return render_template(
                "register.html",
                error="All fields are required."
            )

        if len(password) < 8:
            return render_template(
                "register.html",
                error="Password must contain at least 8 characters."
            )

        try:
            patient_id = register_patient(name, email, password)
            session.clear()
            session["patient_id"] = patient_id

            return redirect(url_for("home"))

        except Exception as error:
            # SQLite UNIQUE constraint: email already registered
            if "UNIQUE constraint failed" in str(error):
                return render_template(
                    "register.html",
                    error="This email is already registered."
                )
            raise

    return render_template("register.html")


# Login page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        patient = login_patient(email, password)

        if patient:
            session.clear()
            session["patient_id"] = patient["id"]
            return redirect(url_for("home"))

        return render_template(
            "login.html",
            error="Invalid email or password."
        )

    return render_template("login.html")


# Logout
@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))


# Patient dashboard
@app.route("/")
@login_required
def home():
    patient = get_patient(session["patient_id"])

    if not patient:
        session.clear()
        return redirect(url_for("login"))

    return render_template("index.html", patient=patient)


# Add symptom for logged-in patient
@app.route("/api/symptoms", methods=["POST"])
@login_required
def submit_symptom():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON object required"}), 400

    description = data.get("description")
    severity = data.get("severity")

    if not isinstance(description, str) or not description.strip():
        return jsonify({
            "error": "Symptom description cannot be empty"
        }), 400

    if (
        isinstance(severity, bool)
        or not isinstance(severity, int)
        or not 1 <= severity <= 10
    ):
        return jsonify({
            "error": "Severity must be between 1 and 10"
        }), 400

    # Patient ID comes from the authenticated session,
    # not from the browser request.
    patient_id = session["patient_id"]

    timestamp = add_symptom(
        patient_id,
        description.strip(),
        severity
    )

    return jsonify({
        "message": "Symptom added successfully",
        "timestamp": timestamp
    }), 201


# Retrieve only the logged-in patient's symptoms
@app.route("/api/symptoms", methods=["GET"])
@login_required
def retrieve_symptoms():
    patient_id = session["patient_id"]
    logs = get_symptoms(patient_id)

    return jsonify({
        "patient_id": patient_id,
        "total_logs": len(logs),
        "symptoms": logs
    }), 200



  


# Last 30 days' symptom trends
@app.route("/api/symptoms/trends", methods=["GET"])
@login_required
def symptom_trends():
    patient_id = session["patient_id"]

    cutoff = (
        datetime.now(timezone.utc) - timedelta(days=30)
    ).isoformat(timespec="microseconds")

    conn = get_db_connection()

    rows = conn.execute(
        """
        SELECT substr(timestamp, 1, 10) AS date,
               ROUND(AVG(severity), 2) AS average_severity
        FROM symptom_logs
        WHERE patient_id = ? AND timestamp >= ?
        GROUP BY substr(timestamp, 1, 10)
        ORDER BY date ASC
        """,
        (patient_id, cutoff)
    ).fetchall()

    conn.close()

    return jsonify({
        "patient_id": patient_id,
        "period_days": 30,
        "trends": [dict(row) for row in rows]
    }), 200

@app.route("/api/symptoms/<int:symptom_id>", methods=["DELETE"])
@login_required
def delete_symptom(symptom_id):
    patient_id = session["patient_id"]

    conn = get_db_connection()

    cursor = conn.execute(
        """
        DELETE FROM symptom_logs
        WHERE id = ? AND patient_id = ?
        """,
        (symptom_id, patient_id)
    )

    conn.commit()
    deleted = cursor.rowcount
    conn.close()

    if deleted == 0:
        return jsonify({"error": "Symptom record not found."}), 404

    return jsonify({"message": "Symptom deleted successfully."}), 200




if __name__ == "__main__":
    app.run(debug=True)
