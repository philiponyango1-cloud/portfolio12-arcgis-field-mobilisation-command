import os
from string import Template
import pandas as pd
import matplotlib.pyplot as plt
import folium
from folium.plugins import Fullscreen

os.makedirs("outputs", exist_ok=True)

# 1. Sample Field Mobilisation Submissions (Nyalenda A & B Wards, Kisumu)
submissions = [
    {
        "id": "MOB001", "name": "Kevin Otieno", "phone": "+254712000001",
        "ward": "Nyalenda A", "ps": "Nyalenda Railways Primary", "estate": "Kowino Estate",
        "km": 6.4, "reported": 108, "ai": 104, "dup": "UNIQUE", "zone": "IN_ASSIGNED_ZONE",
        "meet": "Yes", "lat": -0.1185, "lon": 34.7642,
        "track": [[-0.1205, 34.7610], [-0.1195, 34.7625], [-0.1185, 34.7642], [-0.1172, 34.7660]]
    },
    {
        "id": "MOB002", "name": "Mercy Akinyi", "phone": "+254712000002",
        "ward": "Nyalenda B", "ps": "Nyalenda Primary School", "estate": "Kilo Junction Area",
        "km": 4.5, "reported": 62, "ai": 59, "dup": "UNIQUE", "zone": "IN_ASSIGNED_ZONE",
        "meet": "Yes", "lat": -0.1235, "lon": 34.7695,
        "track": [[-0.1255, 34.7670], [-0.1245, 34.7682], [-0.1235, 34.7695]]
    },
    {
        "id": "MOB003", "name": "Brian Omondi", "phone": "+254712000003",
        "ward": "Nyalenda A", "ps": "Dunga Primary School", "estate": "Dunga Beach & Estate",
        "km": 3.1, "reported": 95, "ai": 34, "dup": "UNIQUE", "zone": "IN_ASSIGNED_ZONE",
        "meet": "No", "lat": -0.1380, "lon": 34.7395,
        "track": [[-0.1360, 34.7420], [-0.1370, 34.7408], [-0.1380, 34.7395]]
    },
    {
        "id": "MOB004", "name": "Faith Adhiambo", "phone": "+254712000004",
        "ward": "Nyalenda B", "ps": "Joel Omino Primary School", "estate": "Got Owak",
        "km": 5.0, "reported": 80, "ai": 78, "dup": "DUPLICATE", "zone": "IN_ASSIGNED_ZONE",
        "meet": "No", "lat": -0.1120, "lon": 34.7720,
        "track": [[-0.1140, 34.7700], [-0.1130, 34.7710], [-0.1120, 34.7720]]
    }
]

stations = [
    {"ps": "Nyalenda Railways Primary", "ward": "Nyalenda A", "target": 100, "lat": -0.1185, "lon": 34.7642, "estates": "Kowino, Western"},
    {"ps": "Nyalenda Primary School", "ward": "Nyalenda B", "target": 100, "lat": -0.1235, "lon": 34.7695, "estates": "Kilo Junction, Central"},
    {"ps": "Dunga Primary School", "ward": "Nyalenda A", "target": 80, "lat": -0.1380, "lon": 34.7395, "estates": "Dunga Beach, Nanga"},
    {"ps": "Joel Omino Primary School", "ward": "Nyalenda B", "target": 90, "lat": -0.1120, "lon": 34.7720, "estates": "Got Owak, Polyview"},
    {"ps": "Pandpieri Primary School", "ward": "Nyalenda A", "target": 85, "lat": -0.1260, "lon": 34.7560, "estates": "Pandpieri, Kajulu Border"}
]

