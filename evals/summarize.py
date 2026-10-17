#!/usr/bin/env python3
"""Summarize a `claude plugin eval` aggregate-result.json: hit rate, false triggers, cost, tokens.

usage: python3 summarize.py results/<run>/aggregate-result.json
Tokens come from each run's trace.jsonl, which only survives when the eval ran with --keep-temp.
"""
import json, os, re, sys

d = json.load(open(sys.argv[1]))
CALL = re.compile(r'"name":"mcp__plugin_genefox_genefox__([a-z_]+)","input"')


def tokens(path):
    try:
        for line in open(path):
            if '"type":"result"' in line:
                u = json.loads(line).get("usage", {})
                return sum(u.get(k, 0) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
    except Exception:
        pass
    return None


rows = []
for c in d["cases"]:
    neg = c["name"].startswith("neg-")
    runs = c["arms"]["with"]
    hit = [all(g["passed"] for g in r["graders"] if g["name"] in ("right-tool", "no-genefox-call")) for r in runs]
    full = [r["score"] for r in runs]
    cost = [r["costUsd"] for r in runs]
    turns = [r["turns"] for r in runs]
    toks = [tokens(r["tracePath"]) for r in runs]
    toks = [t for t in toks if t]
    rows.append((c["name"], neg, sum(hit), len(hit), sum(full) / len(full), sum(cost) / len(cost), sum(turns) / len(turns), (sum(toks) / len(toks)) if toks else None, c["aggregates"].get("scoreWithout")))

print(f"{'case':36} {'hit':5} {'score':6} {'$':6} {'turns':5} {'tokens':8} without")
for n, neg, h, t, s, cost, tu, tk, wo in rows:
    print(f"{n:36} {h}/{t}   {s:5.2f} {cost:6.3f} {tu:5.1f} {('%d' % tk) if tk else '-':>8} {wo}")
for label, sel in (("positive", False), ("negative", True)):
    sub = [r for r in rows if r[1] == sel]
    h, t = sum(r[2] for r in sub), sum(r[3] for r in sub)
    toks = [r[7] for r in sub if r[7]]
    print(f"{label}: {'false-trigger' if sel else 'hit'} {(t - h) if sel else h}/{t} runs; mean score {sum(r[4] for r in sub)/len(sub):.3f}; mean $/run {sum(r[5] for r in sub)/len(sub):.3f}; mean turns {sum(r[6] for r in sub)/len(sub):.1f}; mean tokens {('%d' % (sum(toks)/len(toks))) if toks else 'n/a'}")
print("total cost", d["costUsd"])
