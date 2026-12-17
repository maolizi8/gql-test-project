# -*- coding: utf-8 -*-
"""评测入口。

默认跑全部版本（v1 / v2_bad / v3_fluffy）：
    python3 run_eval.py

只跑某几版、或先跑一小撮看链路：
    python3 run_eval.py --arms v1,v2_bad --limit 12
    python3 run_eval.py --buckets normal,adversarial
"""
from __future__ import annotations

import argparse

from src import runner


def main() -> None:
    ap = argparse.ArgumentParser(description="LLM 问答回归评测")
    ap.add_argument("--arms", default="", help="逗号分隔的版本，默认全部")
    ap.add_argument("--limit", type=int, default=0, help="只跑前 N 条")
    ap.add_argument("--buckets", default="", help="只跑指定桶，逗号分隔：normal,boundary,adversarial")
    ap.add_argument("--out", default="reports/report.html", help="报告输出路径")
    args = ap.parse_args()

    arms = [a for a in args.arms.split(",") if a] or None
    buckets = [b for b in args.buckets.split(",") if b] or None
    result = runner.run(arms=arms, limit=args.limit, buckets=buckets, out_html=args.out)

    meta = result["meta"]
    print("评测完成：%d 条 × %d 版，用时 %.1fs" % (meta["item_count"], len(meta["arms"]), meta["duration_s"]))
    for arm, d in result["metrics"].items():
        tag = "（基线）" if arm == meta["base_arm"] else ""
        print("  %-11s 通过率 %5.1f%%  %d/%d  失败归因 %s %s"
              % (arm, d["pass_rate"], d["passed"], d["total"], d["attribution"] or "无", tag))
    print("报告：%s" % args.out)


if __name__ == "__main__":
    main()