# 2. Harmonize Counts & Apply Continuous Weighted Score (KES 3,000 - 7,000)
rows = []
for s in submissions:
    variance = abs(s["reported"] - s["ai"]) / max(s["reported"], 1)
    if s["dup"] == "DUPLICATE" or s["zone"] == "OUTSIDE_ZONE":
        harmonized = s["ai"]
        status = "DUPLICATE HOLD"
        badge_cls = "badge-red"
    elif variance > 0.15:
        harmonized = s["ai"]
        status = "VARIANCE (AI USED)"
        badge_cls = "badge-orange"
    else:
        harmonized = round((s["reported"] + s["ai"]) / 2)
        status = "VERIFIED MATCH"
        badge_cls = "badge-green"

    eff = round(harmonized / s["km"], 1) if s["km"] > 0 else 0.0
    score = round(
        min((harmonized / 100.0) * 50.0, 50.0) +
        min((s["km"] / 6.0) * 25.0, 25.0) +
        min((eff / 15.0) * 25.0, 25.0),
        1
    )

    if status == "DUPLICATE HOLD":
        score, payout, tier, note = 0.0, 0, "Audit Hold (KES 0)", "Action Required: Retake live crowd selfie."
    elif score >= 85:
        payout, tier, note = 7000, "Tier 3 (KES 7,000)", "Max tier unlocked! Keep logging for Saturday bonus."
    elif score >= 60:
        gap = round(85.0 - score, 1)
        need = int((gap / 50.0) * 100) + 1
        payout, tier, note = 5000, "Tier 2 (KES 5,000)", f"{gap} pts (~{need} recruits or +1.5 km) to KES 7,000"
    elif score >= 35:
        gap = round(60.0 - score, 1)
        need = int((gap / 50.0) * 100) + 1
        payout, tier, note = 3000, "Tier 1 (KES 3,000)", f"{gap} pts (~{need} recruits or +1.2 km) to KES 5,000"
    else:
        payout, tier, note = 0, "Below Base (<35 pts)", "Incomplete shift — below 35 pt threshold."

    rows.append({**s, "harmonized": harmonized, "status": status, "badge_cls": badge_cls, "eff": eff, "score": score, "payout": payout, "tier": tier, "note": note})

df = pd.DataFrame(rows).sort_values(by="score", ascending=False)

# 3. Generate High-Resolution Statistical Audit Chart
plt.style.use("seaborn-v0_8-whitegrid")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5), dpi=180)
fig.patch.set_facecolor("#f8fafc")

colors_bar = ["#15803d" if p == 7000 else "#22c55e" if p == 5000 else "#2563eb" if p == 3000 else "#dc2626" for p in df["payout"]]
ax1.barh(df["name"][::-1], df["score"][::-1], color=colors_bar[::-1], height=0.55)
ax1.set_xlim(0, 115)
ax1.set_title("Mobiliser Weighted Score & Payout Tiers (KES 3k-7k)", fontsize=11, fontweight="bold", color="#0f172a")
ax1.set_xlabel("Weighted Performance Score (0-100 pts)")
for idx, (_, r) in enumerate(df[::-1].iterrows()):
    ax1.text(r["score"] + 1.5, idx, f"{r['score']} pts (KES {r['payout']:,})", va="center", fontsize=8.5, fontweight="bold")

x = range(len(df))
ax2.bar([i - 0.18 for i in x], df["reported"], width=0.35, label="Reported Count", color="#1e40af")
ax2.bar([i + 0.18 for i in x], df["ai"], width=0.35, label="AI Vision Count", color="#15803d")
ax2.set_xticks(list(x))
ax2.set_xticklabels(df["name"], fontsize=9)
ax2.set_title("Anti-Fraud Audit: Reported vs. AI Vision Crowd Count", fontsize=11, fontweight="bold", color="#0f172a")
ax2.set_ylabel("Supporters Counted")
ax2.legend()

plt.tight_layout()
plt.savefig("outputs/campaign_dashboard_summary.png")
plt.close()

# 4. Build Interactive Folium Map
m = folium.Map(location=[-0.1245, 34.7600], zoom_start=13, tiles="CartoDB positron")
Fullscreen().add_to(m)

ps_reached = df.groupby("ps")["harmonized"].sum().to_dict()

