import os
from typing import List
from agents.schemas import ParsedQuery, FinalAnswer, ComparisonTable
from agents.parser_agent import quick_parse_text
from agents.extractor_agent import extract_via_providers
from agents.ranker_agent import rank_products

def _comparison_table(top):
    cols = ["Title", "Price(₹)", "Rating", "Reviews", "Source"]
    rows = []
    for p in top:
        rows.append({
            "Title": p.title,
            "Price(₹)": str(p.price or "NA"),
            "Rating": str(p.rating or "NA"),
            "Reviews": str(p.reviews_count or "NA"),
            "Source": p.source
        })
    return ComparisonTable(columns=cols, rows=rows)

def run_pipeline(text: str) -> FinalAnswer:
    parsed: ParsedQuery = quick_parse_text(text or "")
    extracted = extract_via_providers(parsed)
    top_n = int(os.getenv("TOP_N", "5"))
    top = rank_products(extracted, parsed, top_n=top_n)

    if top:
        best = top[0]
        summary_lines = [
            f"Best pick: {best.title} (₹{best.price or 'NA'}, ⭐ {best.rating or 'NA'}, {best.reviews_count or 'NA'} reviews).",
            "Other notable options:" if len(top) > 1 else ""
        ]
        for p in top[1:]:
            summary_lines.append(f"- {p.title} (₹{p.price or 'NA'}, ⭐ {p.rating or 'NA'})")
        summary = "\n".join([ln for ln in summary_lines if ln])
    else:
        summary = "No products matched your constraints from the providers available. Try relaxing filters or adding a brand."

    return FinalAnswer(
        parsed=parsed,
        top_products=top,
        comparison=_comparison_table(top),
        summary=summary,
    )
