# Product

<!-- impeccable:product-schema 1 -->

## Platform
web

## Users
People checking a questionable link before deciding whether to interact with it. Administrators manage accounts and review aggregate scan activity.

## Product Purpose
PHISHGUARD AI analyses submitted URL strings and helps people make more informed decisions about suspicious websites. Success means a user can understand the advisory, its evidence, and safer next steps before opening a link.

## Positioning
The product extracts lexical URL features and applies a trained machine-learning model without visiting the submitted website. Its output is a risk advisory, not a guarantee of safety or maliciousness.

## Operating Context
Users access the product in a web browser. Authenticated scans and QR-derived scans are saved to the user's history. A QR image is decoded to text; an extracted URL is never opened. Users can inspect saved scan details and download a report. Administrators have protected user and scan-management views.

## Capabilities and Constraints
- URL scans classify results as Safe, Suspicious, or Phishing; Suspicious is an intermediate model-score policy, not a separately labelled ground-truth class.
- URL analysis uses URL-derived features only. It does not fetch pages, resolve DNS, follow redirects, or inspect hosting reputation.
- QR scanning extracts a URL and sends it through the same scan pipeline without navigating to it.
- Scan records and dashboard figures come from persistent application data. Local development supports SQLite; MySQL is the deployment target.
- The feature-extraction preview is not a full phishing verdict. Authenticated scanning is required to generate and save a model assessment.
- Reports are generated in the browser from saved scan results. The application must not invent scan metrics or imply certainty.

## Brand Commitments
The product name is PHISHGUARD AI. The user supplied cybersecurity product references for the redesign; use them as high-level inspiration while retaining original PHISHGUARD branding, copy, and interface assets.

## Evidence on Hand
The repository contains a working React/Vite frontend, Flask API, trained URL-only model artifacts, user-scoped scan history, QR scanning, and saved scan detail records. Dashboard statistics and chart data are available through authenticated API endpoints. Do not present invented benchmark figures or sample scans as real account data.

## Product Principles
- Make the scan outcome and its uncertainty clear.
- Explain the URL evidence that informed an advisory.
- Never visit a submitted URL as part of analysis.
- Keep account data and scan history user-scoped.
- Prefer real application data over illustrative metrics.

## Accessibility & Inclusion
Preserve keyboard access, visible focus, readable contrast, responsive layouts, and reduced-motion support across the redesigned surfaces.
