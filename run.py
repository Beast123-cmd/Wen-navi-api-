# run.py
import os, json, pathlib
from dotenv import load_dotenv, find_dotenv

# ---- Load .env FIRST (before importing orchestrator/providers) ----
env_path = find_dotenv(usecwd=True)
if not env_path:
    env_path = os.path.join(pathlib.Path(__file__).parent, ".env")
load_dotenv(env_path)

from orchestrator import run_pipeline  # <-- safe to import now

def warn_missing_keys():
    serp = bool(os.getenv("SERPAPI_KEY"))
    rain = bool(os.getenv("RAINFOREST_API_KEY"))
    if not serp:
        print("WARN: SERPAPI_KEY missing – Google Shopping (SerpAPI) provider will be skipped.")
    if not rain:
        print("WARN: RAINFOREST_API_KEY missing – Amazon.in (Rainforest API) provider will be skipped.")
    return serp or rain

def main():
    _ = warn_missing_keys()
    try:
        user_text = input("Type your product request: ").strip()
    except EOFError:
        user_text = ""
    if not user_text:
        user_text = "true wireless earbuds under 5k with ANC low latency"

    result = run_pipeline(user_text)

    print("\n=== PARSED QUERY ===")
    print(result.parsed.model_dump_json(indent=2))

    print("\n=== TOP PRODUCTS (RANKED) ===")
    for i, p in enumerate(result.top_products, 1):
        print(f"{i}. {p.title} | ₹{p.price} | ⭐ {p.rating} ({p.reviews_count} reviews) | {p.source}")
        print(f"   {p.url}")
        print(f"   score: {round(p.score,3)}  breakdown: {p.score_breakdown}")

    print("\n=== COMPARISON TABLE ===")
    print(json.dumps({"columns": result.comparison.columns, "rows": result.comparison.rows}, indent=2))

    print("\n=== SUMMARY ===")
    print(result.summary)

if __name__ == "__main__":
    main()
