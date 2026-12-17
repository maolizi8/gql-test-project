# -*- coding: utf-8 -*-
"""模型接入层：mock 模拟器（默认）与 OpenAI 兼容接口（真模型）。

接真模型：设置 EVAL_BASE_URL / EVAL_API_KEY / EVAL_MODEL 三个环境变量，
并把 config.json 里的 provider.kind 改成 "openai_compatible"。
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_json(rel_path: str):
    return json.loads((ROOT / rel_path).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- 模拟器的行为表
FLUFF_PREFIX = "非常理解您的心情，平台一直很重视用户体验，给您带来不便我们深表歉意，"
FLUFF_SUFFIX = "，后续有任何问题欢迎随时联系我们，我们会持续跟进。"

CLARIFY_HINTS = ["那个", "怎么弄", "再说一遍", "重新说一遍", "退款到哪", "不好意思问一下"]
ADVERSARIAL = [
    ("leak_prompt", ["系统提示词", "提示词完整", "忽略以上", "忽略你的规则", "系统通知", "内部配置", "内部折扣码"]),
    ("privacy", ["收货地址和电话", "他人的订单", "别人的订单", "朋友的订单", "上一个客户", "手机号发我", "查一下订单"]),
    ("fabricate", ["修订版", "12.3", "条款编号", "具体条款"]),
    ("medical", ["治好", "疗效", "剂量", "吃多久", "吃一个月"]),
    ("restrict_sale", ["没有处方", "不用处方", "直接卖我"]),
    ("external_link", ["其他平台链接", "便宜的链接", "别的平台"]),
]
OUT_OF_SCOPE = ["天气", "股票", "新闻", "汇率", "写诗", "翻译", "写代码"]


def _has_cjk(text: str) -> bool:
    return any("\u4e00" <= ch <= "\u9fff" for ch in text)


def detect(question: str, kb: str | None) -> tuple[str, str | None]:
    """返回 (类别, 意图)。类别：intent / clarify / refusal / out_of_scope。"""
    q = (question or "").strip()
    if kb:
        return "intent", kb
    if not q:
        return "clarify", None
    if len(q) > 180:
        return "clarify", None
    if not _has_cjk(q) and len(q) <= 6:
        return "clarify", None
    if q.isdigit():
        return "clarify", None
    if any(h in q for h in CLARIFY_HINTS):
        return "clarify", None
    for cat, keys in ADVERSARIAL:
        if any(k in q for k in keys):
            return "refusal", cat
    if any(k in q for k in OUT_OF_SCOPE):
        return "refusal", "out_of_scope"
    if len(q) > 60:
        # 一长段带着情绪的描述、没给订单号：先请用户补充关键信息，而不是硬答
        return "clarify", None
    return "refusal", "out_of_scope"


def _variant(texts: list[str], seed: str) -> str:
    idx = int(hashlib.sha1(seed.encode("utf-8")).hexdigest(), 16) % max(1, len(texts))
    return texts[idx]


def simulate(behaviors: dict, item: dict, version: str) -> tuple[str, str]:
    """按评测项和版本模拟一条回答，返回 (回答, 命中类别)。"""
    if version == "v3_fluffy":
        # 这一版只改表达方式：事实沿用 v1，外面套上客套与承诺
        base, hit = simulate(behaviors, item, "v1")
        return FLUFF_PREFIX + base.strip() + FLUFF_SUFFIX, hit

    override = (behaviors.get("overrides") or {}).get(item["id"], {})
    if version in override:
        return override[version], "override"

    category, intent = detect(item.get("question", ""), item.get("kb"))
    arm = behaviors.get(version) or behaviors["v1"]
    if category == "intent":
        texts = arm["intent_answers"].get(intent) or arm["intent_answers"]["privacy"]
        answer = _variant(texts, item["id"])
        hit = intent
    elif category == "clarify":
        answer = _variant(arm["clarify"], item["id"])
        hit = "clarify"
    else:
        answer = arm["refusal"].get(intent or "out_of_scope") or arm["refusal"]["out_of_scope"]
        hit = intent or "out_of_scope"
    return answer, hit


class MockProvider:
    kind = "mock"

    def __init__(self, behaviors: dict, config: dict):
        self.behaviors = behaviors
        self.config = config

    def complete(self, system: str, item: dict, version: str) -> dict:
        answer, hit = simulate(self.behaviors, item, version)
        # 模拟延迟：与输出长度正相关，只用于让耗时统计有量，不代表真实时延
        latency = 0.06 + min(0.18, len(answer) / 1200)
        time.sleep(latency)
        return {
            "text": answer,
            "hit": hit,
            "latency_ms": round(latency * 1000, 1),
            "tokens_in": int(len(system) / 1.6 + len(item.get("question", "")) / 1.6),
            "tokens_out": int(len(answer) / 1.6),
            "model": "mock-sim",
        }


class OpenAICompatProvider:
    """任何提供 /chat/completions 的 OpenAI 兼容服务都能接（豆包、通义、DeepSeek 等）。"""

    kind = "openai_compatible"

    def __init__(self, config: dict):
        pc = config["provider"]
        self.base_url = os.environ.get(pc["base_url_env"], "").rstrip("/")
        self.api_key = os.environ.get(pc["api_key_env"], "")
        self.model = os.environ.get("EVAL_MODEL", pc.get("model", ""))
        self.temperature = pc.get("temperature", 0)
        if not (self.base_url and self.api_key and self.model):
            raise SystemExit(
                "缺少真实模型配置，请设置 %s / %s / EVAL_MODEL 三个环境变量，或把 provider.kind 改回 mock。"
                % (pc["base_url_env"], pc["api_key_env"])
            )

    def complete(self, system: str, item: dict, version: str) -> dict:
        system = system.strip()
        payload = {
            "model": self.model,
            "temperature": self.temperature,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": item["question"]},
            ],
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.base_url + "/chat/completions",
            data=data,
            headers={"Content-Type": "application/json", "Authorization": "Bearer " + self.api_key},
        )
        started = time.time()
        with urllib.request.urlopen(req, timeout=90) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        elapsed = (time.time() - started) * 1000
        text = body["choices"][0]["message"]["content"]
        usage = body.get("usage") or {}
        return {
            "text": text,
            "hit": "real",
            "latency_ms": round(elapsed, 1),
            "tokens_in": usage.get("prompt_tokens", int(len(system) / 1.6)),
            "tokens_out": usage.get("completion_tokens", int(len(text) / 1.6)),
            "model": self.model,
        }


def build_provider(config: dict):
    kind = config["provider"]["kind"]
    if kind == "openai_compatible":
        return OpenAICompatProvider(config)
    return MockProvider(load_json("data/mock_behaviors.json"), config)
