# HealthTrack – Patient Symptom Monitoring System

## 1. Project Overview

HealthTrack is a web-based patient symptom monitoring application that allows registered users to record, track, and manage their symptoms over time.

The application provides a secure login system, patient-specific symptom records, severity tracking, and a visual representation of symptom trends.

## 2. Features

- Patient registration and login.
- Password hashing for secure password storage.
- Multiple users with separate symptom records.
- Add symptoms with descriptions and severity levels.
- Severity validation between 1 and 10.
- Automatic timestamp generation for symptom records.
- View symptom history in chronological order.
- Delete individual symptom records.
- Dashboard displaying symptom statistics.
- Line chart showing average symptom severity trends over the last 30 days.
- Frontend and backend error handling.
- Automated API testing.


## 3. Technologies Used

- **Python:** Used for backend programming and application logic.
- **Flask:** Used to develop the web application and REST APIs.
- **SQLite:** Used to store patient information and symptom records.
- **HTML:** Used to create the structure of the web pages.
- **CSS:** Used to design and style the user interface.
- **JavaScript:** Used to handle frontend interactions and communicate with backend APIs.
- **Chart.js:** Used to visualize symptom severity trends through line charts.
- **Pytest:** Used to perform automated testing of API functionality.

## 4. System Architecture

HealthTrack follows a three-layer architecture consisting of the Frontend, Backend, and Database.

### Architecture Diagram

```text
                 HEALTH TRACK
                      |
                      v
              +---------------+
              |  PATIENT /    |
              |     USER      |
              +---------------+
                      |
                      v
        +-----------------------------+
        |         FRONTEND            |
        |                             |
        |   HTML, CSS, JavaScript     |
        |                             |
        |   - Registration / Login   |
        |   - Symptom Entry Form      |
        |   - Symptom History         |
        |   - Dashboard & Charts      |
        +-----------------------------+
                      |
             HTTP Requests / Responses
                      |
                      v
        +-----------------------------+
        |          BACKEND            |
        |                             |
        |       Python + Flask        |
        |                             |
        |   - Authentication          |
        |   - Input Validation        |
        |   - Add Symptoms            |
        |   - Retrieve Symptoms       |
        |   - Delete Symptoms         |
        |   - Calculate Trends        |
        +-----------------------------+
                      |
               Store / Retrieve Data
                      |
                      v
        +-----------------------------+
        |          DATABASE           |
        |                             |
        |           SQLite            |
        |                             |
        |   +---------------------+   |
        |   |   Patients Table    |   |
        |   +---------------------+   |
        |                             |
        |   +---------------------+   |
        |   |  Symptom Logs Table |   |
        |   +---------------------+   |
        +-----------------------------+

```

### Working Flow

1. Patient registers or logs into the application.
2. Patient enters symptom details through the frontend.
3. Flask backend validates the submitted information.
4. Valid symptom records are stored in the SQLite database.
5. Backend retrieves patient-specific symptom records.
6. Frontend displays symptom history, dashboard statistics, and charts.

### Architecture Components

- **Frontend:** HTML, CSS, and JavaScript provide the user interface.
- **Backend:** Python and Flask handle authentication, validation, and application logic.
- **Database:** SQLite stores patient details and symptom records.

The frontend communicates with the backend through HTTP requests and responses. The backend interacts with SQLite to store and retrieve patient data.
## 5. Project Structure

```text
Health Tracker/
│
├── app.py
├── database.py
├── models.py
├── requirements.txt
├── README.md
│
├── tests/
│   └── test_api.py
│
├── templates/
│   ├── index.html
│   ├── login.html
│   └── register.html
│
├── static/
│   ├── style.css
│   └── script.js
│
└── .gitignore
```

## 6. Database Design

### Patients Table
- id – Unique patient ID
- name – Patient name
- email – Unique email address
- password – Hashed password

### Symptom Logs Table
- id – Unique symptom record ID
- patient_id – Associated patient ID
- description – Symptom description
- severity – Severity level (1–10)
- timestamp – Date and time of symptom entry

Each patient's symptom records are associated with their patient ID.

## 7. API Endpoints

HealthTrack provides the following REST API endpoints to manage patient symptom records.

### 1. Add Symptom

- **Method:** POST
- **Endpoint:** `/api/symptoms`
- **Description:** Adds a new symptom record for the logged-in patient.
- **Request Data:**
  - `description` – Symptom description.
  - `severity` – Severity level between 1 and 10.
- **Validation:** Description must not be empty, and severity must be an integer between 1 and 10.

### 2. Retrieve Symptoms

- **Method:** GET
- **Endpoint:** `/api/symptoms`
- **Description:** Retrieves all symptom records belonging to the logged-in patient.
- **Response:** Returns symptom descriptions, severity levels, record IDs, and timestamps in ascending chronological order.

### 3. Delete Symptom

- **Method:** DELETE
- **Endpoint:** `/api/symptoms/<symptom_id>`
- **Description:** Deletes a specific symptom record belonging to the logged-in patient.
- **Validation:** Only the owner of the symptom record can delete it.

### 4. Retrieve Symptom Trends

- **Method:** GET
- **Endpoint:** `/api/symptoms/trends`
- **Description:** Retrieves daily average symptom severity data for the last 30 days.
- **Response:** Provides trend data used to display the symptom severity line chart.

### API Security and Validation

- All symptom APIs require an authenticated patient session.
- Empty symptom descriptions are rejected.
- Severity values must be integers between 1 and 10.
- Patients can only retrieve and delete their own symptom records.
- Invalid requests return appropriate error responses.
### Validation

- Symptom description cannot be empty.
- Severity must be an integer between 1 and 10.
- Unauthenticated users cannot access protected symptom APIs.
- Users can only access and delete their own symptom records.

##  8. Installation and Execution

### Prerequisites
- Python 3.10 or later
- pip

### Step 1: Clone the repository

```bash
git clone https://github.com/Archana-seetha/HealthTrack.git
cd "Health Tracker"
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

### Step 3: Activate the virtual environment

Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Set the Flask secret key

For local development in PowerShell:

```powershell
$env:SECRET_KEY="your-own-long-random-secret"
```

### Step 6: Run the application

```bash
python app.py
```

Open the following address in your browser:

`http://127.0.0.1:5000`

## 9. Running Tests

Run the automated test suite using:

```bash
python -m pytest -v
```

The project API tests cover registration, symptom creation, input validation, symptom retrieval, deletion, authentication, and patient data isolation.

**Test result:** 12 tests passed.

## 10. AI Usage Disclosure

## 10. AI Usage Disclosure

ChatGPT was used during development to understand implementation concepts, get guidance on Flask APIs, debug errors, improve code structure, and prepare test cases and documentation.

I reviewed and modified the suggested implementations, ran the application, tested the API endpoints, verified patient data isolation, and checked frontend error handling.

The final implementation and testing decisions were reviewed by me.

## 11. Future Enhancements

- Export symptom history as PDF.
- Add medication tracking.
- Improve symptom trend analysis.
- Add patient reminders and notifications.

## 12. Disclaimer

HealthTrack is an educational symptom-monitoring application. It is not intended to replace professional medical advice, diagnosis, or treatment.
