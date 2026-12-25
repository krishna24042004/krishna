def build_risk_assessment(prediction: dict, indicators: list[str]) -> dict:
    classification = prediction["classification"]
    if classification == "safe":
        recommendations = [
            "No severe URL indicators were detected, but this remains a machine-learning advisory.",
            "Confirm the domain identity before entering credentials or financial information.",
        ]
    elif classification == "suspicious":
        recommendations = [
            "Do not enter passwords or financial details until the domain is verified.",
            "Check the domain through the organization’s official website.",
        ]
    else:
        recommendations = [
            "Avoid opening or interacting with this URL.",
            "Do not enter credentials or install files.",
            "Report the URL to your organization or security provider.",
        ]

    return {
        "classification": classification,
        "risk_score": prediction["risk_score"],
        "model_confidence": prediction["model_confidence"],
        "indicators": indicators,
        "recommendations": recommendations,
        "probability_note": "Risk score is a 0-100 presentation of the calibrated phishing probability; it is not a guarantee.",
    }
