
import os
import sys
import smtplib
import requests
from datetime import datetime, timedelta
from email.message import EmailMessage
import pandas as pd
from arcgis.gis import GIS

ARCGIS_URL = "https://arcgis.com"
USERNAME = os.environ["ARCGIS_USER"]
PASSWORD = os.environ["ARCGIS_PASS"]
MOBILISATION_LAYER_ID = "YOUR_MOBILISATION_LAYER_ITEM_ID"
POLLING_STATIONS_LAYER_ID = "YOUR_POLLING_STATIONS_ITEM_ID"
WHATSAPP_WEBHOOK_URL = os.environ["MAKE_OR_TWILIO_WEBHOOK_URL"]
RECIPIENTS = ["candidate@campaign.ke", "manager@campaign.ke", "finance@campaign.ke"]

def score_mobiliser(row):
    if row["duplicate_count"] > 0 or row["outside_zone_count"] > 0:
        return pd.Series([0.0, 0, "AUDIT HOLD", "Audit Hold: Verify zone or retake live crowd selfie."])

    recruits = row["harmonized_recruits"]
    dist = row["distance_km"]
    eff = recruits / dist if dist > 0 else 0.0

    score = round(
        min((recruits / 100.0) * 50.0, 50.0) +
        min((dist / 6.0) * 25.0, 25.0) +
        min((eff / 15.0) * 25.0, 25.0),
        1
    )

    if score >= 85:
        return pd.Series([score, 7000, "Tier 3 (KES 7,000)", "Max KES 7,000 tier unlocked! Keep logging for Saturday bonus."])
    elif score >= 60:
        gap = round(85.0 - score, 1)
        need = int((gap / 50.0) * 100) + 1
        return pd.Series([score, 5000, "Tier 2 (KES 5,000)", f"You are {gap} pts (~{need} recruits or +1.5 km) from KES 7,000!"])
    elif score >= 35:
        gap = round(60.0 - score, 1)
        need = int((gap / 50.0) * 100) + 1
        return pd.Series([score, 3000, "Tier 1 (KES 3,000)", f"You are {gap} pts (~{need} recruits or +1.2 km) from KES 5,000!"])
    else:
        gap = round(35.0 - score, 1)
        need = int((gap / 50.0) * 100) + 1
        return pd.Series([score, 0, "Below Base", f"Need {gap} pts (~{need} recruits + 2 km) before 5:00 PM for KES 3,000."])

def build_summary(gis, days_back=1):
    layer = gis.content.get(MOBILISATION_LAYER_ID).layers[0]
    cutoff = (datetime.utcnow() - timedelta(days=days_back)).strftime("%Y-%m-%d %H:%M:%S")
    df = layer.query(where=f"CreationDate >= TIMESTAMP '{cutoff}'", as_df=True)

    if df.empty:
        return pd.DataFrame(), []

    df["harmonized_recruits"] = df.apply(
        lambda r: r["ai_count"] if (r["ai_count"] > 0 and abs(r["reported_count"] - r["ai_count"]) / max(r["reported_count"], 1) > 0.15) else r["reported_count"],
        axis=1
    )
    df["is_dup"] = (df["duplicate_flag"] == "DUPLICATE").astype(int)
    df["is_outside"] = (df["zone_status"] == "OUTSIDE_ZONE").astype(int)

    summary = df.groupby(["mobiliser_id", "mobiliser_name", "mobiliser_phone", "assigned_ps"], as_index=False).agg(
        harmonized_recruits=("harmonized_recruits", "sum"),
        distance_km=("distance_km", "sum"),
        duplicate_count=("is_dup", "sum"),
        outside_zone_count=("is_outside", "sum")
    )
    summary["distance_km"] = summary["distance_km"].round(2)
    summary["recruits_per_km"] = (summary["harmonized_recruits"] / summary["distance_km"].replace(0, 1)).round(1)
    summary[["weighted_score", "payout_kes", "tier", "coaching_note"]] = summary.apply(score_mobiliser, axis=1)
    summary = summary.sort_values(by="weighted_score", ascending=False)

    ps_layer = gis.content.get(POLLING_STATIONS_LAYER_ID).layers[0]
    all_ps = ps_layer.query(where="1=1", out_fields="PS_NAME,WARD", as_df=True)
    visited_ps = set(df["assigned_ps"].dropna().unique())
    neglected_ps = all_ps[~all_ps["PS_NAME"].isin(visited_ps)][["WARD", "PS_NAME"]].to_dict("records")

    return summary, neglected_ps

def send_afternoon_nudges(summary):
    for _, row in summary.iterrows():
        payload = {
            "phone": row["mobiliser_phone"],
            "mobiliser_name": row["mobiliser_name"],
            "message": f"Hi {row['mobiliser_name']} ({row['mobiliser_id']}): Current Score {row['weighted_score']} pts ({row['tier']}). {row['coaching_note']}"
        }
        requests.post(WHATSAPP_WEBHOOK_URL, json=payload, timeout=10)

def send_payroll_email(summary, neglected_ps, weekly=False):
    label = "Saturday Weekly Joint Campaign & Payroll Report" if weekly else "Daily 5:30 PM Campaign & Payroll Report"
    csv_file = f"mpesa_payroll_{'weekly' if weekly else 'daily'}_{datetime.now().strftime('%Y%m%d')}.csv"

    payroll_cols = ["mobiliser_id", "mobiliser_name", "mobiliser_phone", "assigned_ps", "distance_km", "harmonized_recruits", "recruits_per_km", "weighted_score", "tier", "payout_kes"]
    summary[payroll_cols].to_csv(csv_file, index=False)

    total_kes = summary["payout_kes"].sum()
    total_rec = summary["harmonized_recruits"].sum()
    cost_per_rec = round(total_kes / max(total_rec, 1), 2)
    neglected_text = "\n".join([f"- {p['WARD']}: {p['PS_NAME']}" for p in neglected_ps]) or "None (100% Station Coverage!)"

    msg = EmailMessage()
    msg["Subject"] = f"{label} ({datetime.now().strftime('%d %b %Y')}) | Total Payout: KES {total_kes:,.0f}"
    msg["From"] = os.environ["SMTP_USER"]
    msg["To"] = ", ".join(RECIPIENTS)
    msg.set_content(
        f"{label}\n"
        f"====================================================\n"
        f"Total Verified Supporters: {total_rec:,}\n"
        f"Total Distance Walked: {summary['distance_km'].sum():,.2f} km\n"
        f"Total Payroll Liability: KES {total_kes:,.0f}\n"
        f"Cost Per Verified Supporter: KES {cost_per_rec}\n\n"
        f"POLLING STATIONS REQUIRING ATTENTION (0 VISITS):\n{neglected_text}\n\n"
        f"Attached: Verified M-Pesa Bulk Disbursement CSV."
    )

    with open(csv_file, "rb") as f:
        msg.add_attachment(f.read(), maintype="text", subtype="csv", filename=csv_file)

    with smtplib.SMTP_SSL(os.environ["SMTP_HOST"], 465) as server:
        server.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
        server.send_message(msg)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "daily_report"
    gis = GIS(ARCGIS_URL, USERNAME, PASSWORD)

    if mode == "nudge":
        summary, _ = build_summary(gis, days_back=1)
        if not summary.empty:
            send_afternoon_nudges(summary)
    else:
        is_saturday = (datetime.now().weekday() == 5) or (mode == "weekly_report")
        summary, neglected = build_summary(gis, days_back=7 if is_saturday else 1)
        if not summary.empty:
            send_payroll_email(summary, neglected, weekly=is_saturday)
