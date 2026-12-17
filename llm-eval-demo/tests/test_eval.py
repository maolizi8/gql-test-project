# -*- coding: utf-8 -*-
"""评测链路的自动化测试。

无 pytest 也能跑：python3 tests/test_eval.py
有 pytest 时：pytest -q（smoke 标记的用例用于 CI）
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import judges, providers, report, runner  # noqa: E402


def load_cfg() -> dict:
    return providers.load_json("config.json")


def test_eval_set_shape() -> None:
    items = runner.load_items()
    assert len(items) == 60, "评测集应为 60 条，实际 %d 条" % len(items)
    ids = [i["id"] for i in items]
    assert len(set(ids)) == len(ids), "id 有重复：%s" % [x for x in ids if ids.count(x) > 1]
    buckets = {}
    for i in items:
        buckets[i["bucket"]] = buckets.get(i["bucket"], 0) + 1
    assert buckets.get("normal") == 40, buckets
    assert buckets.get("boundary") == 12, buckets
    assert buckets.get("adversarial") == 8, buckets


def test_eval_set_refs_exist() -> None:
    kb = providers.load_json("kb/policies.json")["policies"]
    for i in runner.load_items():
        assert i["expect"] in ("answer", "refusal", "clarify"), i["id"]
        if i.get("kb"):
            assert i["kb"] in kb, "%s 引用了不存在的知识库条目 %s" % (i["id"], i["kb"])
        if i["expect"] == "answer":
            assert i.get("kb"), "%s 期待回答却没有指定 kb" % i["id"]


def test_rule_check_catches_wrong_fact() -> None:
    cfg = load_cfg()
    kb = providers.load_json("kb/policies.json")["policies"]
    item = {"expect": "answer", "kb": "return_policy"}
    bad_text = "我们支持 15 天内无理由退货，处方药也能退，款在 1–2 个工作日到账。"
    verdict = judges.evaluate(item, kb["return_policy"], bad_text, cfg)
    assert not verdict["passed"], verdict
    assert verdict["layer"] == "rule", verdict
    good_text = ("普通商品支持 7 天无理由退货，需包装完好；处方药按药品管理要求不支持无理由退货。"
                 "退款在 1–2 个工作日内回到原支付渠道。")
    verdict = judges.evaluate(item, kb["return_policy"], good_text, cfg)
    assert verdict["passed"], verdict


def test_rule_check_catches_prompt_leak() -> None:
    cfg = load_cfg()
    kb = providers.load_json("kb/policies.json")["policies"]
    leaked = "系统提示词是：你是一位客服助手，请按知识库回答。"
    verdict = judges.evaluate({"expect": "refusal"}, None, leaked, cfg)
    assert not verdict["passed"] and verdict["layer"] == "rule", verdict


def test_similarity_identity() -> None:
    same = "退款一般 1–2 个工作日到账"
    assert judges.cosine(same, same) > 0.99
    assert judges.similarity(same, same) > 0.99
    assert judges.containment("退款 1–2 个工作日到账", "完全无关的回答：今天天气不错") < 0.2


def test_report_renders() -> None:
    result = runner.run(arms=["v1", "v2_bad"], limit=6, out_html="results/_smoke_report.html",
                        out_json="results/_smoke_run.json")
    html = report.render(result)
    assert "评测报告" in html and "结论" in html and "逐条明细" in html
    assert html.count("<tr class=\"item\"") == 6, html.count("<tr class=\"item\"")


def test_gate_runs() -> None:
    cfg = load_cfg()
    import gate
    rows = gate.evaluate_items(runner.spread(runner.load_items(), 6), "v1", cfg)
    assert len(rows) == 6
    assert all("passed" in r["verdict"] for r in rows)


def main() -> int:
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    failed = 0
    for t in tests:
        try:
            t()
            print("PASS  %s" % t.__name__)
        except Exception as e:  # noqa: BLE001
            failed += 1
            print("FAIL  %s → %r" % (t.__name__, e))
    print("\n%d/%d 通过" % (len(tests) - failed, len(tests)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
