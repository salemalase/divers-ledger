"""Diver's Ledger demo. Offline local backend, clearly labelled.
Run: python3 demo.py   (also shows the NO-GO safety case)"""
from src.meko_client import LocalDatapack
from src.agents import run_expedition

for label, kw in [("Fair weather", {}), ("Storm (wind 26 knots)", {"wind_knots": 26})]:
    r = run_expedition(LocalDatapack(), **kw)
    print(f"== {label} ==")
    print("Backend:", r["backend"])
    for d in r["decisions"]:
        print("Decision:", d)
    q=r["parsed"]; print(f"Parsed from memory: wind={q['wind_knots']:.0f} water={q['water_cups']:.0f} limits wind<={q['max_wind_knots']:.0f} water>={q['min_water_cups']:.0f}")
    print(f"Baseline est. tokens (3 agents, full history): {r['baseline_tokens_3_agents']}")
    print(f"Retrieved est. tokens (shared datapack): {r['retrieved_tokens']} "
          f"({r['token_saving_pct_est']}% less, chars/4 estimate)")
    print(f"Calls: {r['memory_adds']} memory_add + {r['context_searches']} context_search; "
          f"duplicate questions baseline-model {r['duplicate_questions_baseline_model']} -> shared {r['duplicate_questions_shared']}")
    print(f"Traces: {len(r['traces'])}  Local elapsed: {r['elapsed_ms_local']} ms")
    print()
