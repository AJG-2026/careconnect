from risk_engine import calculate_risk


def test_risk_tiers():
    assert calculate_risk(True, False, 95)["risk_tier"] == "Low"
    assert calculate_risk(True, True, 95)["risk_tier"] == "Low"
    assert calculate_risk(True, False, 50)["risk_tier"] == "Moderate"
    assert calculate_risk(True, True, 50)["risk_tier"] == "High"
