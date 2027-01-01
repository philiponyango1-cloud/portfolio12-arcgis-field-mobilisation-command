
var reports = FeatureSetByName($map, "Daily_Mobilisation_View", ["polling_station", "reported_count", "ai_count"], false);
var ps_name = $feature.PS_NAME;
var target = DefaultValue($feature.TARGET_VOTERS, 100);

var ps_reports = Filter(reports, "polling_station = @ps_name");
var visit_count = Count(ps_reports);

var total_reached = 0;
for (var r in ps_reports) {
    var rep = DefaultValue(r.reported_count, 0);
    var ai = DefaultValue(r.ai_count, 0);
    var valid_num = IIF(ai > 0 && Abs(rep - ai) / Max(rep, 1) > 0.15, ai, rep);
    total_reached += valid_num;
}

var pct = (total_reached / Max(target, 1)) * 100;

if (visit_count == 0) {
    return "Needs Urgent Attention (0 Visits)";
} else if (pct < 50) {
    return "In Progress (<50% Target)";
} else {
    return "Target Track Met (50%+ Target)";
}
