from io import BytesIO

import numpy as np
import zxingcpp
from PIL import Image

from app import create_app
from app.services.qr_service import QRImageError, extract_qr_url


def qr_png(text):
    barcode = zxingcpp.write_barcode(
        zxingcpp.BarcodeFormat.QRCode,
        text,
        width=280,
        height=280,
    )
    pixels = np.frombuffer(barcode, dtype=np.uint8).reshape(barcode.shape)
    image = Image.fromarray(pixels)
    stream = BytesIO()
    image.save(stream, format="PNG")
    stream.seek(0)
    return stream


def registered_client():
    app = create_app("config.TestConfig")
    client = app.test_client()
    response = client.post(
        "/api/auth/register",
        json={
            "name": "QR Test",
            "email": "qr-test@example.com",
            "password": "StrongPass123!",
        },
    )
    return client, response.get_json()["access_token"]


def test_extract_qr_url_without_opening_it():
    assert extract_qr_url(qr_png("https://example.com/login").getvalue()) == "https://example.com/login"


def test_reject_invalid_image():
    try:
        extract_qr_url(b"not an image")
    except QRImageError as error:
        assert "valid supported image" in str(error)
    else:
        raise AssertionError("Invalid image should be rejected.")


def test_qr_scan_endpoint_uses_auth_and_regular_scan_pipeline():
    client, token = registered_client()
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/qr/scan",
        headers=headers,
        data={"image": (qr_png("https://example.com/login"), "code.png")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 201
    body = response.get_json()
    assert body["extracted_url"] == "https://example.com/login"
    assert body["opened_url"] is False
    assert body["scan"]["scan_id"]

    history = client.get("/api/scan/history", headers=headers)
    assert len(history.get_json()["scans"]) == 1


def test_qr_scan_rejects_non_url_payload():
    client, token = registered_client()
    response = client.post(
        "/api/qr/scan",
        headers={"Authorization": f"Bearer {token}"},
        data={"image": (qr_png("plain text, not a URL"), "code.png")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 400
    assert response.get_json()["error"] == "Invalid QR URL"
