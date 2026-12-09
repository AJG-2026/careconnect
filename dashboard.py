from datetime import date, timedelta

import requests
from dash import Dash, dcc, html, dash_table, Input, Output, State


# CareConnect FastAPI backend
API_URL = "http://127.0.0.1:8000"


def get_date_range():
    today = date.today()
    start = today - timedelta(days=30)

    return {
        "start_date": start.isoformat(),
        "end_date": today.isoformat()
    }


def fetch_api(endpoint, params=None):
    response = requests.get(
        f"{API_URL}{endpoint}",
        params=params,
        timeout=5
    )

    response.raise_for_status()
    return response.json()


# Create Dash application
app = Dash(__name__)

app.title = "CareConnect Provider Dashboard"


# ============================================================
# DASHBOARD LAYOUT
# ============================================================

app.layout = html.Div([

    html.H1("CareConnect Provider Dashboard"),

    html.P(
        "Patient monitoring, risk stratification, and medication adherence"
    ),

    html.P(
        "Development prototype using fictional patient data only."
    ),

    # Automatically refresh every 15 seconds
    dcc.Interval(
        id="refresh-timer",
        interval=15000,
        n_intervals=0
    ),

    html.Div(id="refresh-status"),

    html.H2("Patient Cohort Overview"),

    html.Div(id="cohort-summary"),

    dash_table.DataTable(
        id="cohort-table",
        columns=[
            {"name": "Patient ID", "id": "patient_id"},
            {"name": "Patient Name", "id": "patient_name"},
            {"name": "Adherence %", "id": "adherence_percentage"},
            {"name": "Risk Score", "id": "risk_score"},
            {"name": "Risk Tier", "id": "risk_tier"},
            {"name": "Active Alerts", "id": "active_alert_count"}
        ],
        data=[],
        sort_action="native",
        style_table={"overflowX": "auto"},
        style_cell={
            "textAlign": "left",
            "padding": "10px"
        },
        style_header={
            "fontWeight": "bold",
            "backgroundColor": "#eeeeee"
        }
    ),

    html.H2("Individual Patient Summary"),

    dcc.Dropdown(
        id="patient-selector",
        options=[],
        placeholder="Select a patient"
    ),

    html.Div(id="patient-summary"),

    html.H3("Recent Medication History"),

    html.Div(id="medication-history"),

    html.H2("Active Alerts"),

    html.Div(id="active-alerts")

], style={
    "maxWidth": "1100px",
    "margin": "auto",
    "padding": "25px",
    "fontFamily": "Arial, sans-serif"
})


# ============================================================
# COHORT AND ALERT REFRESH
# ============================================================

@app.callback(
    Output("cohort-table", "data"),
    Output("cohort-summary", "children"),
    Output("patient-selector", "options"),
    Output("patient-selector", "value"),
    Output("active-alerts", "children"),
    Output("refresh-status", "children"),
    Input("refresh-timer", "n_intervals"),
    State("patient-selector", "value")
)
def refresh_dashboard(n_intervals, selected_patient):

    try:
        dates = get_date_range()

        cohort = fetch_api("/provider/cohort", dates)

        alerts = fetch_api("/provider/alerts")

    except requests.RequestException as error:
        return (
            [],
            "Unable to retrieve patient data.",
            [],
            None,
            "Unable to retrieve alerts.",
            f"API connection error: {error}"
        )

    patients = cohort["patients"]

    # Patient dropdown options
    options = [
        {
            "label": patient["patient_name"],
            "value": patient["patient_id"]
        }
        for patient in patients
    ]

    patient_ids = [
        patient["patient_id"]
        for patient in patients
    ]

    # Keep the selected patient if still available
    if selected_patient not in patient_ids:
        selected_patient = patient_ids[0] if patient_ids else None

    # Display active alerts
    if alerts:
        alert_display = html.Ul([
            html.Li(
                f"{alert['patient_name']}: "
                f"{alert['alert_type']} — "
                f"{alert['adherence_percentage']}% adherence "
                f"(threshold: {alert['threshold_percentage']}%)"
            )
            for alert in alerts
        ])
    else:
        alert_display = html.P("No active alerts.")

    return (
        patients,
        f"Active patients: {cohort['patient_count']}",
        options,
        selected_patient,
        alert_display,
        "Dashboard refreshes automatically every 15 seconds."
    )


# ============================================================
# INDIVIDUAL PATIENT DETAILS
# ============================================================

@app.callback(
    Output("patient-summary", "children"),
    Output("medication-history", "children"),
    Input("patient-selector", "value"),
    Input("refresh-timer", "n_intervals")
)
def show_patient_details(patient_id, n_intervals):

    if patient_id is None:
        return "Select a patient.", ""

    try:
        dates = get_date_range()

        risk = fetch_api(
            f"/patients/{patient_id}/risk",
            dates
        )

        history = fetch_api(
            f"/patients/{patient_id}/medication-doses",
            dates
        )

    except requests.RequestException as error:
        return f"Unable to load patient details: {error}", ""

    adherence = risk["adherence_percentage"]

    adherence_text = (
        f"{adherence}%"
        if adherence is not None
        else "No recorded doses"
    )

    summary = html.Div([
        html.H3(risk["patient_name"]),
        html.P(f"Risk Tier: {risk['risk_tier']}"),
        html.P(f"Risk Score: {risk['risk_score']}"),
        html.P(f"Medication Adherence: {adherence_text}")
    ])

    if history:
        medication_display = html.Ul([
            html.Li(
                f"{dose['scheduled_time'] or dose['record_timestamp']}: "
                f"{dose['recorded_status']}"
            )
            for dose in history
        ])
    else:
        medication_display = html.P(
            "No medication doses recorded in this period."
        )

    return summary, medication_display


# ============================================================
# START DASHBOARD SERVER
# ============================================================

if __name__ == "__main__":
    app.run(debug=True, port=8050)