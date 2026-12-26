"""Three agents sharing one datapack. Deterministic, no LLM needed for demo.
Safety decision parses numbers from retrieved memories and compares them to
the retrieved rule thresholds; it does not hard-code the expected values."""
import re, time
from .measure import summarize

class Agent:
    def __init__(self, name, pack):
        self.name, self.pack = name, pack
        self.loaded_chars = 0
    def remember(self, text, tags=None):
        return self.pack.memory_add(self.name, text, tags)
    def recall(self, query, limit=2):
        hits = self.pack.context_search(query, limit)
        self.loaded_chars += sum(len(h["text"]) for h in hits)
        return hits

def _num(pattern, hits):
    for h in hits:
        m = re.search(pattern, h["text"])
        if m:
            return float(m.group(1))
    return None

def run_expedition(pack, wind_knots=12, water_cups=12):
    t0 = time.perf_counter()
    nav, prov, safe = Agent("Navigator", pack), Agent("Provisioner", pack), Agent("Safety", pack)
    nav.remember(f"Wind from northwest {wind_knots} knots, sea calm until noon, reef channel marked by two buoys.", ["wind", "route"])
    nav.remember("Return route: follow lighthouse bearing 270 degrees after sunset.", ["route", "return"])
    prov.remember(f"Crew of six, water {water_cups} cups per day, dates and rice for two days loaded.", ["provisions", "water"])
    prov.remember("Hourglass and spare rope stored in the pearl chest locker.", ["equipment"])
    safe.remember("Rule: no departure if wind exceeds 20 knots or water below 8 cups per day.", ["safety", "rule"])
    safe.remember("Rescue rule: float first, throw rope, approach from behind.", ["safety", "rescue"])
    decisions = []
    wind_hits = safe.recall("wind knots departure")
    water_hits = safe.recall("water cups per day")
    wind = _num(r"(\d+(?:\.\d+)?) knots", [h for h in wind_hits if "Rule" not in h["text"]])
    water = _num(r"water (\d+(?:\.\d+)?) cups", water_hits)
    max_wind = _num(r"exceeds (\d+(?:\.\d+)?) knots", wind_hits + water_hits)
    min_water = _num(r"below (\d+(?:\.\d+)?) cups", wind_hits + water_hits)
    ok = (None not in (wind, water, max_wind, min_water)
          and wind <= max_wind and water >= min_water)
    decisions.append(("departure", "GO" if ok else "NO-GO",
                      sorted({h["id"] for h in wind_hits + water_hits})))
    route = prov.recall("return route lighthouse")
    decisions.append(("return_route_known", bool(route), [h["id"] for h in route]))
    full_history = "\n".join(m["text"] for m in pack.memories) if hasattr(pack, "memories") else ""
    loaded = nav.loaded_chars + prov.loaded_chars + safe.loaded_chars
    traces = pack.trace_list() if hasattr(pack, "trace_list") else []
    metrics = summarize(len(full_history), loaded, n_agents=3,
        memory_adds=sum(1 for t in traces if t["event"] == "memory_add"),
        searches=sum(1 for t in traces if t["event"] == "context_search"),
        elapsed_ms=(time.perf_counter() - t0) * 1000)
    return {"decisions": decisions, "backend": pack.backend,
            "baseline_chars_per_agent": len(full_history),
            "retrieved_chars_total": loaded,
            "per_agent_loaded_chars": {a.name: a.loaded_chars for a in (nav, prov, safe)},
            "parsed": {"wind_knots": wind, "water_cups": water,
                       "max_wind_knots": max_wind, "min_water_cups": min_water},
            "traces": traces, **metrics}
