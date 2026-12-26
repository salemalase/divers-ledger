"""Meko datapack access: real MCP client + local compatible backend.

Real backend: MCP JSON-RPC tools/call to https://mcp.mekodata.ai/mcp
with Bearer key from env MEKO_API_KEY (never hard-coded).
Local backend: same tool names, in-memory, for offline demo/tests.
Every result carries backend label so local is never claimed as cloud.
"""
import json, os, re, urllib.request

STOP = set("the a an and or of to in for on is are with".split())

def _tokens(text):
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP]

class LocalDatapack:
    backend = "local-compatible (NOT Meko Cloud)"
    def __init__(self, datapack_id="divers-ledger"):
        self.datapack_id = datapack_id
        self.memories = []   # {id, author, text, tags}
        self.traces = []
        self._n = 0
    def memory_add(self, author, text, tags=None):
        self._n += 1
        m = {"id": f"m{self._n}", "author": author, "text": text, "tags": tags or []}
        self.memories.append(m)
        self.traces.append({"event": "memory_add", "by": author, "id": m["id"]})
        return m
    def context_search(self, query, limit=3):
        q = set(_tokens(query))
        scored = []
        for m in self.memories:
            score = len(q & set(_tokens(m["text"] + " " + " ".join(m["tags"]))))
            if score:
                scored.append((score, m))
        scored.sort(key=lambda x: -x[0])
        hits = [m for _, m in scored[:limit]]
        self.traces.append({"event": "context_search", "query": query,
                            "hits": [h["id"] for h in hits]})
        return hits
    memory_search = context_search
    def trace_list(self):
        return list(self.traces)

class MekoMCPClient:
    backend = "meko-cloud-mcp"
    def __init__(self, datapack_id, endpoint="https://mcp.mekodata.ai/mcp"):
        self.datapack_id = datapack_id
        self.endpoint = endpoint
        self.key = os.environ.get("MEKO_API_KEY", "")
        self._id = 0
    def build_request(self, tool, arguments):
        self._id += 1
        args = dict(arguments); args["datapack_id"] = self.datapack_id
        return {"jsonrpc": "2.0", "id": self._id, "method": "tools/call",
                "params": {"name": tool, "arguments": args}}
    def call(self, tool, arguments):
        if not self.key:
            raise RuntimeError("MEKO_API_KEY not set; create free Meko account/key first")
        body = json.dumps(self.build_request(tool, arguments)).encode()
        req = urllib.request.Request(self.endpoint, data=body, headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.key}",
            "User-Agent": "divers-ledger/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    def memory_add(self, author, text, tags=None):
        return self.call("memory_add", {"content": text, "metadata": {"author": author, "tags": tags or []}})
    def context_search(self, query, limit=3):
        return self.call("context_search", {"query": query, "limit": limit})
