from app import db
from app.models.scan import Scan, ScanExplanation, ScanFeature
from app.services.feature_service import analyze_url_features
from app.services.prediction_service import predict_url
from app.services.risk_service import build_risk_assessment


def scan_and_persist_url(raw_url: str, user) -> dict:
    result = analyze_url_features(raw_url)
    prediction = predict_url(result["features"])
    assessment = build_risk_assessment(prediction, result["indicators"])

    scan = Scan(
        user_id=user.id,
        submitted_url=result["metadata"]["submitted_url"],
        normalized_url=result["metadata"]["normalized_url"],
        classification=assessment["classification"],
        risk_score=assessment["risk_score"],
        model_confidence=assessment["model_confidence"],
        status="completed",
    )
    db.session.add(scan)
    db.session.flush()

    for name, value in result["features"].items():
        if isinstance(value, list):
            db.session.add(ScanFeature(
                scan_id=scan.id,
                feature_name=name,
                feature_text=",".join(value),
            ))
        elif isinstance(value, (int, float)):
            db.session.add(ScanFeature(
                scan_id=scan.id,
                feature_name=name,
                feature_value=value,
            ))

    for indicator in assessment["indicators"]:
        db.session.add(ScanExplanation(
            scan_id=scan.id,
            feature_name="security_indicator",
            contribution=1,
            direction="risk_increasing",
            explanation=indicator,
        ))

    db.session.commit()
    return {
        "scan_id": scan.id,
        "url": scan.submitted_url,
        "normalized_url": scan.normalized_url,
        "classification": scan.classification,
        "risk_score": scan.risk_score,
        "model_confidence": float(scan.model_confidence),
        "phishing_probability": prediction["phishing_probability"],
        "safe_probability": prediction["safe_probability"],
        "features": result["features"],
        "indicators": assessment["indicators"],
        "recommendations": assessment["recommendations"],
        "probability_note": assessment["probability_note"],
        "model_policy": prediction["policy"],
        "adapter_fields": prediction["adapter_fields"],
        "created_at": scan.created_at.isoformat(),
    }
