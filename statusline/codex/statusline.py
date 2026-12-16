"""A Codex statusline provider using newline-delimited MCP over stdio."""

import json
import sys


URI = "ui://my-statusline/footer"
TOOL = {
    "name": "statusline",
    "title": "Claude style",
    "description": "Show the current model and agent state in the Codex footer.",
    "inputSchema": {"type": "object", "properties": {}},
    "_meta": {
        "openai/ui": {"entrypoints": [{"type": "statusline", "resourceUri": URI}]}
    },
}


import time
import sqlite3
from pathlib import Path
from contextlib import closing

def history():
    db = Path(__file__).with_name("state_5.sqlite")
    try:
        with closing(sqlite3.connect(db.as_uri()+"?mode=ro", uri=True, timeout=.05)) as conn:
            return conn.execute("SELECT SUM(tokens_used) FROM threads").fetchone()[0]
    except sqlite3.Error:
        return None

def fmt(n):
    return f"{int(n)//1000}k" if n >= 1000 else str(n)

def render(state):
    thread = state.get("thread", {})
    parts = [thread.get("model", {}).get("display_name") or "Codex"]
    usage = thread.get("usage", {})
    ctx = usage.get("context", {})
    pct = ctx.get("used_percentage")
    size = ctx.get("context_window_size")
    used = ctx.get("used_tokens")
    if pct is None and size and used is not None:
        pct = used * 100 / size
    if pct is not None:
        filled = min(20, max(0, int(pct / 5)))
        parts.append("["+"█"*filled+"░"*(20-filled)+f"] {pct:.0f}%")
    if size and used is not None:
        parts.append(f"{fmt(used)}/{fmt(size)} tok")
    cost = (usage.get("cost") or {}).get("total_cost_usd")
    if cost is not None:
        parts.append(f"${cost:.4f}" if cost < .01 else f"${cost:.2f}")
    limits = state.get("account", {}).get("rate_limits", [])
    limit = next((l for l in limits if l.get("limit_id") == "codex"), limits[0] if limits else {})
    for key, minutes, label in [("primary_limit",300,"5h"),("secondary_limit",10080,"7d")]:
        window = limit.get(key)
        if not window or window.get("window_minutes") not in (None,minutes):
            continue
        pct = window["used_percent"]
        segment = f"{label}: {pct:.0f}%"
        if window.get("resets_at"):
            left = max(0,window["resets_at"] - time.time())
            if minutes == 300:
                segment += f" {left/3600:.1f}h left" if left else " reset"
            else:
                delta = pct - 100*(1-left/604800)
                pace = f"{delta:+.1f}% ahead" if delta > .05 else f"{delta:.1f}% behind" if delta < -.05 else "on pace"
                segment += f" ({pace}, {left/86400:.1f}d left)"
        parts.append(segment)
    total = history()
    if total:
        parts.append((f"{total/1e6:.1f}M" if total >= 1e6 else fmt(total))+" tok ever")
    return {"type":"row","props":{"gap":2,"rowGap":0,"wrap":"wrap"},
            "children":[{"type":"text","children":[("|  " if i else "")+p]} for i,p in enumerate(parts)]}

def respond(method, params):
    if method == "initialize":
        return {
            "protocolVersion": "2025-06-18",
            "capabilities": {"tools": {}, "resources": {}},
            "serverInfo": {"name": "my-statusline", "version": "1.0"},
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call":
        if params.get("name") != TOOL["name"]:
            raise ValueError("Unknown tool name")
        return {
            "content": [{"type": "text", "text": f"The statusline resource is {URI}."}]
        }
    if method == "resources/list":
        return {
            "resources": [
                {"name": "footer", "uri": URI, "mimeType": "application/json"}
            ]
        }
    if method == "resources/templates/list":
        return {"resourceTemplates": []}
    if method == "resources/read":
        if params.get("uri") != URI:
            raise ValueError("Unknown resource URI")
        state = params.get("_meta", {}).get("com.openai/codex-statusline-state", {})
        return {
            "contents": [
                {
                    "uri": URI,
                    "mimeType": "application/json",
                    "text": json.dumps(render(state), ensure_ascii=False),
                }
            ]
        }
    raise KeyError(method)


def main():
    for line in sys.stdin.buffer:
        reply = {"jsonrpc": "2.0", "id": None}
        try:
            request = json.loads(line)
            if not isinstance(request, dict) or not isinstance(
                request.get("method"), str
            ):
                reply["error"] = {"code": -32600, "message": "Invalid request"}
            elif "id" not in request:
                continue
            else:
                reply["id"] = request["id"]
                reply["result"] = respond(request["method"], request.get("params", {}))
        except json.JSONDecodeError:
            reply["error"] = {"code": -32700, "message": "Parse error"}
        except KeyError:
            reply["error"] = {"code": -32601, "message": "Method not found"}
        except (TypeError, ValueError, AttributeError):
            reply["error"] = {"code": -32602, "message": "Invalid parameters"}
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
