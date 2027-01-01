var reported = DefaultValue($datapoint.reported_count, 0);
var ai = DefaultValue($datapoint.ai_count, 0);
var dup = DefaultValue($datapoint.duplicate_flag, "UNIQUE");
var dist = DefaultValue($datapoint.distance_km, 0);
var per_km = IIF(dist > 0, Round(reported / dist, 1), reported);

var status_text = "PENDING AI CHECK";
var badge_color = "#6c757d";
var harmonized = reported;

if (ai > 0) {
    var diff_pct = Abs(reported - ai) / Max(reported, 1);
    if (diff_pct <= 0.15) {
        status_text = "VERIFIED MATCH";
        badge_color = "#28a745";
        harmonized = Round((reported + ai) / 2, 0);
    } else {
        status_text = "VARIANCE FLAGGED";
        badge_color = "#fd7e14";
        harmonized = ai;
    }
}

if (dup == "DUPLICATE") {
    status_text = "DUPLICATE PHOTO";
    badge_color = "#dc3545";
}

var alert_url = "https://arcgis.com"
              + "?field:target_mobiliser_id=" + UrlEncode($datapoint.mobiliser_id)
              + "&field:target_estate=" + UrlEncode($datapoint.estate_visited);

return {
    textColor: "#212529",
    backgroundColor: "#ffffff",
    separatorColor: "#dee2e6",
    selectionColor: "#e9ecef",
    selectionTextColor: "#000000",
    attributes: {
        harmonized_num: harmonized,
        recruits_per_km: per_km + " / km",
        badge_label: status_text,
        badge_hex: badge_color,
        dispatch_link: alert_url
    }
};

