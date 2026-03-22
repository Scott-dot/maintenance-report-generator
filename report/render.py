# report/render.py
from jinja2 import Environment, FileSystemLoader
from pathlib import Path
from config import OUTPUT_PATH

def render_report(analysis: dict, narratives: dict) -> str:
    """
    Merge analysis data + LLM narratives into the HTML template.
    Returns the output file path.
    """
    env = Environment(loader=FileSystemLoader("./templates"))
    template = env.get_template("report.html")

    # Calculate % of total spend per category for the bar widths
    total_cost = analysis['meta']['total_cost']
    category_pcts = {
        cat: round((data['total_cost'] / total_cost) * 100, 1)
        for cat, data in analysis['by_category'].items()
    }

    html = template.render(
        meta=analysis['meta'],
        by_category=analysis['by_category'],
        by_site=analysis['by_site'],
        by_equipment=analysis['by_equipment'],
        period_comparison=analysis['period_comparison'],
        example_remarks=analysis['example_remarks'],
        category_pcts=category_pcts,
        narratives=narratives
    )

    Path(OUTPUT_PATH).parent.mkdir(exist_ok=True)
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"Report saved → {OUTPUT_PATH}")
    return OUTPUT_PATH