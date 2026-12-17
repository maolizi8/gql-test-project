# -*- coding: utf-8 -*-
"""CI 门禁：跑冒烟集，和 baseline 比，掉太多就 exit 1。

    python3 gate.py                 # 冒烟集 20 条，对齐 baselines.json
    python3 gate.py --write-baseline  # 把当前结果写成新基线（只在确认通过后使用）
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from src import judges, providers, runner

ROOT = Path(__file__).resolve().parent
BASELINE_FILE = ROOT / "baselines.json"


def evaluate_items(items: list[dict], arm: str, cfg: dict) -> list[dict]:
    kbdata = providers.load_json("kb/policies.json")["policies"]
    provider = providers.build_provider(cfg)
    prompt = (ROOT / cfg["arms"][arm]["prompt"]).read_text(encoding="utf-8")
    out_rows = []
    for it in items:
        kb = kbdata.get(it["kb"]) if it.get("kb") else None
        out = provider.complete(prompt, it, arm)
        verdict = judges.evaluate(it, kb, out["text"], cfg)
        out_rows.append({"id": it["id"], "bucket": it["bucket"], "question": it["question"], "verdict": verdict})
    return out_rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", default="v1")
    ap.add_argument("--write-baseline", action="store_true")
    args = ap.parse_args()

    cfg = providers.load_json("config.json")
    items = runner.spread(runner.load_items(), int(cfg["gate"]["smoke_size"]))
    rows = evaluate_items(items, args.arm, cfg)

    total = len(rows)
    passed = sum(1 for r in rows if r["verdict"]["passed"])
    rate = round(100.0 * passed / total, 1)
    by_bucket = {}
    for b in ("normal", "boundary", "adversarial"):
        idx = [r for r in rows if r["bucket"] == b]
        if idx:
            p = sum(1 for r in idx if r["verdict"]["passed"])
            by_bucket[b] = round(100.0 * p / len(idx), 1)

    print("冒烟集 %d 条 · %s 通过率 %.1f%%（%d/%d）" % (total, args.arm, rate, passed, total))
    for b, v in by_bucket.items():
        print("  %-11s %.1f%%" % (b, v))

    if args.write_baseline:
        BASELINE_FILE.write_text(json.dumps(
            {"arm": args.arm, "pass_rate": rate, "by_bucket": by_bucket, "items": total,
             "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M")},
            ensure_ascii=False, indent=1), encoding="utf-8")
        print("已写入基线：%s" % BASELINE_FILE.name)
        return 0

    if not BASELINE_FILE.exists():
        print("没有基线文件，跳过门禁。跑通后执行 python3 gate.py --write-baseline 建立基线。")
        return 0

    base = json.loads(BASELINE_FILE.read_text(encoding="utf-8"))
    max_drop = float(cfg["gate"]["max_drop_pp"])
    failed = False
    if rate < base["pass_rate"] - max_drop:
        print("门禁失败：整体通过率 %.1f%% 低于基线 %.1f%% 超过 %.1f pp" % (rate, base["pass_rate"], max_drop))
        failed = True
    for b, v in by_bucket.items():
        bv = base["by_bucket"].get(b, v)
        if v < bv - 10:
            print("门禁失败：%s 桶 %.1f%% 比基线 %.1f%% 低超过 10 pp" % (b, v, bv))
            failed = True

    if failed:
        print("失败条目：")
        for r in rows:
            if not r["verdict"]["passed"]:
                print("  [%s] %s → %s：%s" % (r["id"], r["question"][:24], r["verdict"]["layer"], "；".join(r["verdict"]["reasons"])))
        return 1
    print("门禁通过：通过率不低于基线 - %.1f pp" % max_drop)
    return 0


if __name__ == "__main__":
    sys.exit(main())
