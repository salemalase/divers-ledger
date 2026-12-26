# Diver's Ledger — shared memory for agent teams (ContextCon)

Three agents (Navigator, Provisioner, Safety) plan a pearl-diving expedition
through one Meko datapack: each writes durable facts once, others retrieve
only relevant context, every retrieval is traced, and departure is gated by
shared safety rules parsed from retrieved memory. No people imagery, no
music, no private data.

## Setup
Python 3.10+ only. No dependencies for the demo or tests.

## Run (offline, free, no account)
    python3 demo.py
    python3 -m pytest tests -q        # if pytest is installed
    # without pytest:
    python3 -c "import tests.test_all as t,inspect; [f() for n,f in inspect.getmembers(t,inspect.isfunction) if n.startswith('test_')]; print('all tests passed')"

Demo shows two cases: fair weather -> GO, storm (wind 26 knots) -> NO-GO.

## Measured (local backend, 2026-12-26)
- Baseline estimate: 312 tokens (3 agents each loading full history)
- Retrieved estimate: 113 tokens (63.8% less; chars/4 estimate, not billing)
- Calls: 6 memory_add + 3 context_search, 9 traces
- Duplicate questions: 6 in the stated no-shared-memory model -> 0 shared
  (model: each agent asks each other agent; see src/measure.py)
- 7 tests pass: retrieval relevance, datapack isolation, GO + savings,
  NO-GO on high wind, NO-GO on low water, measurement fields, MCP shape.

## Use real Meko Cloud
Create a free Meko account, make an API key (Settings > API Keys), then set
it only in the environment (never commit it):

    export MEKO_API_KEY=...        # your key, from the Meko portal

MCP endpoint: https://mcp.mekodata.ai/mcp — datapack_id is passed per call
(see src/meko_client.py, MekoMCPClient). Free-tier limits per Meko docs
(checked 2026-12-26): 10 datapacks, 1,000 conversation turns, 10,000 memory
adds, 1,000 searches of each type (lifetime). This demo uses 6 adds + 3
searches, far below the limits.

## Honest limits
- The local backend is a compatible stand-in with the same tool names; it is
  NOT Meko Cloud, and every output labels it so. The Cloud path is
  implemented (MCP JSON-RPC tools/call + Bearer key from env) and its
  request shape is unit-tested, but it has NOT been run live yet: no Meko
  account/key has been created. That is the first step after approval.
- Token numbers are chars/4 estimates on a tiny demo, not billing data.
- Agents are deterministic rules, not LLMs. The decision logic parses
  numbers and thresholds from retrieved memories; LLM wiring is next.
- Duplicate-question baseline is an explicit model, not a measured user study.

## AI disclosure
Built with AI assistance (Muse) under the entrant's direction and rules.
All claims above were verified by running the demo and tests locally;
anything not run live is labelled as such.

## License
MIT — see LICENSE.
