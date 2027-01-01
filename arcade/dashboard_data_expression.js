var portal = Portal("https://arcgis.com");
var fs = FeatureSetByPortalItem(
    portal,
    "YOUR_DAILY_VIEW_ITEM_ID",
    0,
    ["mobiliser_id", "mobiliser_name", "assigned_ps", "reported_count", "ai_count", "distance_km", "duplicate_flag", "zone_status"],
    false
);

var grouped = GroupBy(
    fs,
    ["mobiliser_id", "mobiliser_name", "assigned_ps"],
    [
        { name: "total_reported", expression: "reported_count", statistic: "SUM" },
        { name: "total_ai", expression: "ai_count", statistic: "SUM" },
        { name: "total_km", expression: "distance_km", statistic: "SUM" },
        { name: "stops_count", expression: "mobiliser_id", statistic: "COUNT" }
    ]
);

var out_dict = {
    fields: [
        { name: "mobiliser_id", type: "esriFieldTypeString" },
        { name: "mobiliser_name", type: "esriFieldTypeString" },
        { name: "assigned_ps", type: "esriFieldTypeString" },
        { name: "verified_recruits", type: "esriFieldTypeInteger" },
        { name: "total_km", type: "esriFieldTypeDouble" },
        { name: "efficiency", type: "esriFieldTypeDouble" },
        { name: "weighted_score", type: "esriFieldTypeDouble" },
        { name: "payout_kes", type: "esriFieldTypeInteger" },
        { name: "tier_label", type: "esriFieldTypeString" },
        { name: "badge_color", type: "esriFieldTypeString" },
        { name: "coaching_note", type: "esriFieldTypeString" }
    ],
    geometryType: "",
    features: []
};

for (var m in grouped) {
    var mid = m.mobiliser_id;
    var rep = DefaultValue(m.total_reported, 0);
    var ai = DefaultValue(m.total_ai, 0);
    var dist = Round(DefaultValue(m.total_km, 0), 2);

    var flags = Filter(fs, "mobiliser_id = @mid AND (duplicate_flag = 'DUPLICATE' OR zone_status = 'OUTSIDE_ZONE')");
    var has_flag = Count(flags) > 0;

    var valid_recruits = rep;
    if (ai > 0) {
        var diff_pct = Abs(rep - ai) / Max(rep, 1);
        valid_recruits = IIF(diff_pct > 0.15, ai, Round((rep + ai) / 2, 0));
    }

    var eff = IIF(dist > 0, Round(valid_recruits / dist, 1), 0);

    var s_rec = Min((valid_recruits / 100.0) * 50.0, 50.0);
    var s_dst = Min((dist / 6.0) * 25.0, 25.0);
    var s_eff = Min((eff / 15.0) * 25.0, 25.0);
    var score = Round(s_rec + s_dst + s_eff, 1);

    var pay = 0;
    var tier = "BELOW BASE (<35 pts)";
    var hex = "#fd7e14";
    var note = "";

    if (has_flag) {
        pay = 0;
        tier = "AUDIT HOLD (FLAGGED)";
        hex = "#dc3545";
        note = "Audit Hold: Verify zone location or retake live crowd selfie.";
    } else if (score >= 85) {
        pay = 7000;
        tier = "TIER 3: KES 7,000";
        hex = "#198754";
        note = "Max tier unlocked! Keep logging for Saturday bonus lead.";
    } else if (score >= 60) {
        pay = 5000;
        tier = "TIER 2: KES 5,000";
        hex = "#28a745";
        var gap7 = Round(85.0 - score, 1);
        var need7 = Ceil((gap7 / 50.0) * 100);
        note = gap7 + " pts (~" + need7 + " recruits or +1.5 km) to unlock KES 7,000!";
    } else if (score >= 35) {
        pay = 3000;
        tier = "TIER 1: KES 3,000";
        hex = "#0d6efd";
        var gap5 = Round(60.0 - score, 1);
        var need5 = Ceil((gap5 / 50.0) * 100);
        note = gap5 + " pts (~" + need5 + " recruits or +1.2 km) to unlock KES 5,000!";
    } else {
        pay = 0;
        var gap3 = Round(35.0 - score, 1);
        var need3 = Ceil((gap3 / 50.0) * 100);
        note = "Need " + gap3 + " pts (~" + need3 + " recruits + 2 km) for KES 3,000.";
    }

    Push(out_dict.features, {
        attributes: {
            mobiliser_id: mid,
            mobiliser_name: m.mobiliser_name,
            assigned_ps: m.assigned_ps,
            verified_recruits: valid_recruits,
            total_km: dist,
            efficiency: eff,
            weighted_score: score,
            payout_kes: pay,
            tier_label: tier,
            badge_color: hex,
            coaching_note: note
        }
    });
}

return FeatureSet(Text(out_dict));

