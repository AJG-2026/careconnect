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
- **Plotly Dash:** Interactive provider dashboard
- **Requests:** HTTP communication between provider dashboard & FastAPI
- **GitHub:** Version control

## Current Functionality

### Sprint 1: Database Models and Patient API

The Sprint 1 prototype includes:

- SQLAlchemy models for User, Patient, VitalSignRecord, CarePlan, and PrescribedMedication.
- Database migrations managed through Alembic.
- FastAPI endpoints for creating, retrieving, updating, and deactivating patient records.
- Soft deletion of patient records using an active-status field.
- Automated tests for patient CRUD functionality and the core database models.

### Sprint 2: Care Plan Management and Medication Tracking

The following features were added during Sprint 2:

- FastAPI endpoints for creating, retrieving, updating, and deactivating care plans.
- Care plan versioning with active and inactive status tracking.
- Medication prescription and medication-dose recording.
- Medication adherence calculations based on recorded doses.
- Configurable adherence thresholds for generating alerts.
- Automated integration tests for care plans, medication adherence, and alerts.

### Sprint 3: Risk Stratification and Provider Dashboard

The following features were added during Sprint 3:

- A rule-based risk stratification engine using chronic conditions and medication adherence.
- Configurable scoring rules for Low, Moderate, and High risk tiers.
- FastAPI endpoints for patient risk assessments, provider cohort summaries, and active alerts.
- An interactive provider dashboard developed using Plotly Dash.
- Patient cohort overview with medication adherence percentages, risk scores, and risk tiers.
- Individual patient summaries displaying medication history.
- Active alerts displayed on the provider dashboard.
- Automatic dashboard refresh every 15 seconds without manually reloading the webpage.
- Integration tests verifying data flow between the API, risk engine, and dashboard.

**Note:** Risk scores are illustrative prototype calculations and are not clinically validated.

## Installation and Setup
## Configuration

CareConnect is currently configured for local development.

- **Database:** SQLite, initialized using Alembic migrations.
- **Backend API:** FastAPI runs locally at http://127.0.0.1:8000.
- **Provider Dashboard:** Plotly Dash runs locally at http://127.0.0.1:8050.
- **Dashboard API Connection:** The dashboard communicates with FastAPI through local HTTP requests.
- **Environment Variables:** No additional environment variables are currently required for the local prototype.
- **Authentication:** User authentication and role-based access control have not yet been implemented.

Both the FastAPI backend and Plotly Dash dashboard must be running simultaneously for the provider dashboard to function correctly.

**Security Note:** This configuration is intended only for development and testing with fictional patient information. It is not appropriate for production deployment or real protected health information (PHI).

## Sample Data Setup

CareConnect uses fictional patient records for development and testing.

After initializing the database and starting FastAPI, sample data can be entered through the interactive API documentation.

### 1. Create a Fictional Patient

1. Open http://127.0.0.1:8000/docs.
2. Locate the `POST /patients` endpoint.
3. Click **Try it out**.
4. Enter fictional patient information using the required fields.
5. Click **Execute**.
6. Confirm that the API successfully creates the patient and note the assigned patient ID.

### 2. Add Care Plans and Medication Records

Using the available endpoints in Swagger:

1. Create a care plan for the fictional patient.
2. Add a prescribed medication associated with the care plan.
3. Record fictional medication doses with different adherence statuses.
4. Retrieve the medication history and adherence calculation.
5. Generate an adherence alert if the recorded adherence falls below the configured threshold.

### 3. Verify the Provider Dashboard

1. Start the FastAPI backend and Plotly Dash dashboard.
2. Open http://127.0.0.1:8050.
3. Verify that the fictional patient appears in the patient cohort.
4. Select the patient to view their summary and medication history.
5. Check that the risk score and risk tier populate.
6. Verify that any generated, unacknowledged alerts appear.

The provider dashboard automatically refreshes every 15 seconds.

**Important:** Use only fictional patient information. CareConnect does not currently have the security controls required to protect real patient health information.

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

### Testing Progress

- **Sprint 1:** 7 automated tests passed.
- **Sprint 2:** 10 automated tests passed.
- **Sprint 3:** 12 automated tests passed.
- **Week 13 Testing:** 13 automated tests passed.

The Week 13 testing included an additional unit test for the risk stratification engine, verifying Low, Moderate, and High risk classifications.

The test suite currently contains 13 passing automated tests.

## Development and Security Notes

CareConnect is currently a development prototype.

Only fictional patient information should be used for testing. Authentication, authorization, and additional security controls have not yet been implemented.

The current API is not suitable for use with real patient health information.

The local SQLite database and Python virtual environment are excluded from Git version control.

## Future Development

The following features and improvements are planned for future development:

- **Authentication:** Implement secure user login and authentication.
- **Role-Based Access Control (RBAC):** Restrict access to patient records and system features based on user roles.
- **Patient Portal:** Develop a patient-facing graphical interface for viewing care plans, logging vital signs, and recording medication doses.
- **Risk Stratification Improvements:** Expand risk scoring to incorporate vital sign trends and evaluate scoring rules before any clinical use.
- **Alert Management:** Improve alert acknowledgment and care coordinator workflows.
- **Performance Optimization:**
Continue benchmarking and optimizing database queries, API response times, and dashboard performance, including load testing with larger patient datasets.
- **Accessibility:** Evaluate and improve user interfaces against WCAG accessibility standards.
- **Security Testing:** Validate authentication, authorization, and other safeguards before considering use with real patient information.

CareConnect remains a development prototype and is not suitable for clinical deployment.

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