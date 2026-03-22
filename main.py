# main.py
from analysis.aggregate import run_all
from narrate.llm import (
    narrate_executive_summary,
    narrate_category_insight,
    narrate_recommendation
)
from report.render import render_report
from config import WORK_ORDERS_PATH, OUTPUT_PATH

def main():
    print("=== Maintenance Report Generator ===\n")

    # Stage 1: Aggregate
    print("Loading and aggregating work orders...")
    analysis = run_all(WORK_ORDERS_PATH)
    print(f"  {analysis['meta']['total_records']} records loaded\n")

    # Stage 2: Narrate
    print("Generating narratives via LLM...")

    print("  Executive summary...")
    executive_summary = narrate_executive_summary(analysis)

    print("  Category insights...")
    category_insights = {}
    for cat, data in analysis['by_category'].items():
        print(f"    - {cat}")
        category_insights[cat] = narrate_category_insight(
            category=cat,
            data=data,
            comparison=analysis['period_comparison'],
            remarks=analysis['example_remarks'].get(cat, [])
        )

    print("  Recommendations...")
    recommendations = narrate_recommendation(analysis)

    narratives = {
        "executive_summary": executive_summary,
        "category_insights": category_insights,
        "recommendations":   recommendations
    }

    # Stage 3: Render
    print("\nRendering HTML report...")
    output_path = render_report(analysis, narratives)

    print(f"\nDone. Open in browser: {output_path}")

if __name__ == "__main__":
    main()