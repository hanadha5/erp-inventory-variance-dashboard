# ERP Inventory Variance & Reorder Alert Engine

Automated Unit-of-Measure (UOM) normalization and reorder-point pipeline built from **Information Systems (ITIS 1P97)** and **Management (MGMT 1P96)** concepts using 100% synthetic SKUs.

## Capabilities
- Enforces strict UOM conversion (cases x pack_size + loose_units) to eliminate counting variance.
- Computes Par - OnHand - OpenPOs = OrderQty and flags critical stockout alerts.

## Quick Start
```bash
python src/inventory_alert_engine.py
```

*Disclaimer: 100% synthetic SKU data for academic portfolio demonstration.*

## Visual Output & Verification (ACTG 1P01 / STAT 1P98 Z-Test Shrinkage & ITIS 1P97 Linear Programming Reorder Optimizer)
![Chart](inventory_variance.png)

```bash
pip install numpy scipy matplotlib pytest
pytest -v
```
