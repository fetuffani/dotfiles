#!/usr/bin/env python3
"""Estimate lifetime tokens + API-equivalent cost from transcripts. Cached per file."""
import json, os, glob, sys
ROOT = os.path.expanduser("~/.claude/projects")
CACHE = os.path.expanduser("~/.claude/statusline-usage-cache.json")
# $/MTok: input, 5m write, 1h write, cache read, output  (from platform pricing page)
P = {
 "claude-opus-5-5":   (4, 5, 8, 0.20, 20),
 "claude-opus-5":     (5, 6.25, 10, 0.50, 25),
 "claude-opus-4":     (5, 6.25, 10, 0.50, 25),
 "claude-sonnet-5-5": (2, 2.5, 4, 0.10, 10),
 "claude-sonnet-5":   (2, 2.5, 4, 0.20, 10),
 "claude-sonnet-4":   (3, 3.75, 6, 0.30, 15),
 "claude-haiku-5-5":  (0.10, 0.125, 0.20, 0.01, 0.50),
 "claude-haiku-4":    (1, 1.25, 2, 0.10, 5),
}
HAIKU_BIG = (0.50, 0.625, 1, 0.05, 2.50)
ALIAS = {"opus": "claude-opus-5-5", "sonnet": "claude-sonnet-5-5", "haiku": "claude-haiku-5-5"}
def price(model, prompt_len):
    m = ALIAS.get(model, model)
    if m == "claude-haiku-5-5" and prompt_len > 100000: return HAIKU_BIG
    for k in sorted(P, key=len, reverse=True):
        if m.startswith(k): return P[k]
    return None

def scan(path):
    last = {}
    with open(path, errors="replace") as f:
        for line in f:
            if '"usage"' not in line: continue
            try: d = json.loads(line)
            except Exception: continue
            m = d.get("message")
            if not isinstance(m, dict) or not isinstance(m.get("usage"), dict): continue
            if m.get("model") in (None, "<synthetic>"): continue
            last[m.get("id") or d.get("uuid")] = (m["model"], m["usage"])
    tok = 0; cost = 0.0
    for model, u in last.values():
        i = u.get("input_tokens") or 0; o = u.get("output_tokens") or 0
        r = u.get("cache_read_input_tokens") or 0; w = u.get("cache_creation_input_tokens") or 0
        cc = u.get("cache_creation") or {}
        w1 = cc.get("ephemeral_1h_input_tokens") or 0
        w5 = w - w1 if cc else w
        tok += i + o + r + w
        p = price(model, i + r + w)
        if p: cost += (i*p[0] + w5*p[1] + w1*p[2] + r*p[3] + o*p[4]) / 1e6
    return tok, cost

def main():
    try: cache = json.load(open(CACHE))
    except Exception: cache = {}
    new = {}; T = 0; C = 0.0
    for p in glob.glob(ROOT + "/**/*.jsonl", recursive=True):
        st = os.stat(p); key = f"{st.st_size}:{int(st.st_mtime)}"
        e = cache.get(p)
        if not e or e[0] != key: e = [key, *scan(p)]
        new[p] = e; T += e[1]; C += e[2]
    json.dump(new, open(CACHE, "w"))
    print(json.dumps({"tokens": T, "cost": C}))
main()