fg_catchments = folium.FeatureGroup(name="Polling Station Catchments (Attention Color-Coded)")
for st_info in stations:
    reached = ps_reached.get(st_info["ps"], 0)
    pct = (reached / st_info["target"]) * 100
    if reached == 0:
        color, label = "#dc2626", "URGENT ATTENTION (0 Visits)"
    elif pct < 50:
        color, label = "#f59e0b", f"In Progress ({pct:.0f}% of Target)"
    else:
        color, label = "#16a34a", f"Target Met ({pct:.0f}% of Target)"

    folium.Circle(
        location=[st_info["lat"], st_info["lon"]],
        radius=520,
        color=color,
        fill=True,
        fill_opacity=0.32,
        popup=folium.Popup(
            f"<b>{st_info['ps']}</b><br>Ward: {st_info['ward']}<br>Estates: {st_info['estates']}<br>"
            f"Verified Reached: {reached} / {st_info['target']}<br><b>Status: {label}</b>",
            max_width=260
        )
    ).add_to(fg_catchments)
fg_catchments.add_to(m)

fg_tracks = folium.FeatureGroup(name="Mobiliser GPS Geocrumb Walk Tracks")
for _, r in df.iterrows():
    folium.PolyLine(
        locations=r["track"],
        color="#2563eb",
        weight=4,
        opacity=0.85,
        tooltip=f"{r['name']} ({r['id']}) — {r['km']} km walked"
    ).add_to(fg_tracks)
    folium.Marker(
        location=[r["lat"], r["lon"]],
        icon=folium.Icon(color="green" if r["payout"] >= 5000 else "orange" if r["payout"] == 3000 else "red", icon="user", prefix="fa"),
        popup=folium.Popup(
            f"<b>{r['name']} ({r['id']})</b><br>Station: {r['ps']} ({r['estate']})<br>"
            f"Walked: {r['km']} km | Efficiency: {r['eff']}/km<br>"
            f"Reported: {r['reported']} | AI Count: {r['ai']}<br>"
            f"<b>Score: {r['score']} pts - KES {r['payout']:,}</b>",
            max_width=260
        )
    ).add_to(fg_tracks)
fg_tracks.add_to(m)

folium.LayerControl(collapsed=False).add_to(m)
map_html = m._repr_html_()

# 5. Assemble Standalone Interactive Command Dashboard (index.html)
total_rec = int(df["harmonized"].sum())
total_km = round(df["km"].sum(), 2)
total_kes = int(df["payout"].sum())
cost_per = round(total_kes / max(total_rec, 1), 2)

table_rows_list = []
for _, r in df.iterrows():
    row_str = (
        f"<tr><td><b>{r['id']}</b> - {r['name']}</td>"
        f"<td>{r['ps']}<br><small style='color:#64748b'>{r['estate']}</small></td>"
        f"<td>{r['km']} km</td>"
        f"<td>{r['reported']} / {r['ai']}</td>"
        f"<td><span class='badge {r['badge_cls']}'>{r['status']}</span></td>"
        f"<td><b>{r['score']} pts</b></td>"
        f"<td><b>KES {r['payout']:,}</b></td>"
        f"<td style='font-size:12px;color:#334155'>{r['note']}</td></tr>"
    )
    table_rows_list.append(row_str)

table_rows = "\n".join(table_rows_list)

html_template = Template("""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ArcGIS Field Mobilisation & Automated Command Dashboard</title>
<style>
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; background: #f1f5f9; color: #0f172a; }
  .topbar { background: #0f172a; color: #fff; padding: 18px 28px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; }
  .topbar h1 { margin: 0; font-size: 20px; }
  .topbar span { font-size: 13px; color: #94a3b8; }
  .container { max-width: 1280px; margin: 20px auto; padding: 0 18px; }
  .kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; margin-bottom: 20px; }
  .card { background: #fff; border-radius: 10px; padding: 18px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }
  .kpi-title { font-size: 12px; text-transform: uppercase; color: #64748b; font-weight: 600; }
  .kpi-val { font-size: 28px; font-weight: 800; margin: 6px 0; color: #0f172a; }
  .kpi-sub { font-size: 12px; color: #16a34a; font-weight: 600; }
