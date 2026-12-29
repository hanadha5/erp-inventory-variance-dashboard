import csv

with open('data/synthetic_warehouse_skus.csv') as f:
    for r in csv.DictReader(f):
        pack = int(r['pack_size'])
        total_units = int(r['on_hand_cases']) * pack + int(r['loose_units'])
        order_qty = max(0, int(r['par_units']) - total_units - int(r['open_po_units']))
        status = 'CRITICAL STOCKOUT RISK' if total_units < int(r['par_units']) * 0.25 else 'OK'
        print(f"{r['sku']} | {r['item_name']}: OnHand={total_units}u | Order={order_qty}u ({status})")
