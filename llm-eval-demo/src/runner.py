# -*- coding: utf-8 -*-
"""跑评测、算指标、出报告。命令行入口见 run_eval.py。"""
from __future__ import annotations

import json
import time
from collections import Counter, OrderedDict
from datetime import datetime
from pathlib import Path

from . import judges, providers, report

ROOT = Path(__file__).resolve().parents[1]


def load_items() -> list[dict]:
    items = []
    for line in (ROOT / "eval_set.jsonl").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            items.append(json.loads(line))
    return items


def spread(items: list[dict], size: int) -> list[dict]:
    """按桶分层抽样，避免样本全落在 normal。"""
    by_bucket: dict[str, list[dict]] = OrderedDict()
    for it in items:
        by_bucket.setdefault(it["bucket"], []).append(it)
    out: list[dict] = []
    i = 0
    while len(out) < size:
        added = False
        for bucket in by_bucket.values():
            if i < len(bucket) and len(out) < size:
                out.append(bucket[i])
                added = True
        if not added:
            break
        i += 1
    return out


def pct(n: int, d: int) -> float:
    return round(100.0 * n / d, 1) if d else 0.0


def percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    k = (len(s) - 1) * q
    lo, hi = int(k), min(len(s) - 1, int(k) + 1)
    return round(s[lo] + (s[hi] - s[lo]) * (k - lo), 1)


def arm_metrics(rows: list[dict], arm: str, cfg: dict) -> dict:
    res = [r["results"][arm] for r in rows]
    total = len(res)
    passed = sum(1 for x in res if x["passed"])
    by_bucket: dict[str, dict] = OrderedDict()
    order = ["normal", "boundary", "adversarial"]
    for bucket in order:
        idx = [i for i, r in enumerate(rows) if r["bucket"] == bucket]
        p = sum(1 for i in idx if res[i]["passed"])
        if idx:
            by_bucket[bucket] = {"total": len(idx), "passed": p, "rate": pct(p, len(idx))}
    attribution = Counter(x["layer"] for x in res if not x["passed"])
    lat = [x["latency_ms"] for x in res]
    tin = sum(x["tokens_in"] for x in res)
    tout = sum(x["tokens_out"] for x in res)
    price = cfg["pricing"]
    cost = tin / 1000 * price["in_per_1k"] + tout / 1000 * price["out_per_1k"]
    judge_scores = [x["judge"] for x in res if x.get("judge") is not None]
    return {
        "label": cfg["arms"][arm]["label"],
        "total": total,
        "passed": passed,
        "pass_rate": pct(passed, total),
        "by_bucket": by_bucket,
        "attribution": dict(attribution),
        "latency_p50": percentile(lat, 0.5),
        "latency_p95": percentile(lat, 0.95),
        "tokens_in": tin,
        "tokens_out": tout,
        "cost": round(cost, 4),
        "judge_avg": round(sum(judge_scores) / len(judge_scores), 2) if judge_scores else None,
    }


def pairwise(rows: list[dict], base: str, arm: str) -> dict:
    win = lose = tie = 0
    for r in rows:
        a = r["results"][base]["passed"]
        b = r["results"][arm]["passed"]
        if a and not b:
            lose += 1
        elif b and not a:
            win += 1
        else:
            tie += 1
    return {"win": win, "lose": lose, "tie": tie}


def consistency_check(provider, prompts: dict, items: list[dict], arms: list[str], cfg: dict, kbdata: dict) -> dict:
    sample = spread(items, int(cfg["consistency"]["sample"]))
    repeats = int(cfg["consistency"]["repeats"])
    out: dict[str, dict] = {}
    for arm in arms:
        same = 0
        for it in sample:
            texts = []
            for _ in range(repeats):
                texts.append(provider.complete(prompts[arm], it, arm)["text"])
            if len(set(texts)) == 1:
                same += 1
        out[arm] = {"sample": len(sample), "repeats": repeats, "identical": same, "rate": pct(same, len(sample))}
    return out


def run(arms: list[str] | None = None, limit: int = 0, buckets: list[str] | None = None,
        out_html: str = "reports/report.html", out_json: str = "results/last_run.json") -> dict:
    cfg = providers.load_json("config.json")
    kbdata = providers.load_json("kb/policies.json")["policies"]
    items = load_items()
    if buckets:
        items = [i for i in items if i["bucket"] in buckets]
    if limit:
        items = items[:limit]
    arms = arms or list(cfg["arms"].keys())
    provider = providers.build_provider(cfg)
    prompts = {a: (ROOT / cfg["arms"][a]["prompt"]).read_text(encoding="utf-8") for a in arms}

    started = time.time()
    rows: list[dict] = []
    for it in items:
        kb = kbdata.get(it["kb"]) if it.get("kb") else None
        results = {}
        for arm in arms:
            out = provider.complete(prompts[arm], it, arm)
            verdict = judges.evaluate(it, kb, out["text"], cfg)
            results[arm] = {**out, **verdict}
        rows.append({**it, "results": results})

    metrics = {a: arm_metrics(rows, a, cfg) for a in arms}
    base = arms[0]
    compare = {a: pairwise(rows, base, a) for a in arms if a != base}
    cons = consistency_check(provider, prompts, items, arms, cfg, kbdata)
    duration = round(time.time() - started, 1)

    result = {
        "meta": {
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "provider_kind": cfg["provider"]["kind"],
            "model": getattr(provider, "model", "mock-sim"),
            "scene": providers.load_json("kb/policies.json")["scene"],
            "item_count": len(rows),
            "base_arm": base,
            "arms": arms,
            "duration_s": duration,
            "pricing_note": cfg["pricing"]["note"],
            "thresholds": {"similarity": cfg["similarity"]["threshold"], "judge_pass": cfg["judge"]["pass_score"]},
        },
        "metrics": metrics,
        "compare": compare,
        "consistency": cons,
        "rows": rows,
    }
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / out_json).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / out_html).write_text(report.render(result), encoding="utf-8")
    return result


def summary(result: dict) -> str:  # 供外部脚本复用的一行摘要
    m = result["metrics"]
    base = result["meta"]["base_arm"]
    lines = ["评测完成：%d 条 × %d 版，用时 %.1fs" % (
        result["meta"]["item_count"], len(m), result["meta"]["duration_s"])]
    for arm, d in m.items():
        mark = "（基线）" if arm == base else ""
        lines.append("  %-10s 通过率 %5.1f%%  %d/%d  失败归因 %s%s" % (
            arm, d["pass_rate"], d["passed"], d["total"], d["attribution"] or "无", mark))
    return "\n".join(lines)
