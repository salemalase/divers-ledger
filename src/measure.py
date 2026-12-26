"""Measurement helpers. Token numbers are chars/4 estimates, not billing."""

def est_tokens(text):
    return max(1, len(text) // 4)

def summarize(baseline_chars, retrieved_chars, n_agents=3, memory_adds=0, searches=0, elapsed_ms=None):
    """Baseline: every agent loads full history. Shared: only retrieved hits.
    Duplicate-question model (stated openly): without shared memory each agent
    asks each other agent for its facts = n*(n-1) questions; with a datapack
    those become context_search lookups, zero agent-to-agent questions."""
    base_tok = (max(1, baseline_chars // 4) * n_agents) if baseline_chars else 0
    retr_tok = max(1, retrieved_chars // 4) if retrieved_chars else 0
    return {
        "baseline_tokens_3_agents": base_tok,
        "retrieved_tokens": retr_tok,
        "token_saving_pct_est": round(100 * (1 - retr_tok / base_tok), 1) if base_tok else 0.0,
        "memory_adds": memory_adds,
        "context_searches": searches,
        "duplicate_questions_baseline_model": n_agents * (n_agents - 1),
        "duplicate_questions_shared": 0,
        "elapsed_ms_local": round(elapsed_ms, 2) if elapsed_ms is not None else None,
    }
