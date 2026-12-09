# CareConnect

## Project Overview

CareConnect is a chronic disease management application designed to help adults managing Type 2 diabetes and hypertension.

The system is intended to help patients track their vital signs, medications, and care plans while providing healthcare providers and care coordinators with access to relevant patient information.

This project is being developed as part of CSC 5324 Capstone at Concordia University Texas.

## Technology Stack

- **Python:** Primary programming language
- **FastAPI:** Backend API framework
- **SQLAlchemy:** Database models and interactions
- **SQLite:** Local development database
- **Alembic:** Database migrations
- **Pydantic:** API request validation
- **pytest:** Automated testing
- **GitHub:** Version control

Plotly Dash is planned for future development of the user-facing dashboards.

## Current Functionality

The Sprint 1 prototype includes:

- SQLAlchemy models for User, Patient, VitalSignRecord, CarePlan, and PrescribedMedication.
- Database migrations managed through Alembic.
- FastAPI endpoints for creating, retrieving, updating, and deactivating patient records.
- Soft deletion of patient records using an active-status field.
- Automated tests for patient CRUD functionality and the core database models.

Care plan management, medication tracking, clinical alerts, and dashboards are planned for subsequent development.

## Installation and Setup

### 1. Clone the Repository

Clone the repository using GitHub Desktop or Git:

```bash
git clone https://github.com/AJG-2026/careconnect.git
```

Open the downloaded `careconnect` folder in Visual Studio Code.

**Note:** This repository is currently private. GitHub access is required to clone it.

### 2. Create a Python Virtual Environment

This project was developed using Python 3.14.2.

Open a terminal in the project directory and enter:

```bash
py -m venv .venv
```

### 3. Activate the Virtual Environment

For Windows using Git Bash:

```bash
source .venv/Scripts/activate
```

The terminal should display `(.venv)` when the environment is activated.

### 4. Install Dependencies

Install the required Python packages:

```bash
python -m pip install -r requirements.txt
```

### 5. Initialize the Database

Apply the existing Alembic migrations:

```bash
python -m alembic upgrade head
```

This creates the local SQLite database and required tables.

### 6. Start the Application

Run the FastAPI development server:

```bash
python -m uvicorn main:app --reload
```

Once the server starts, open the following address in a web browser:

`http://127.0.0.1:8000/docs`

This opens FastAPI's interactive API documentation.

## Patient API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/patients` | Retrieve active patients |
| GET | `/patients/{patient_id}` | Retrieve a specific patient |
| POST | `/patients` | Create a patient |
| PATCH | `/patients/{patient_id}` | Update patient information |
| DELETE | `/patients/{patient_id}` | Deactivate a patient |

Additional endpoints include `/health` and `/db-health` for basic application and database connectivity checks.

## Running Automated Tests

The project includes automated tests using pytest.

To run the test suite, enter:

```bash
python -m pytest -v
```

The tests use temporary SQLite databases to avoid modifying the development database.

At the completion of Sprint 1, all seven automated tests passed.

## Development and Security Notes

CareConnect is currently a development prototype.

Only fictional patient information should be used for testing. Authentication, authorization, and additional security controls have not yet been implemented.

The current API is not suitable for use with real patient health information.

The local SQLite database and Python virtual environment are excluded from Git version control.

## Future Development

Planned features include:

- Care plan creation and version management
- Medication-dose tracking
- Medication adherence calculations
- Clinical alerts and risk stratification
- Provider and care coordinator dashboards
- Authentication and role-based authorization
- Additional testing and security improvements

## Provider Dashboard (Sprint 3)

Start FastAPI in one terminal:

python -m uvicorn main:app --reload

Open a second terminal, activate the virtual environment,
and start the dashboard:

python dashboard.py

Open http://127.0.0.1:8050 in your browser.

Both servers must be running simultaneously.
The dashboard automatically refreshes every 15 seconds.

The risk scores are illustrative and are not validated
for clinical decision-making.