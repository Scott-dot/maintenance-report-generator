# analysis/aggregate.py
import csv
from datetime import datetime, timedelta
from collections import defaultdict

def load_work_orders(path: str = "./data/work_orders.csv") -> list[dict]:
    """Load work orders from CSV, parse types."""
    records = []
    with open(path, 'r', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            row['cost'] = float(row['cost'])
            row['resolution_time_hrs'] = float(row['resolution_time_hrs'])
            row['date'] = datetime.strptime(row['date'], "%Y-%m-%d")
            records.append(row)
    return records

def split_recent_prior(records: list[dict], recent_months: int = 3):
    """Split records into recent and prior periods."""
    cutoff = datetime.today() - timedelta(days=30 * recent_months)
    recent = [r for r in records if r['date'] >= cutoff]
    prior  = [r for r in records if r['date'] < cutoff]
    return recent, prior

def summarise_by_category(records: list[dict]) -> dict:
    """Total cost and count per failure category."""
    summary = defaultdict(lambda: {"count": 0, "total_cost": 0.0})
    for r in records:
        cat = r['failure_category']
        summary[cat]['count'] += 1
        summary[cat]['total_cost'] += r['cost']
    # Round costs
    for cat in summary:
        summary[cat]['total_cost'] = round(summary[cat]['total_cost'], 2)
    return dict(summary)

def summarise_by_site(records: list[dict]) -> dict:
    """Total cost and count per site."""
    summary = defaultdict(lambda: {"count": 0, "total_cost": 0.0})
    for r in records:
        summary[r['site']]['count'] += 1
        summary[r['site']]['total_cost'] += r['cost']
    for site in summary:
        summary[site]['total_cost'] = round(summary[site]['total_cost'], 2)
    return dict(summary)

def summarise_by_equipment(records: list[dict]) -> dict:
    """Total cost and count per equipment type."""
    summary = defaultdict(lambda: {"count": 0, "total_cost": 0.0})
    for r in records:
        summary[r['equipment_type']]['count'] += 1
        summary[r['equipment_type']]['total_cost'] += r['cost']
    for eq in summary:
        summary[eq]['total_cost'] = round(summary[eq]['total_cost'], 2)
    return dict(summary)

def top_remarks_by_category(records: list[dict], n: int = 2) -> dict:
    """Pull n example technician remarks per failure category."""
    remarks = defaultdict(list)
    for r in records:
        if len(remarks[r['failure_category']]) < n:
            remarks[r['failure_category']].append(r['technician_remark'])
    return dict(remarks)

def period_comparison(recent: list[dict], prior: list[dict]) -> dict:
    """
    Compare total cost per category between recent and prior periods.
    Returns pct change per category.
    """
    def cost_by_cat(records):
        totals = defaultdict(float)
        for r in records:
            totals[r['failure_category']] += r['cost']
        return totals

    recent_costs = cost_by_cat(recent)
    prior_costs  = cost_by_cat(prior)

    comparison = {}
    all_cats = set(list(recent_costs.keys()) + list(prior_costs.keys()))
    for cat in all_cats:
        r = recent_costs.get(cat, 0)
        p = prior_costs.get(cat, 0)
        if p > 0:
            pct_change = round(((r - p) / p) * 100, 1)
        else:
            pct_change = 100.0
        comparison[cat] = {
            "recent_cost":  round(r, 2),
            "prior_cost":   round(p, 2),
            "pct_change":   pct_change
        }
    return comparison

def run_all(path: str = "./data/work_orders.csv") -> dict:
    """
    Run all aggregations and return a single analysis dict.
    This is what main.py and the LLM narration layer will consume.
    """
    records = load_work_orders(path)
    recent, prior = split_recent_prior(records)

    total_cost = round(sum(r['cost'] for r in records), 2)
    total_records = len(records)
    date_range_start = min(r['date'] for r in records).strftime("%b %Y")
    date_range_end   = max(r['date'] for r in records).strftime("%b %Y")

    return {
        "meta": {
            "total_records":    total_records,
            "total_cost":       total_cost,
            "date_range_start": date_range_start,
            "date_range_end":   date_range_end,
            "recent_months":    3
        },
        "by_category":      summarise_by_category(records),
        "by_site":          summarise_by_site(records),
        "by_equipment":     summarise_by_equipment(records),
        "period_comparison": period_comparison(recent, prior),
        "example_remarks":  top_remarks_by_category(records)
    }

if __name__ == "__main__":
    import json
    analysis = run_all()
    print(json.dumps(analysis, indent=2))