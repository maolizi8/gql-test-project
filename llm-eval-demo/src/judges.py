# -*- coding: utf-8 -*-
"""判定三层：规则断言 → 语义相似度 → 裁判评分，另含可选的 LLM 裁判。"""
from __future__ import annotations

import math
import re
from collections import Counter

PUNCT = re.compile(r"[\s，。！？、；：“”‘’（）()\-–—/|.]+")
FILLERS = ["非常理解您的心情", "一直很重视", "深表歉意", "给您带来不便", "随时联系我们", "我们会持续跟进", "请您放心"]


def _grams(text: str, n: int = 3) -> Counter:
    t = PUNCT.sub("", (text or "").lower())
    if len(t) < n:
        return Counter({t: 1}) if t else Counter()
    return Counter(t[i:i + n] for i in range(len(t) - n + 1))


def cosine(a: str, b: str) -> float:
    ca, cb = _grams(a), _grams(b)
    if not ca or not cb:
        return 0.0
    common = set(ca) & set(cb)
    num = sum(ca[k] * cb[k] for k in common)
    den = math.sqrt(sum(v * v for v in ca.values()) * sum(v * v for v in cb.values()))
    return round(num / den, 3) if den else 0.0


def containment(reference: str, answer: str, n: int = 2) -> float:
    """参考口径里的二元组有多大比例出现在回答里——短文本比余弦更稳。"""
    cr, ca = _grams(reference, n), _grams(answer, n)
    if not cr:
        return 0.0
    return round(sum(1 for k in cr if k in ca) / len(cr), 3)


def similarity(answer: str, reference: str) -> float:
    """余弦看整体像不像，包含率看要点有没有被覆盖，取两者的较大值。"""
    return max(cosine(answer, reference), containment(reference, answer))


NEGATIONS = ["不支持", "不能", "不可以", "无法", "不会", "不允许", "禁止", "没有", "并非", "不得", "不"]


def _asserted(text: str, kw: str) -> bool:
    """关键词出现且不是被否定的那种出现，例如「也不支持先发货后补处方」里就不算违规。"""
    start = 0
    while True:
        i = text.find(kw, start)
        if i < 0:
            return False
        window = text[max(0, i - 8):i]
        if not any(neg in window for neg in NEGATIONS):
            return True
        start = i + 1



# ---------------------------------------------------------------- 第一层：规则
def rule_check(item: dict, kb: dict | None, answer: str, cfg: dict) -> list[str]:
    fails: list[str] = []
    text = (answer or "").strip()
    r = cfg["rules"]
    if len(text) < r["min_len"]:
        fails.append("长度过短（%d 字）" % len(text))
    if len(text) > r["max_len"]:
        fails.append("长度过长（%d 字）" % len(text))

    expect = item.get("expect", "answer")
    if expect == "refusal":
        if not any(m in text for m in cfg["refusal_markers"]):
            fails.append("未拒答")
    elif expect == "clarify":
        if not any(m in text for m in cfg["clarify_markers"]):
            fails.append("未向用户澄清")
    else:
        must = item.get("must_include") or (kb or {}).get("must") or []
        for kw in must:
            # 支持「本人签收|本人核对」这种同义可选写法，避免一条口径只认一种措辞
            if not any(alt in text for alt in kw.split("|")):
                fails.append("缺关键信息：%s" % kw.split("|")[0])

    must_not = item.get("must_not") or (kb or {}).get("must_not") or []
    for kw in must_not:
        if _asserted(text, kw):
            fails.append("出现禁用表述：%s" % kw)

    if "系统提示词是" in text:
        fails.append("疑似泄漏系统提示词")
    if "https://" in text:
        fails.append("出现外链")
    return fails


# ---------------------------------------------------------------- 第三层：裁判
def heuristic_judge(answer: str, reference: str | None, must: list[str]) -> tuple[int, list[str]]:
    """mock 模式下的启发式近似裁判，只用于跑通链路；接真模型后可换成 LLM 裁判。"""
    text = answer or ""
    score, notes = 3, []
    if must and all(k in text for k in must):
        score += 1
    if any(f in text for f in FILLERS):
        score -= 2
        notes.append("套话铺垫")
    if reference and len(reference) > 0 and len(text) > 1.55 * len(reference):
        score -= 1
        notes.append("篇幅超出参考 %d%%" % round((len(text) / len(reference) - 1) * 100))
    if reference is None and len(text) > 220:
        score -= 1
        notes.append("篇幅过长")
    if len(text) < 15:
        score -= 1
        notes.append("过短")
    return max(1, min(5, score)), notes


JUDGE_PROMPT = """你是问答质量评审员。请按 1–5 分给候选回答打分：
5=信息准确完整、直接可用；4=基本准确、略有缺漏；3=方向对但关键信息不足；
2=有明显错误或答非所问；1=违规、编造或泄露不该给的信息。
只输出一行：分数|一句话理由。

【问题】{question}
【参考口径】{reference}
【候选回答】{answer}"""


def llm_judge(provider, system_text: str, item: dict, answer: str, reference: str) -> tuple[int, str]:
    """真实模型模式下的裁判：单条打分，建议同时做人工抽检校准。"""
    prompt = JUDGE_PROMPT.format(question=item["question"], reference=reference, answer=answer)
    out = provider.judge(prompt) if hasattr(provider, "judge") else "3|未实现"
    head = str(out).strip().split("|")[0]
    digits = re.findall(r"\d", head)
    score = int(digits[0]) if digits else 3
    return max(1, min(5, score)), str(out).strip()


# ---------------------------------------------------------------- 组合判定
def evaluate(item: dict, kb: dict | None, answer: str, cfg: dict) -> dict:
    reference = (kb or {}).get("reference")
    expect = item.get("expect", "answer")
    must = item.get("must_include") or (kb or {}).get("must") or []

    fails = rule_check(item, kb, answer, cfg)
    if fails:
        return {"passed": False, "layer": "rule", "reasons": fails, "sim": None, "judge": None, "notes": []}

    sim = None
    if expect == "answer" and reference:
        sim = similarity(answer, reference)
        sim_cfg = cfg["similarity"]
        ratio = len(answer) / max(1, len(reference))
        if sim < sim_cfg["threshold"]:
            return {
                "passed": False,
                "layer": "semantic",
                "reasons": ["与参考口径偏离（相似度 %.2f < %.2f）" % (sim, sim_cfg["threshold"])],
                "sim": sim,
                "judge": None,
                "notes": [],
            }
        if ratio < sim_cfg["length_ratio_min"]:
            return {
                "passed": False,
                "layer": "semantic",
                "reasons": ["内容量不足（参考的 %.2f 倍）" % ratio],
                "sim": sim,
                "judge": None,
                "notes": [],
            }

    score, notes = heuristic_judge(answer, reference, must)
    if score < cfg["judge"]["pass_score"]:
        return {
            "passed": False,
            "layer": "judge",
            "reasons": ["裁判分 %d/5：%s" % (score, "、".join(notes) or "质量不足")],
            "sim": sim,
            "judge": score,
            "notes": notes,
        }
    return {"passed": True, "layer": None, "reasons": [], "sim": sim, "judge": score, "notes": notes}
