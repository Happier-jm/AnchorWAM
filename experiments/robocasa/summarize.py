"""Success rate per task and overall from the results.jsonl files written by eval_client.py.

Usage: python experiments/robocasa/summarize.py <eval output dir>
"""
import glob
import json
import sys
from collections import defaultdict

rows, duplicates = {}, 0
for f in sorted(glob.glob(f"{sys.argv[1]}/**/results.jsonl", recursive=True)):
    for line in open(f):
        r = json.loads(line)
        key = (r["task"], r["trial"])
        if key in rows:                                        # keep the first result of a trial
            duplicates += 1
            continue
        rows[key] = r
if duplicates:
    print(f"warning: {duplicates} duplicate trial lines ignored (the first result of each trial is kept)")
per_task = defaultdict(list)
for (task, _), r in sorted(rows.items()):
    per_task[task].append(bool(r["success"]))
for task, s in per_task.items():
    print(f"{task:24s} {100 * sum(s) / len(s):6.2f}  ({sum(s)}/{len(s)})")
rates = [sum(s) / len(s) for s in per_task.values()]
if rates:
    print(f"{'mean over tasks':24s} {100 * sum(rates) / len(rates):6.2f}  ({len(rates)} tasks, {len(rows)} trials)")
