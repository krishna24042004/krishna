from collections import Counter
from datetime import datetime, timedelta, timezone

from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy import func

from app import db
from app.models.scan import Scan


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/dashboard/stats")
@jwt_required()
def stats():
    user_id = int(get_jwt_identity())
    total = Scan.query.filter_by(user_id=user_id).count()
    safe = Scan.query.filter_by(user_id=user_id, classification="safe").count()
    suspicious = Scan.query.filter_by(user_id=user_id, classification="suspicious").count()
    phishing = Scan.query.filter_by(user_id=user_id, classification="phishing").count()

    return jsonify({
        "total_scans": total,
        "safe": safe,
        "suspicious": suspicious,
        "phishing": phishing,
    })


@dashboard_bp.get("/dashboard/threat-distribution")
@jwt_required()
def threat_distribution():
    user_id = int(get_jwt_identity())
    rows = (
        db.session.query(Scan.classification, func.count(Scan.id))
        .filter(Scan.user_id == user_id)
        .group_by(Scan.classification)
        .all()
    )
    return jsonify({
        "distribution": [
            {"classification": classification, "count": count}
            for classification, count in rows
        ]
    })


@dashboard_bp.get("/dashboard/activity")
@jwt_required()
def activity():
    user_id = int(get_jwt_identity())
    today = datetime.now(timezone.utc).date()
    first_day = today - timedelta(days=6)
    start = datetime.combine(first_day, datetime.min.time())
    end = datetime.combine(today + timedelta(days=1), datetime.min.time())
    scans = (
        Scan.query
        .filter(
            Scan.user_id == user_id,
            Scan.created_at >= start,
            Scan.created_at < end,
        )
        .order_by(Scan.created_at.asc())
        .all()
    )
    counts = Counter(scan.created_at.date().isoformat() for scan in scans)
    result = []
    for offset in range(7):
        day = (first_day + timedelta(days=offset)).isoformat()
        result.append({"date": day, "count": counts.get(day, 0)})
    return jsonify({"activity": result})
