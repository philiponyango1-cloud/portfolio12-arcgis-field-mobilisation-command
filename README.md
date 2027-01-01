# Real-Time ArcGIS Field Mobilisation & Automated Command System

**[View Live Interactive Command Dashboard (GitHub Pages)](https://github.io)**

![Command Dashboard Statistical Audit Summary](outputs/campaign_dashboard_summary.png)


`ArcGIS Pro` `ArcGIS Dashboards` `ArcGIS Survey123` `ArcGIS Field Maps` `ArcGIS Arcade` `Python` `AI Vision` `Webhooks` `Geospatial Analytics` `Automated Payroll`

An end-to-end geospatial command and field operations pipeline that captures mobile rally data, verifies crowd counts with AI vision, detects spatial/photo fraud, updates live ArcGIS Dashboards every 30 seconds, and dispatches automated 2:00 PM coaching nudges and 5:30 PM M-Pesa payroll summaries.

## Pipeline Architecture

```mermaid
flowchart TD
    A["<b>Field Mobilisers</b><br/>Survey123 + Field Maps Geocrumbs"] --> B["<b>ArcGIS Online</b><br/>Hosted Feature Layer &amp; Media"]
    B --> C{"<b>Webhook &amp; AI Vision</b><br/>Crowd Count + Hash + Geofence"}
    C --> D["<b>ArcGIS Dashboards</b><br/>30s Refresh + Arcade Payout Matrix"]
    D --> E["<b>Two-Way Manager Alerts</b><br/>WhatsApp / SMS Popups + Meet QR"]
    D --> F["<b>python/campaign_engine.py</b><br/>Weighted Score (KES 3k–7k)"]
    F --> G[("<b>M-Pesa Payroll CSV &amp; Gap Report</b><br/>Daily &amp; Saturday 5:30 PM EAT")]
    H["<b>Cron / Task Scheduler</b><br/>2:00 PM Nudge &amp; 5:30 PM Report"] -.-> F

    style A fill:#1e40af,stroke:#93c5fd,stroke-width:2px,color:#ffffff
    style B fill:#0369a1,stroke:#7dd3fc,stroke-width:2px,color:#ffffff
    style C fill:#b45309,stroke:#fcd34d,stroke-width:2px,color:#ffffff
    style D fill:#0f766e,stroke:#5eead4,stroke-width:2px,color:#ffffff
    style E fill:#6d28d9,stroke:#c4b5fd,stroke-width:2px,color:#ffffff
    style F fill:#334155,stroke:#cbd5e1,stroke-width:2px,color:#ffffff
    style G fill:#15803d,stroke:#86efac,stroke-width:2px,color:#ffffff
    style H fill:#be123c,stroke:#fda4af,stroke-width:2px,color:#ffffff
```

---

## Live System Components (Click to View Code & Schemas)
* **Survey123 Smart Form Schema:** [`xlsform/mobilisation_survey_schema.csv`](xlsform/mobilisation_survey_schema.csv) — Enforces unique Mobiliser ID login, GPS geofence checks (`pulldata('@layer')`), `geotrace` walking distance, camera-only watermarked selfies, and conditional Google Meet QR codes.
* **Lookup Tables (Polling Stations & Estates):** [`xlsform/mobilisers_lookup.csv`](xlsform/mobilisers_lookup.csv) & [`xlsform/estates_lookup.csv`](xlsform/estates_lookup.csv) — Maps field agents and constituent estates (e.g., *Kowino*, *Dunga*, *Kilo*) under parent IEBC Polling Stations.
* **Dashboard Aggregation & Payout Arcade:** [`arcade/dashboard_data_expression.js`](arcade/dashboard_data_expression.js) — Groups daily stops per mobiliser, harmonizes AI vs. reported counts, computes the 100-point weighted score, and assigns **KES 3,000 / 5,000 / 7,000** payout tiers.
* **Live Map & Feed Arcade Expressions:** [`arcade/polling_station_attention_map.js`](arcade/polling_station_attention_map.js) & [`arcade/list_harmonization_badges.js`](arcade/list_harmonization_badges.js) — Flips polling station polygons (**Red / Amber / Green**) every 30 seconds and renders green/orange count verification badges with one-click manager alert links.
* **Automated Coaching & Payroll Engine:** [`python/campaign_engine.py`](python/campaign_engine.py) — Dispatches **2:00 PM WhatsApp/SMS coaching nudges** and emails **5:30 PM daily & Saturday** M-Pesa bulk-disbursement CSVs plus unvisited polling-station alerts.

---

## Key Features
* **Two-Tier Spatial Hierarchy (`Polling Station → Estates`):** Anchors reporting to official IEBC Polling Station catchments while cascading into constituent estates to isolate neglected neighborhoods.
* **Four-Layer Anti-Fraud Verification:** Combines camera-only pixel watermarking (`Mobiliser ID | GPS | Date/Time`), perceptual image hash duplicate detection, GPS polygon geofencing, and automated AI vision crowd counting.
* **Continuous Weighted Performance & Payout Matrix (`0–100 pts`):** Scores mobilisers across **50% Verified Recruits (target: 100)**, **25% Distance Walked (target: 6.0 km)**, and **25% Conversion Efficiency (target: 15 recruits/km)** to unlock **KES 3,000 (35+ pts)**, **KES 5,000 (60+ pts)**, or **KES 7,000 (85+ pts)**.
* **Two-Way Command & Virtual Rally Triggers:** Automatically displays scannable **Google Meet QR codes** when rallies exceed 30 supporters and lets the campaign manager push instant lock-screen WhatsApp/SMS popups from the dashboard.
* **Hands-Free Scheduling (`cron` / Task Scheduler):** Runs afternoon motivational gap nudges at **2:00 PM EAT** and executive payroll + coverage gap emails at **5:30 PM EAT** (with a consolidated 7-day joint report every **Saturday at 5:30 PM EAT**).

---

## Automated Verification & Payout Summary

| Mobiliser ID & Name | Polling Station | Walked (km) | Reported / AI Count | Harmonized Status | Weighted Score | Daily Payout |
|---|---|---|---|---|---|---|
| **MOB001 — Kevin Otieno** | Nyalenda Railways Primary | `6.4 km` | `108` / `104` | **VERIFIED MATCH (Green)** | **97.5 / 100** | **KES 7,000** |
| **MOB002 — Mercy Akinyi** | Nyalenda Primary School | `4.5 km` | `62` / `59` | **VERIFIED MATCH (Green)** | **71.0 / 100** | **KES 5,000** |
| **MOB003 — Brian Omondi** | Dunga Primary School | `3.1 km` | `95` / `34` | **VARIANCE FLAGGED (Orange)** | **48.2 / 100** | **KES 3,000** |
| **MOB004 — Faith Adhiambo** | Joel Omino Primary School | `5.0 km` | `80` / `78` | **DUPLICATE PHOTO (Red)** | **0.0 (Hold)** | **KES 0 (Audit)** |

---

## Quick Start

```bash
git clone https://github.com
cd portfolio12-arcgis-field-mobilisation-command
pip install arcgis pandas requests
python python/campaign_engine.py daily_report
```

---

## Privacy & Compliance Notice
* All mobiliser IDs, phone numbers, and field records in `xlsform/*.csv` use synthetic data for portfolio demonstration purposes.
* Production payroll exports (`mpesa_payroll_*.csv`) and raw voter contact attributes are excluded from public views via ArcGIS Hosted Feature Layer Views and `.gitignore`.
* Deployments must comply with applicable data protection and electoral regulations (including the Kenya Data Protection Act, 2019), obtaining participant consent before capturing identifiable photos or video.
