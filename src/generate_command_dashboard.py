import os
import pandas as pd
import matplotlib.pyplot as plt
import folium
from folium.plugins import Fullscreen

os.makedirs("outputs", exist_ok=True)
LT = chr(60)

submissions = [
    {
        "id": "MOB001", "name": "Kevin Otieno", "phone": "+254712000001",
        "ward": "Nyalenda A", "ps": "Nyalenda Railways Primary", "estate": "Kowino Estate",
        "km": 6.4, "reported": 108, "ai": 104, "dup": "UNIQUE", "zone": "IN_ASSIGNED_ZONE",
        "lat": -0.1185, "lon": 34.7642,
        "track": [[-0.1205, 34.7610], [-0.1195, 34.7625], [-0.1185, 34.7642], [-0.1172, 34.7660]]
    },
    {
        "id": "MOB002", "name": "Mercy Akinyi", "phone": "+254712000002",
        "ward": "Nyalenda B", "ps": "Nyalenda Primary School", "estate": "Kilo Junction Area",
        "km": 4.5, "reported": 62, "ai": 59, "dup": "UNIQUE", "zone": "IN_ASSIGNED_ZONE",
        "lat": -0.1235, "lon": 34.7695,
        "track": [[-0.1255, 34.7670], [-0.1245, 34.7682], [-0.1235, 34.7695]]
    },
    {
        "id": "MOB003", "name": "Brian Omondi", "phone": "+254712000003",
        "ward": "Nyalenda A", "ps": "Dunga Primary School", "estate": "Dunga Beach & Estate",
        "km": 3.1, "reported": 95, "ai": 34, "dup": "UNIQUE", "zone": "IN_ASSIGNED_ZONE",
        "lat": -0.1380, "lon": 34.7395,
        "track": [[-0.1360, 34.7420], [-0.1370, 34.7408], [-0.1380, 34.7395]]
    },
    {
        "id": "MOB004", "name": "Faith Adhiambo", "phone": "+254712000004",
        "ward": "Nyalenda B", "ps": "Joel Omino Primary School", "estate": "Got Owak",
        "km": 5.0, "reported": 80, "ai": 78, "dup": "DUPLICATE", "zone": "IN_ASSIGNED_ZONE",
        "lat": -0.1120, "lon": 34.7720,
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

rows = []
for s in submissions:
    variance = abs(s["reported"] - s["ai"]) / max(s["reported"], 1)
    if s["dup"] == "DUPLICATE" or s["zone"] == "OUTSIDE_ZONE":
        harmonized, status, badge_bg = s["ai"], "DUPLICATE HOLD", "#dc2626"
    elif variance > 0.15:
        harmonized, status, badge_bg = s["ai"], "VARIANCE (AI USED)", "#ea580c"
    else:
        harmonized, status, badge_bg = round((s["reported"] + s["ai"]) / 2), "VERIFIED MATCH", "#16a34a"

    eff = round(harmonized / s["km"], 1) if s["km"] > 0 else 0.0
    score = round(min((harmonized / 100.0) * 50.0, 50.0) + min((s["km"] / 6.0) * 25.0, 25.0) + min((eff / 15.0) * 25.0, 25.0), 1)

    if status == "DUPLICATE HOLD":
        score, payout, note = 0.0, 0, "Action Required: Retake live crowd selfie."
    elif score >= 85:
        payout, note = 7000, "Max tier unlocked! Keep logging for Saturday bonus."
    elif score >= 60:
        gap = round(85.0 - score, 1)
        need = int((gap / 50.0) * 100) + 1
        payout, note = 5000, f"{gap} pts (~{need} recruits or +1.5 km) to KES 7,000"
    elif score >= 35:
        gap = round(60.0 - score, 1)
        need = int((gap / 50.0) * 100) + 1
        payout, note = 3000, f"{gap} pts (~{need} recruits or +1.2 km) to KES 5,000"
    else:
        payout, note = 0, "Incomplete shift - below 35 pt threshold."

    rows.append({**s, "harmonized": harmonized, "status": status, "badge_bg": badge_bg, "eff": eff, "score": score, "payout": payout, "note": note})

df = pd.DataFrame(rows).sort_values(by="score", ascending=False)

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

    popup_txt = f"{LT}b>{st_info['ps']}{LT}/b>{LT}br>Ward: {st_info['ward']}{LT}br>Estates: {st_info['estates']}{LT}br>Reached: {reached}/{st_info['target']} ({label})"
    folium.Circle(location=[st_info["lat"], st_info["lon"]], radius=520, color=color, fill=True, fill_opacity=0.32, popup=popup_txt).add_to(fg_catchments)
fg_catchments.add_to(m)

fg_tracks = folium.FeatureGroup(name="Mobiliser GPS Geocrumb Walk Tracks")
for _, r in df.iterrows():
    folium.PolyLine(locations=r["track"], color="#2563eb", weight=4, opacity=0.85, tooltip=f"{r['name']} - {r['km']} km").add_to(fg_tracks)
    pin_color = "green" if r["payout"] >= 5000 else "orange" if r["payout"] == 3000 else "red"
    pin_txt = f"{LT}b>{r['name']} ({r['id']}){LT}/b>{LT}br>{r['ps']} ({r['estate']}){LT}br>Score: {r['score']} pts - KES {r['payout']:,}"
    folium.Marker(location=[r["lat"], r["lon"]], icon=folium.Icon(color=pin_color, icon="user", prefix="fa"), popup=pin_txt).add_to(fg_tracks)
fg_tracks.add_to(m)

folium.LayerControl(collapsed=False).add_to(m)

total_rec = int(df["harmonized"].sum())
total_km = round(df["km"].sum(), 2)
total_kes = int(df["payout"].sum())
cost_per = round(total_kes / max(total_rec, 1), 2)

banner = f"{LT}div style='background:#0f172a;color:#fff;padding:16px 22px;font-family:sans-serif;'>"
banner += f"{LT}h2 style='margin:0 0 6px 0;'>ArcGIS Field Mobilisation & Automated Command Dashboard (Nyalenda Wards){LT}/h2>"
banner += f"{LT}div style='font-size:13px;color:#cbd5e1;'>Verified Supporters: {total_rec:,} | Distance: {total_km} km | Daily Payroll: KES {total_kes:,} | Cost/Supporter: KES {cost_per}{LT}/div>{LT}/div>"

table_block = f"{LT}div style='max-width:1280px;margin:20px auto;padding:16px;background:#fff;border-radius:8px;font-family:sans-serif;'>"
table_block += f"{LT}h3 style='margin-top:0;'>Live Mobiliser Weighted Score, Anti-Fraud Status & KES 3k-7k Payout Matrix{LT}/h3>"
table_block += f"{LT}table style='width:100%;border-collapse:collapse;font-size:13px;text-align:left;'>"
table_block += f"{LT}tr style='background:#f8fafc;border-bottom:2px solid #cbd5e1;'><th style='padding:8px;'>Mobiliser</th><th>Station</th><th>Walked</th><th>Rep/AI</th><th>Status</th><th>Score</th><th>Pay</th><th>Coaching Gap</th>{LT}/tr>"

for _, r in df.iterrows():
    table_block += f"{LT}tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:8px;'>{r['id']} - {r['name']}</td><td>{r['ps']} ({r['estate']})</td><td>{r['km']} km</td><td>{r['reported']}/{r['ai']}</td><td>{r['status']}</td><td>{r['score']} pts</td><td>KES {r['payout']:,}</td><td>{r['note']}</td>{LT}/tr>"

table_block += f"{LT}/table>{LT}div style='margin-top:16px;text-align:center;'>{LT}img src='outputs/campaign_dashboard_summary.png' style='max-width:100%;'>{LT}/div>{LT}/div>"

m.get_root().html.add_child(folium.Element(banner))
m.get_root().html.add_child(folium.Element(table_block))
m.save("index.html")
print("Dashboard built successfully.")
