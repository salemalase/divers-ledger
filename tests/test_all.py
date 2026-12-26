import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.meko_client import LocalDatapack, MekoMCPClient
from src.agents import run_expedition

def test_retrieval_relevance():
    p = LocalDatapack(); p.memory_add("A", "wind 12 knots calm sea", ["wind"])
    p.memory_add("B", "rice and dates loaded", ["food"])
    hits = p.context_search("wind knots")
    assert hits and "wind" in hits[0]["text"]

def test_isolation():
    a, b = LocalDatapack("a"), LocalDatapack("b")
    a.memory_add("A", "secret route lighthouse")
    assert b.context_search("lighthouse") == []

def test_expedition_go_and_savings():
    r = run_expedition(LocalDatapack())
    assert ("departure", "GO", r["decisions"][0][2]) == r["decisions"][0]
    assert r["retrieved_tokens"] < r["baseline_tokens_3_agents"]
    assert r["traces"]

def test_mcp_request_shape():
    c = MekoMCPClient("pack-1")
    req = c.build_request("context_search", {"query": "wind"})
    assert req["method"] == "tools/call"
    assert req["params"]["arguments"]["datapack_id"] == "pack-1"

def test_no_go_when_wind_too_high():
    r = run_expedition(LocalDatapack(), wind_knots=26)
    assert r["decisions"][0][1] == "NO-GO"
    assert r["parsed"]["wind_knots"] == 26 and r["parsed"]["max_wind_knots"] == 20

def test_no_go_when_water_too_low():
    r = run_expedition(LocalDatapack(), water_cups=5)
    assert r["decisions"][0][1] == "NO-GO"

def test_measurement_fields():
    r = run_expedition(LocalDatapack())
    assert r["memory_adds"] == 6 and r["context_searches"] == 3
    assert r["duplicate_questions_baseline_model"] == 6
    assert r["duplicate_questions_shared"] == 0
    assert 0 < r["token_saving_pct_est"] < 100
    assert len(r["traces"]) == 9
