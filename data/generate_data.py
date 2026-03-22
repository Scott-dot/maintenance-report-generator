# data/generate_data.py
import random
import csv
from datetime import datetime, timedelta
from pathlib import Path

# --- Schema definition ---

SITES = [
    "Distribution Centre A",
    "Distribution Centre B"
]

EQUIPMENT_TYPES = [
    "Conveyor Belt",
    "Forklift",
    "ASRS Crane",
    "Pallet Wrapper",
    "Loading Dock Door",
    "Refrigeration Unit",
    "Sortation System"
]

FAILURE_CATEGORIES = [
    "Normal Wear",
    "Maintenance Failure",
    "Operational Damage",
    "Supplier-Caused Failure",
    "Design & Installation"
]

# Realistic technician remarks per failure category
REMARKS = {
    "Normal Wear": [
        "Conveyor belt worn through, replaced as scheduled.",
        "Drive chain showing significant wear, lubricated and replaced.",
        "Roller bearing worn beyond tolerance, replaced unit.",
        "Brake pads worn to minimum thickness, replaced.",
        "Belt tension lost due to stretch over time, adjusted and replaced."
    ],
    "Maintenance Failure": [
        "Lubrication missed on last PM cycle, bearing seized.",
        "Filter not replaced on schedule, motor overheated.",
        "Loose bolt not caught during inspection, caused misalignment.",
        "Preventive maintenance overdue, resulted in gear failure.",
        "Oil level not checked, pump ran dry and failed."
    ],
    "Operational Damage": [
        "Forklift collision with dock door, frame bent.",
        "Overloaded pallet caused conveyor jam and belt damage.",
        "Operator error caused sortation arm to strike product.",
        "Load dropped onto roller conveyor, multiple rollers cracked.",
        "Incorrect product loaded into ASRS, collision with crane."
    ],
    "Supplier-Caused Failure": [
        "Motor overheating, trays struggling to move. Drive motor replaced.",
        "Motor shaft damaged, not letting trays convey. Motor replaced.",
        "Supplied component failed within warranty period, no serial captured.",
        "Replacement motor seized after 3 weeks, same part number.",
        "Supplier part did not meet spec, caused premature failure."
    ],
    "Design & Installation": [
        "Cable routing caused chafing against frame, short circuit.",
        "Incorrect bracket installed during commissioning, cracked under load.",
        "Undersized motor for application, ran hot and failed.",
        "Poor weld quality on installation, joint failed under vibration.",
        "Drain not installed to spec, water pooled in motor housing."
    ]
}

COST_RANGES = {
    "Normal Wear":            (200, 1500),
    "Maintenance Failure":    (500, 4000),
    "Operational Damage":     (800, 6000),
    "Supplier-Caused Failure":(1000, 8000),
    "Design & Installation":  (1500, 10000)
}

RESOLUTION_HOURS = {
    "Normal Wear":            (1, 6),
    "Maintenance Failure":    (2, 12),
    "Operational Damage":     (3, 16),
    "Supplier-Caused Failure":(4, 24),
    "Design & Installation":  (6, 32)
}

def generate_work_orders(n: int = 500, months: int = 18) -> list[dict]:
    """Generate n synthetic work orders over the last n months."""
    records = []
    end_date = datetime.today()
    start_date = end_date - timedelta(days=30 * months)

    for i in range(1, n + 1):
        category = random.choice(FAILURE_CATEGORIES)

        # Supplier failures spike in recent 3 months — mirrors your manager's insight 1
        if category == "Supplier-Caused Failure":
            weight = 0.7 if random.random() < 0.5 else 0.3
            days_ago = int((1 - weight) * (end_date - start_date).days)
            date = end_date - timedelta(days=days_ago)
        else:
            date = start_date + timedelta(
                days=random.randint(0, (end_date - start_date).days)
            )

        cost_min, cost_max = COST_RANGES[category]
        res_min, res_max = RESOLUTION_HOURS[category]

        records.append({
            "work_order_id": f"WO-{i:05d}",
            "date": date.strftime("%Y-%m-%d"),
            "site": random.choice(SITES),
            "equipment_type": random.choice(EQUIPMENT_TYPES),
            "failure_category": category,
            "technician_remark": random.choice(REMARKS[category]),
            "cost": round(random.uniform(cost_min, cost_max), 2),
            "resolution_time_hrs": round(random.uniform(res_min, res_max), 1)
        })

    return records

def save_to_csv(records: list[dict], path: str = "./data/work_orders.csv"):
    Path(path).parent.mkdir(exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)
    print(f"Generated {len(records)} work orders → {path}")

if __name__ == "__main__":
    records = generate_work_orders(n=500, months=18)
    save_to_csv(records)