from variance_audit import SKUS, audit_inventory_with_zscore, optimize_reorder_lp

def test_zscore_anomaly_detection_and_lp_constraints():
    rows = audit_inventory_with_zscore(SKUS, hist_sigma_pct=2.2)
    flagged = [r["sku"] for r in rows if r["stat_anomaly"]]
    assert flagged == ["NS-102", "NS-104"]

    lp = optimize_reorder_lp(SKUS, max_budget=6500.0, max_sqft=220.0)
    assert lp["optimal"] is True
    total_spend = sum(lp["order_quantities"][r["sku"]] * r["unit_cost"] for r in SKUS)
    assert total_spend <= 6500.01
