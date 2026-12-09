# CareConnect Risk Stratification Engine
# Prototype scoring rules only — not for clinical decision-making.

RISK_SETTINGS = {
    "diabetes_points": 1,
    "hypertension_points": 1,
    "low_adherence_threshold": 80,
    "low_adherence_points": 2,
    "moderate_risk_min": 3,
    "high_risk_min": 4
}


def calculate_risk(
    has_type_2_diabetes: bool,
    has_hypertension: bool,
    adherence_percentage: float | None
):
    score = 0

    if has_type_2_diabetes:
        score += RISK_SETTINGS["diabetes_points"]

    if has_hypertension:
        score += RISK_SETTINGS["hypertension_points"]

    if adherence_percentage is not None:
        if not 0 <= adherence_percentage <= 100:
            raise ValueError("Adherence must be between 0 and 100")

        if adherence_percentage < RISK_SETTINGS["low_adherence_threshold"]:
            score += RISK_SETTINGS["low_adherence_points"]

    if score >= RISK_SETTINGS["high_risk_min"]:
        risk_tier = "High"
    elif score >= RISK_SETTINGS["moderate_risk_min"]:
        risk_tier = "Moderate"
    else:
        risk_tier = "Low"

    return {
        "risk_score": score,
        "risk_tier": risk_tier,
        "adherence_data_available": adherence_percentage is not None
    }