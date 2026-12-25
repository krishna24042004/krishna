# PHISHGUARD AI

AI-powered suspicious website detection and intelligent online cyber-fraud prevention.

The project has a modular Flask API, React/Vite frontend, persistent user scans, authentication, QR scanning, and a URL-only phishing classifier. The classifier is an advisory signal; it cannot guarantee a site is safe.

## Windows 11 setup

Use Windows PowerShell. Run these commands from the repository root.

### 1. Backend

```powershell
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
python backend\run.py
```

If Python 3.12 is not installed, use `winget install Python.Python.3.12`.

Verify:

```powershell
Invoke-RestMethod http://127.0.0.1:5000/api/health
```

Expected result:

```json
{"status":"ok","service":"PHISHGUARD AI API","phase":"1"}
```

### 2. Frontend

Open a second PowerShell window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Open `http://localhost:5173`.

### 3. MySQL 8.4

The local fallback database is SQLite. To use MySQL, update `backend\.env`:

```text
DATABASE_URL=mysql+pymysql://phishguard_user:change-this-password@127.0.0.1:3306/phishguard
```

Then start MySQL with Docker Desktop:

```powershell
docker compose up -d mysql
```

Change the placeholder passwords in `docker-compose.yml` before using the system outside local development.

## Tests

Backend:

```powershell
$env:PYTHONPATH="backend"
pytest backend/tests -q
```

Frontend:

```powershell
cd frontend
npm install
npm test
npm run build
```

## Phase 2: dataset preprocessing

Phase 2 uses the public UCI Phishing Websites dataset. It is licensed under CC BY 4.0 and contains 11,055 derived feature rows; it does not contain raw URL strings.

Python 3.12 is required for the NumPy, pandas and scikit-learn dependency versions:

```powershell
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
python backend\ml\datasets\fetch_dataset.py
python backend\ml\preprocessing\preprocess_uci.py
```

The preprocessing command writes:

```text
backend/ml/datasets/processed/phishing_features.csv
backend/ml/datasets/processed/train.csv
backend/ml/datasets/processed/test.csv
backend/ml/datasets/processed/feature_columns.csv
backend/ml/datasets/processed/dataset_summary.json
```

Source metadata and citation details are in `backend/ml/datasets/SOURCE_METADATA.json`.

Run the Phase 2 tests:

```powershell
$env:PYTHONPATH="backend"
.\.venv\Scripts\python.exe -m pytest backend/tests/test_phase2_preprocessing.py -q
```

## Phase 3: URL feature extraction

Phase 3 provides parsing and feature extraction without visiting or fetching any URL.

Example API request:

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:5000/api/features/extract `
  -ContentType application/json `
  -Body '{"url":"https://example.com/login"}'
```

The service rejects unsupported schemes, credentials, invalid ports and oversized URLs. IP-address and local hostnames may be analysed as strings; the service never performs DNS lookups or HTTP requests.

Run the Phase 3 tests:

```powershell
$env:PYTHONPATH="backend"
.\.venv\Scripts\python.exe -m pytest backend/tests/test_phase3_features.py -q
```

## Phase 4: machine learning training

Train the URL-only Random Forest, Decision Tree and Logistic Regression comparison using domain-grouped cross-validation, separate calibration and threshold-tuning partitions, and a held-out test partition:

```powershell
python backend\ml\datasets\fetch_phiusiil.py
python backend\ml\preprocessing\preprocess_url_dataset.py
python backend\ml\training\train_url_model.py
```

The active scan endpoint uses only lexical features extracted from the submitted URL and the URL-labeled PhiUSIIL dataset. It never fetches a submitted site or uses webpage-derived training fields. Source, license, labels, fields, and limitations are documented in `backend/ml/datasets/PHIUSIIL_SOURCE_METADATA.json`. Preprocessing removes invalid URLs, normalized duplicates, and conflicting labels; the domain-grouped split is intended to reduce hostname leakage.

The training command writes real held-out metrics and active inference artifacts to `backend/ml/saved_models/`:

- `phishguard_url_selected.joblib`
- `phishguard_url_calibrated.joblib`
- `url_model_comparison.csv`
- `url_model_metadata.json`

The source labels are binary (phishing / legitimate). Suspicious is a documented intermediate-risk band based on the calibrated phishing score and tuned threshold; it is not a third ground-truth class. Risk score is distinct from model confidence and is not a guarantee of maliciousness or safety.

Run the model and URL inference tests:

```powershell
$env:PYTHONPATH="backend"
.\.venv\Scripts\python.exe -m pytest backend/tests/test_phase4_training.py -q
```

Training requires the downloaded dataset and can take several minutes. Re-run the training command after changing preprocessing or URL feature definitions. A URL-only lexical model cannot assess page content, DNS, redirects, hosting reputation, or newly registered domains, and may miss or falsely flag URLs.

## Phase 5: API and database integration

The SQLite fallback database is initialized automatically. For MySQL, set `DATABASE_URL` in `backend/.env` and start the Docker service.

Phase 5 provides:

- Registration and login
- JWT-protected profile, scan, history and dashboard endpoints
- Persistent users and scan records
- Real calibrated model predictions
- Real database-derived dashboard statistics
- Role-based admin endpoint protection

Start the backend:

```powershell
.\.venv\Scripts\python.exe backend\run.py
```

Example registration:

```powershell
$body = @{ name = "Demo User"; email = "demo@example.com"; password = "StrongPass123!" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/auth/register -ContentType application/json -Body $body
```

Run all backend tests:

```powershell
$env:PYTHONPATH="backend"
.\.venv\Scripts\python.exe -m pytest backend/tests -q
```

### QR image scanning

The authenticated `POST /api/qr/scan` endpoint accepts multipart form data with an `image` field. It decodes a single QR code from a PNG, JPEG, or WEBP image up to 5 MB, validates the extracted content as a supported HTTP(S) URL, and passes it through the same feature and ML scan pipeline. It does not open or fetch the extracted URL.

The authenticated `GET /api/scan/history` endpoint returns all scans for the signed-in user, newest first. The Scan History page supports URL search, classification filters, and links to saved scan details. URL scans and QR-derived scans share this history.

## Reports and settings

The Reports page lists saved URL and QR scans and generates a downloadable PDF from each scan's saved URL, extracted features, indicators, risk score, and model confidence, plus classification-based recommended actions. PDF generation runs in the browser; it does not upload the report elsewhere.

Settings support updating the account display name, dark/light theme, desktop scan-completion alerts, and a local reduce-motion preference. Theme, name, and alert preferences are saved to the account through the authenticated profile endpoint. Desktop alerts require browser permission; reduce-motion is stored in this browser.

## Deploy a shareable demo on Render

The root `render.yaml` Blueprint defines a static frontend, Flask API, and PostgreSQL database. To deploy it:

1. In Render, choose **New → Blueprint** and connect this repository.
2. Select the `krishna24042004-phishguard-phase-1` branch and review the three free services before deploying.
3. Share the deployed static site's `onrender.com` URL with friends.

The Blueprint generates separate API secret keys and configures the frontend/API URLs. Render's free web service sleeps after inactivity and can take about a minute to wake. The free PostgreSQL database expires after 30 days; upgrade or export it before then to avoid losing account and scan data. This free configuration is for a demo, not production use.

## Project structure

```text
backend/
  app/
    routes/
    services/
    models/
    utils/
  ml/
    datasets/
    preprocessing/
    training/
    saved_models/
  tests/
  config.py
  run.py
  schema.sql
frontend/
  src/
```
