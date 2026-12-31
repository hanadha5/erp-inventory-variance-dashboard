import numpy as np
from scipy.optimize import linprog
import matplotlib.pyplot as plt

SKUS = [
    {"sku": "NS-101", "name": "Scanner Dock", "book": 240, "physical": 236, "unit_cost": 45.0, "sqft": 1.2, "min_req": 20, "max_cap": 80},
    {"sku": "NS-102", "name": "Thermal Label Roll", "book": 500, "physical": 462, "unit_cost": 12.0, "sqft": 0.4, "min_req": 50, "max_cap": 150},
    {"sku": "NS-103", "name": "USB-C Hub Pro", "book": 150, "physical": 149, "unit_cost": 38.0, "sqft": 0.6, "min_req": 15, "max_cap": 60},
    {"sku": "NS-104", "name": "Barcode Handheld", "book": 90, "physical": 81, "unit_cost": 115.0, "sqft": 1.5, "min_req": 10, "max_cap": 40},
    {"sku": "NS-105", "name": "POS Receipt Pack", "book": 400, "physical": 395, "unit_cost": 8.5, "sqft": 0.8, "min_req": 30, "max_cap": 120},
]

def audit_inventory_with_zscore(records: list[dict], hist_sigma_pct: float = 2.2) -> list[dict]:
    """Combines ACTG 1P01 physical-vs-book variance with STAT 1P98 two-tailed Z-test (|Z| > 1.96)."""
    audited = []
    for r in records:
        var_units = r["physical"] - r["book"]
        var_pct = (var_units / r["book"]) * 100.0
        z_score = var_pct / hist_sigma_pct
        audited.append({
            **r,
            "var_units": var_units,
            "var_pct": round(var_pct, 2),
            "var_dollars": round(var_units * r["unit_cost"], 2),
            "z_score": round(z_score, 2),
            "stat_anomaly": abs(z_score) > 1.96,
        })
    return audited

def optimize_reorder_lp(records: list[dict], max_budget: float = 6500.0, max_sqft: float = 220.0) -> dict:
    """ITIS 1P97 Lecture 7 Linear Programming: minimizes holding + procurement cost under budget & space constraints."""
    c = np.array([r["unit_cost"] * 1.18 for r in records])
    A_ub = np.array([
        [r["unit_cost"] for r in records],
        [r["sqft"] for r in records],
    ])
    b_ub = np.array([max_budget, max_sqft])
    bounds = [(r["min_req"], r["max_cap"]) for r in records]
    res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")
    return {
        "optimal": bool(res.success),
        "total_min_cost": round(float(res.fun), 2),
        "order_quantities": {records[i]["sku"]: round(float(res.x[i]), 1) for i in range(len(records))},
    }

def plot_dashboard():
    rows = audit_inventory_with_zscore(SKUS)
    lp = optimize_reorder_lp(SKUS)
    labels = [r["sku"] for r in rows]
    pcts = [r["var_pct"] for r in rows]
    colors = ["#ef4444" if r["stat_anomaly"] else "#10b981" for r in rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    ax1.bar(labels, pcts, color=colors)
    ax1.axhline(-4.31, color="#f59e0b", linestyle="--", label="95% CI Control Limit (Z = -1.96)")
    ax1.axhline(0.0, color="#64748b", linewidth=1)
    ax1.set_title("Cycle-Count Shrinkage Variance & Z-Test Flags")
    ax1.set_ylabel("Variance (%)")
    ax1.legend()

    qtys = [lp["order_quantities"][s] for s in labels]
    ax2.bar(labels, qtys, color="#38bdf8")
    ax2.set_title(f"LP Optimal Reorder Quantities (Min Cost: ${lp['total_min_cost']})")
    ax2.set_ylabel("Optimal Order Units")

    plt.tight_layout()
    plt.savefig("inventory_variance.png", dpi=150)
    return {"anomalies": [r["sku"] for r in rows if r["stat_anomaly"]], "lp_plan": lp}

if __name__ == "__main__":
    print(plot_dashboard())
