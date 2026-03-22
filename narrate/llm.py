# narrate/llm.py
import requests
from config import OLLAMA_MODEL, OLLAMA_URL

def call_llm(prompt: str) -> str:
    response = requests.post(OLLAMA_URL, json={
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False
    })
    return response.json()["response"].strip()

def narrate_executive_summary(analysis: dict) -> str:
    meta = analysis['meta']
    comp = analysis['period_comparison']

    biggest = max(comp.items(), key=lambda x: abs(x[1]['pct_change']))
    direction = "increased" if biggest[1]['pct_change'] > 0 else "decreased"

    prompt = f"""You are a maintenance operations analyst writing an executive summary.
Write 3 sentences only. Be direct and factual. No bullet points.

Data:
- {meta['total_records']} work orders analysed
- Total spend: ${meta['total_cost']:,.2f}
- Period: {meta['date_range_start']} to {meta['date_range_end']}
- Most notable trend: {biggest[0]} costs {direction} by {abs(biggest[1]['pct_change'])}% 
  in the last {meta['recent_months']} months

Write the executive summary now:"""

    return call_llm(prompt)

def narrate_category_insight(category: str, data: dict, comparison: dict, remarks: list) -> str:
    comp = comparison.get(category, {})
    pct = comp.get('pct_change', 0)
    direction = "up" if pct > 0 else "down"

    prompt = f"""You are a maintenance operations analyst. Write 2-3 sentences about this failure category.
Be specific, reference the numbers, and note any operational implication. No bullet points.

Category: {category}
Total work orders: {data['count']}
Total cost: ${data['total_cost']:,.2f}
Recent vs prior period: {direction} {abs(pct)}%
Example technician remarks: {'; '.join(remarks)}

Write the insight now:"""

    return call_llm(prompt)

def narrate_recommendation(analysis: dict) -> str:
    comp = analysis['period_comparison']
    top_costs = sorted(
        analysis['by_category'].items(),
        key=lambda x: x[1]['total_cost'],
        reverse=True
    )[:2]

    prompt = f"""You are a maintenance operations analyst. Write 2 specific, actionable recommendations
based on the data below. Each recommendation should be one sentence. No bullet points, 
number them 1 and 2.

Highest cost categories: {top_costs[0][0]} (${top_costs[0][1]['total_cost']:,.2f}), 
{top_costs[1][0]} (${top_costs[1][1]['total_cost']:,.2f})
Period comparison highlights: {comp}

Write the recommendations now:"""

    return call_llm(prompt)