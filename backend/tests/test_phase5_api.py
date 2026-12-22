from datetime import datetime, timedelta, timezone

from app import create_app, db
from app.models.scan import Scan
from app.models.user import User


def create_test_client():
    app = create_app("config.TestConfig")
    return app, app.test_client()


def register_and_login(client, email="user@example.com"):
    register = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": email,
            "password": "StrongPass123!",
        },
    )
    assert register.status_code == 201
    token = register.get_json()["access_token"]
    return token


def test_registration_profile_and_protected_scan():
    app, client = create_test_client()
    token = register_and_login(client)

    profile = client.get(
        "/api/auth/profile",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert profile.status_code == 200
    assert profile.get_json()["user"]["email"] == "user@example.com"

    scan = client.post(
        "/api/scan",
        headers={"Authorization": f"Bearer {token}"},
        json={"url": "https://example.com/login"},
    )
    assert scan.status_code == 201
    payload = scan.get_json()
    assert payload["classification"] in {"safe", "suspicious", "phishing"}
    assert 0 <= payload["risk_score"] <= 100

    detail = client.get(
        f"/api/scan/{payload['scan_id']}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert detail.status_code == 200

    history = client.get(
        "/api/scan/history",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert history.status_code == 200
    assert len(history.get_json()["scans"]) == 1


def test_profile_preferences_can_be_updated_and_invalid_values_are_rejected():
    _, client = create_test_client()
    token = register_and_login(client)
    headers = {"Authorization": f"Bearer {token}"}

    updated = client.patch(
        "/api/auth/profile",
        headers=headers,
        json={
            "name": "Updated User",
            "theme_preference": "light",
            "notifications_enabled": False,
        },
    )
    assert updated.status_code == 200
    assert updated.get_json()["user"] == {
        "id": 1,
        "name": "Updated User",
        "email": "user@example.com",
        "role": "user",
        "theme_preference": "light",
        "notifications_enabled": False,
    }

    invalid = client.patch(
        "/api/auth/profile",
        headers=headers,
        json={"theme_preference": "neon"},
    )
    assert invalid.status_code == 400


def test_admin_routes_reject_regular_user():
    app, client = create_test_client()
    token = register_and_login(client)

    response = client.get(
        "/api/admin/stats",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


def test_unauthenticated_scan_is_rejected():
    app, client = create_test_client()
    response = client.post("/api/scan", json={"url": "https://example.com"})
    assert response.status_code == 401


def test_suspicious_paypal_login_url_scan_is_not_classified_safe():
    _, client = create_test_client()
    token = register_and_login(client)

    response = client.post(
        "/api/scan",
        headers={"Authorization": f"Bearer {token}"},
        json={"url": "https://secure-login-paypal.example.com/verify-account"},
    )

    assert response.status_code == 201
    assert response.get_json()["classification"] in {"suspicious", "phishing"}


def test_scan_history_returns_more_than_one_hundred_records():
    app, client = create_test_client()
    token = register_and_login(client)
    with app.app_context():
        user = User.query.filter_by(email="user@example.com").one()
        db.session.add_all([
            Scan(
                user_id=user.id,
                submitted_url=f"https://example-{index}.com",
                normalized_url=f"https://example-{index}.com/",
                classification="safe",
                risk_score=5,
                model_confidence=0.95,
                status="completed",
            )
            for index in range(105)
        ])
        db.session.commit()

    response = client.get(
        "/api/scan/history",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert len(response.get_json()["scans"]) == 105


def test_dashboard_activity_contains_today_and_seven_calendar_days():
    app, client = create_test_client()
    token = register_and_login(client)
    now = datetime.now(timezone.utc)
    today = now.date()
    with app.app_context():
        user = User.query.filter_by(email="user@example.com").one()
        db.session.add_all([
            Scan(
                user_id=user.id,
                submitted_url="https://six-days-ago.example",
                normalized_url="https://six-days-ago.example/",
                classification="safe",
                risk_score=4,
                model_confidence=0.96,
                status="completed",
                created_at=datetime.combine(today - timedelta(days=6), datetime.min.time()) + timedelta(hours=12),
            ),
            Scan(
                user_id=user.id,
                submitted_url="https://today.example",
                normalized_url="https://today.example/",
                classification="suspicious",
                risk_score=47,
                model_confidence=0.71,
                status="completed",
                created_at=now.replace(tzinfo=None),
            ),
        ])
        db.session.commit()

    response = client.get(
        "/api/dashboard/activity",
        headers={"Authorization": f"Bearer {token}"},
    )
    activity = response.get_json()["activity"]

    assert response.status_code == 200
    assert len(activity) == 7
    assert activity[0]["date"] == (today - timedelta(days=6)).isoformat()
    assert activity[-1] == {"date": today.isoformat(), "count": 1}
