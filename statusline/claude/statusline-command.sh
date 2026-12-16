#!/bin/sh
input=$(cat)

python3 - "$input" <<'EOF'
import sys, json, time, math

raw = sys.argv[1] if len(sys.argv) > 1 else "{}"
try:
    d = json.loads(raw)
except Exception:
    d = {}

DIM   = "\033[2m"
RESET = "\033[0m"
SEP   = DIM + "  |  " + RESET

parts = []

# --- model ---
model = (d.get("model") or {}).get("display_name") or ""
if model:
    parts.append(DIM + model + RESET)

# --- context bar + percentage ---
cw = d.get("context_window") or {}
used_pct = cw.get("used_percentage")
ctx_size = cw.get("context_window_size")
usage    = cw.get("current_usage") or {}
input_tok  = usage.get("input_tokens")
output_tok = usage.get("output_tokens")
cache_write = usage.get("cache_creation_input_tokens", 0) or 0
cache_read  = usage.get("cache_read_input_tokens", 0) or 0

# --- context bar + tokens used / limit ---
if ctx_size and used_pct is not None:
    filled = int(used_pct / 5)
    bar = "█" * filled + "░" * (20 - filled)
    parts.append(DIM + f"[{bar}] {used_pct:.0f}%" + RESET)
    total_ctx = (input_tok or 0) + (cache_write or 0) + (cache_read or 0)
    def kfmt(n):
        return f"{n//1000}k" if n >= 1000 else str(n)
    parts.append(DIM + f"{kfmt(total_ctx)}/{kfmt(ctx_size)} tok" + RESET)

# lifetime estimate from transcripts (statusline-usage.py), refreshed in background every 60s
ever_segment = ""
try:
    import os, subprocess
    home = os.path.expanduser("~/.claude")
    out = home + "/statusline-usage-result.json"
    if not os.path.exists(out) or time.time() - os.path.getmtime(out) > 60:
        subprocess.Popen(f"python3 {home}/statusline-usage.py > {out}.tmp && mv {out}.tmp {out}",
                         shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        if os.path.exists(out): os.utime(out)
    with open(out) as f:
        u = json.load(f)
    def tfmt(n):
        if n >= 1_000_000_000: return f"{n/1e9:.2f}B"
        if n >= 1_000_000: return f"{n/1e6:.1f}M"
        if n >= 1_000: return f"{n//1000}k"
        return str(n)
    c = u["cost"]
    ever_segment = DIM + f"{tfmt(u['tokens'])} tok total (~${c:.0f} API)" + RESET
except Exception:
    pass

# --- cost USD ---
cost_obj = d.get("cost") or {}
total_cost = cost_obj.get("total_cost_usd")
if total_cost is not None:
    cost_str = f"${total_cost:.4f}" if total_cost < 0.01 else f"${total_cost:.2f}"
    parts.append(DIM + cost_str + RESET)

# --- 5-hour rate limit ---
rl = d.get("rate_limits") or {}
five = rl.get("five_hour") or {}
five_pct   = five.get("used_percentage")
five_reset = five.get("resets_at")

if five_pct is not None:
    now = int(time.time())
    time_str = ""
    if five_reset:
        secs_left = five_reset - now
        if secs_left > 0:
            time_str = f" {secs_left / 3600:.1f}h left"
        else:
            time_str = " reset"
    parts.append(DIM + f"5h: {five_pct:.0f}%{time_str}" + RESET)

# --- 7-day rate limit with burndown ---
week = rl.get("seven_day") or {}
week_pct   = week.get("used_percentage")
week_reset = week.get("resets_at")

if week_pct is not None:
    now = int(time.time())
    window_secs = 7 * 24 * 3600
    if week_reset:
        secs_left    = max(week_reset - now, 0)
        secs_elapsed = window_secs - secs_left
        expected_pct = (secs_elapsed / window_secs) * 100
        delta = week_pct - expected_pct
        if delta > 0.05:
            burndown = f"+{delta:.1f}% ahead"
        elif delta < -0.05:
            burndown = f"{delta:.1f}% behind"
        else:
            burndown = "on pace"
        days_left = secs_left / 86400
        parts.append(DIM + f"7d: {week_pct:.0f}% ({burndown}, {days_left:.1f}d left)" + RESET)
    else:
        parts.append(DIM + f"7d: {week_pct:.0f}%" + RESET)

if ever_segment:
    parts.append(ever_segment)

print(SEP.join(parts))
EOF
