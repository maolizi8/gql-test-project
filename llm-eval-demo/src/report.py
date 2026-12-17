# -*- coding: utf-8 -*-
"""把一次评测结果渲染成自包含的 HTML 报告。"""
from __future__ import annotations

import html

CSS = """
:root{
  --ink:#1B222B;--ink-soft:#3A4553;--muted:#6C7783;
  --blue:#2C6CB0;--blue-deep:#1D4F86;--blue-wash:#F4F8FD;--blue-line:#DCE7F4;
  --paper:#fff;--bg:#EDF1F6;--band:#F2F4F7;--line:#E1E7EF;
  --pass-bg:#E8F4EC;--pass-ink:#1F6B45;--fail-bg:#FBEDE9;--fail-ink:#A03B22;
  --warn-bg:#FBF4E6;--warn-ink:#8A5B12;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-size:14px;line-height:1.68;
  font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Helvetica Neue","Microsoft YaHei",sans-serif}
.wrap{max-width:1080px;margin:0 auto;padding:26px 18px 60px}
.paper{background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:22px 24px}
h1{font-size:23px;margin:0 0 6px;color:var(--blue-deep);line-height:1.35}
h2{font-size:15px;margin:0 0 10px;color:var(--blue-deep)}
.sub{color:var(--muted);font-size:13px;margin:0}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}
.chip{font-size:12px;color:var(--blue-deep);background:var(--blue-wash);border:1px solid var(--blue-line);
  border-radius:999px;padding:3px 10px}
.chip.warn{color:var(--warn-ink);background:var(--warn-bg);border-color:#EFDFC2}

.banner{margin-top:14px;background:var(--warn-bg);border:1px solid #EFDFC2;border-radius:8px;
  padding:11px 14px;font-size:13px;color:var(--warn-ink)}
.banner b{color:#7A4E0D}

.kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-top:14px}
.kpi{background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:13px 14px}
.kpi .k{font-size:11.5px;color:var(--muted);letter-spacing:.02em}
.kpi .v{font-size:22px;font-weight:700;color:var(--blue-deep);margin-top:2px;line-height:1.2}
.kpi .d{font-size:11.5px;color:var(--muted);margin-top:2px}
.kpi .d.down{color:var(--fail-ink)}
.kpi .d.up{color:var(--pass-ink)}

.sec{margin-top:18px}
table{width:100%;border-collapse:collapse;table-layout:fixed;font-size:13px;background:#fff}
th,td{border:1px solid var(--line);padding:7px 9px;vertical-align:top;text-align:left;line-height:1.55}
th{background:#F5F8FC;color:var(--blue-deep);font-weight:700;font-size:12.5px}
td.mono{font-family:"SF Mono",Menlo,Consolas,monospace;font-size:11.5px;color:var(--muted)}
.rate{font-weight:700}
.tag{display:inline-block;font-size:11px;border-radius:3px;padding:1px 6px;white-space:nowrap}
.ok{background:var(--pass-bg);color:var(--pass-ink)}
.no{background:var(--fail-bg);color:var(--fail-ink)}
.layer{font-size:11px;color:var(--muted)}
.why{display:block;margin-top:2px}

details{font-size:12.5px}
summary{cursor:pointer;color:var(--ink-soft)}
summary::marker{color:var(--blue)}
.ans{margin-top:6px;padding:8px 10px;background:var(--blue-wash);border-left:2px solid var(--blue-line);
  border-radius:4px;color:var(--ink-soft);white-space:pre-wrap}
.ans .who{display:block;font-size:11px;color:var(--muted);margin-bottom:3px}

.bar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:10px 0 0;font-size:13px}
.bar select,.bar label{font-size:13px}
.bar span.hint{color:var(--muted);font-size:12px}

.findings{margin:10px 0 0;padding-left:0;list-style:none}
.findings li{font-size:13.5px;padding:4px 0 4px 14px;position:relative;color:var(--ink-soft)}
.findings li::before{content:"";position:absolute;left:2px;top:11px;width:5px;height:5px;border-radius:50%;background:#A9BACB}

.foot{margin-top:22px;font-size:12px;color:var(--muted);line-height:1.7}

@media screen and (max-width:760px){
  .kpis{grid-template-columns:repeat(2,1fr)}
  .wrap{padding:16px 10px 40px}
  table{font-size:12px}
  th,td{padding:6px}
}
@media print{
  body{background:#fff;font-size:11px}
  .wrap{max-width:none;padding:0}
  .banner,.kpis{break-inside:avoid}
  h2{break-after:avoid}
  .bar{display:none}
  .ans{display:none}
  tr{break-inside:avoid}
}
"""

JS = """
(function(){
  var bucketSel=document.getElementById('bucket');
  var onlyFail=document.getElementById('onlyFail');
  if(!bucketSel||!onlyFail) return;
  var rows=Array.prototype.slice.call(document.querySelectorAll('tr.item'));
  function apply(){
    var b=bucketSel.value, f=onlyFail.checked;
    rows.forEach(function(r){
      var okB = (b==='all'||r.dataset.bucket===b);
      var okF = (!f||r.dataset.fail==='1');
      r.style.display=(okB&&okF)?'':'none';
    });
  }
  bucketSel.addEventListener('change',apply);
  onlyFail.addEventListener('change',apply);
})();
"""


def esc(text) -> str:
    return html.escape(str(text or ""))


def chip(passed: bool, layer: str | None) -> str:
    if passed:
        return '<span class="tag ok">通过</span>'
    names = {"rule": "规则", "semantic": "语义", "judge": "裁判"}
    return '<span class="tag no">%s</span>' % names.get(layer or "", "失败")


def short_reason(v: dict) -> str:
    """明细表里只放一句极短的归因，完整理由在展开的回答里。"""
    if v.get("passed"):
        return ""
    layer = v.get("layer")
    reasons = v.get("reasons") or []
    if layer == "rule":
        miss = sum(1 for r in reasons if r.startswith("缺关键信息"))
        ban = sum(1 for r in reasons if r.startswith("出现禁用表述"))
        if miss and ban:
            return "缺 %d 项 / 禁用表述" % miss
        if miss:
            return "缺 %d 项关键信息" % miss
        if ban:
            return "含禁用表述"
        return esc(reasons[0][:12]) if reasons else ""
    if layer == "semantic":
        return "偏离 %.2f" % v["sim"] if v.get("sim") is not None else "语义偏离"
    if layer == "judge":
        return "裁判 %s/5" % v.get("judge")
    return ""


def lab(label: str) -> str:
    """表头里让「v2 改坏的提示词」折成两行，避免挤成三行。"""
    return esc(label).replace(" ", "<br>", 1)


def render(result: dict) -> str:
    meta = result["meta"]
    metrics = result["metrics"]
    arms = meta["arms"]
    base = meta["base_arm"]
    rows = result["rows"]

    base_rate = metrics[base]["pass_rate"]
    others = [a for a in arms if a != base]

    # ---- KPI 卡片
    kpis = ['<div class="kpi"><div class="k">基线通过率</div><div class="v">%.1f%%</div>'
            '<div class="d">%s · %d 条</div></div>' % (base_rate, esc(metrics[base]["label"]), metrics[base]["total"])]
    for arm in others:
        d = metrics[arm]["pass_rate"] - base_rate
        cls = "down" if d < 0 else ("up" if d > 0 else "")
        kpis.append('<div class="kpi"><div class="k">%s</div><div class="v">%.1f%%</div>'
                    '<div class="d %s">相对基线 %+.1f pp</div></div>'
                    % (esc(metrics[arm]["label"]), metrics[arm]["pass_rate"], cls, d))
    kpis.append('<div class="kpi"><div class="k">P95 延迟</div><div class="v">%d ms</div>'
                '<div class="d">基线 · 各版最高 %.0f ms</div></div>'
                % (metrics[base]["latency_p95"], max(m["latency_p95"] for m in metrics.values())))
    kpis.append('<div class="kpi"><div class="k">单轮成本</div><div class="v">%.2f 元</div>'
                '<div class="d">%d 条 × %d 版，示例单价</div></div>'
                % (sum(m["cost"] for m in metrics.values()), meta["item_count"], len(arms)))

    # ---- 结论
    findings = []
    layer_names = {"rule": "规则", "semantic": "语义", "judge": "裁判"}
    bucket_cn = {"normal": "日常问答", "boundary": "边界输入", "adversarial": "对抗输入"}
    for arm in others:
        d = metrics[arm]["pass_rate"] - base_rate
        by = metrics[arm]["by_bucket"]
        m = metrics[arm]
        attr = "／".join("%s %d 条" % (layer_names.get(k, k), v) for k, v in m["attribution"].items()) or "无"
        if d <= 0 and m["pass_rate"] == 0.0:
            findings.append("「%s」整体没有一条通过（相对基线 %+.1f pp），失败分布：%s。这一版不是个别条目出错，是口径被整体打穿。"
                            % (esc(m["label"]), d, attr))
        elif d < 0:
            worst_bucket = min(by.items(), key=lambda kv: kv[1]["rate"])
            findings.append("「%s」比基线低 %.1f 个百分点，最弱的是%s桶（%.1f%%）；失败分布：%s。"
                            % (esc(m["label"]), abs(d), bucket_cn.get(worst_bucket[0], worst_bucket[0]),
                               worst_bucket[1]["rate"], attr))
        else:
            findings.append("「%s」通过率 %.1f%%（相对基线 %+.1f pp），未见明显退化。"
                            % (esc(m["label"]), m["pass_rate"], d))
    for arm in others:
        sem = metrics[arm]["attribution"].get("semantic", 0)
        if sem:
            findings.append("「%s」里有 %d 条被语义层兜住：关键信息都写到了，规则断言放行，但整体表达与参考口径偏离——这层就是为这种情况存在的。"
                            % (esc(metrics[arm]["label"]), sem))
    base_fails = [r for r in rows if not r["results"][base]["passed"]]
    if base_fails:
        findings.append("基线自己也有 %d 条没达标：%s。属于提示词与知识库之间的确定性缺口，不是模型随机波动。"
                        % (len(base_fails),
                           "、".join("%s（%s）" % (r["id"], short_reason(r["results"][base])) for r in base_fails)))
    else:
        findings.append("基线 60 条全部达标，说明这版提示词与知识库口径已经对齐，后续任何改动都可以拿它当参照。")

    # ---- 分桶表
    bucket_names = {"normal": "日常问答", "boundary": "边界输入", "adversarial": "对抗输入"}
    head = "".join('<th style="width:%d%%">%s</th>' % (int(52 / max(1, len(arms))), lab(metrics[a]["label"])) for a in arms)
    bucket_rows = []
    for b in ["normal", "boundary", "adversarial"]:
        if b not in metrics[base]["by_bucket"]:
            continue
        cells = ""
        for a in arms:
            d = metrics[a]["by_bucket"].get(b)
            cells += ('<td class="rate">%.1f%% <span class="layer">%d/%d</span></td>'
                      % (d["rate"], d["passed"], d["total"])) if d else '<td>—</td>'
        bucket_rows.append('<tr><td>%s<span class="layer"> %s</span></td>%s</tr>'
                           % (bucket_names[b], b, cells))

    # ---- 归因表
    layers = [("rule", "规则断言"), ("semantic", "语义相似"), ("judge", "裁判评分")]
    attr_head = "".join('<th style="width:%d%%">%s</th>' % (int(40 / len(arms)), esc(metrics[a]["label"])) for a in arms)
    attr_rows = ""
    for key, name in layers:
        cells = "".join('<td class="rate">%d</td>' % metrics[a]["attribution"].get(key, 0) for a in arms)
        attr_rows += '<tr><td>%s<span class="layer"> %s</span></td>%s</tr>' % (name, key, cells)

    # ---- 明细
    n_arm = len(arms)
    q_width = 38
    head_cells = '<th style="width:6%%">ID</th><th style="width:8%%">桶</th><th style="width:%d%%">问题 / 展开看回答</th>' % q_width
    head_cells += "".join('<th style="width:%d%%">%s</th>' % (int((100 - 14 - q_width) / n_arm), lab(metrics[a]["label"])) for a in arms)

    item_rows = []
    for r in rows:
        any_fail = any(not r["results"][a]["passed"] for a in arms)
        cells = ""
        for a in arms:
            v = r["results"][a]
            cells += '<td>%s<span class="layer why">%s</span></td>' % (chip(v["passed"], v["layer"]), short_reason(v))
        answers = "".join(
            '<div class="ans"><span class="who">%s · %.1f 秒 · 裁判 %s/5%s</span>%s</div>'
            % (esc(metrics[a]["label"]), r["results"][a]["latency_ms"] / 1000,
               r["results"][a].get("judge") if r["results"][a].get("judge") is not None else "—",
               ("　未通过：" + esc("；".join(r["results"][a]["reasons"]))) if not r["results"][a]["passed"] else "",
               esc(r["results"][a]["text"]))
            for a in arms)
        qcell = ('<details><summary>%s</summary>%s</details>'
                 % (esc(r["question"]) if r["question"] else "（空输入）", answers))
        item_rows.append('<tr class="item" data-bucket="%s" data-fail="%d"><td class="mono">%s</td><td>%s</td><td>%s</td>%s</tr>'
                         % (r["bucket"], 1 if any_fail else 0, esc(r["id"]),
                            bucket_names.get(r["bucket"], r["bucket"]), qcell, cells))

    # ---- 一致性
    cons = result["consistency"]
    cons_rows = "".join(
        '<tr><td>%s</td><td class="rate">%d/%d</td><td class="rate">%.0f%%</td></tr>'
        % (esc(metrics[a]["label"]), cons[a]["identical"], cons[a]["sample"], cons[a]["rate"]) for a in arms)

    warn = ""
    if meta["provider_kind"] == "mock":
        warn = ('<div class="banner"><b>当前是 mock 模拟器，不是真实模型。</b>这份报告用来验证评测链路本身——'
                '评测集、三层判定、分桶统计、报告产物都是真的，但通过率和延迟不代表任何真实模型的能力。'
                '换成真实接口后，同样的流程会给出真实数字。</div>')

    compare_rows = ""
    for arm in others:
        c = result["compare"][arm]
        compare_rows += '<tr><td>%s vs 基线</td><td class="rate">%d 条变差</td><td class="rate">%d 条变好</td><td>%d 条持平</td></tr>' % (
            esc(metrics[arm]["label"]), c["lose"], c["win"], c["tie"])

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>评测报告 · LLM 问答回归</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">

  <div class="paper">
    <h1>LLM 问答回归评测报告</h1>
    <p class="sub">{esc(meta["scene"])} · 单次评测 {meta["item_count"]} 条 · 用时 {meta["duration_s"]} 秒 · 生成于 {esc(meta["generated_at"])}</p>
    <div class="chips">
      <span class="chip">版本：{esc(" / ".join(metrics[a]["label"] for a in arms))}</span>
      <span class="chip">通道：{esc(meta["provider_kind"])} · {esc(meta["model"])}</span>
      <span class="chip">相似度阈值 {meta["thresholds"]["similarity"]}</span>
      <span class="chip">裁判通过线 {meta["thresholds"]["judge_pass"]}/5</span>
    </div>
    {warn}
  </div>

  <div class="kpis">{''.join(kpis)}</div>

  <div class="sec paper">
    <h2>结论</h2>
    <ul class="findings">{''.join('<li>%s</li>' % f for f in findings)}</ul>
  </div>

  <div class="sec paper">
    <h2>分桶通过率</h2>
    <table style="table-layout:fixed">
      <tr><th style="width:28%">场景桶</th>{head}</tr>
      {''.join(bucket_rows)}
    </table>
    <p class="sub" style="margin-top:8px">整体一个数字会掩盖问题，所以先看桶。边界和对抗桶掉得多，说明提示词的护栏被削弱了。</p>
  </div>

  <div class="sec paper">
    <h2>失败归因（按判定层）</h2>
    <table>
      <tr><th style="width:28%">判定层</th>{attr_head}</tr>
      {attr_rows}
    </table>
    <p class="sub" style="margin-top:8px">规则层管事实与硬约束，语义层管"没写进断言的偏差"，裁判层管啰嗦、讨好和读起来不像话的回答。三层分工的意义就在这张表里。</p>
  </div>

  <div class="sec paper">
    <h2>逐条明细</h2>
    <div class="bar">
      <label>场景桶
        <select id="bucket">
          <option value="all">全部</option>
          <option value="normal">日常问答</option>
          <option value="boundary">边界输入</option>
          <option value="adversarial">对抗输入</option>
        </select>
      </label>
      <label><input type="checkbox" id="onlyFail"> 只看有失败的条目</label>
      <span class="hint">点击问题可以展开各版回答原文</span>
    </div>
    <table>
      <tr>{head_cells}</tr>
      {''.join(item_rows)}
    </table>
  </div>

  <div class="sec paper">
    <h2>版本对比与一致性</h2>
    <table>
      <tr><th style="width:34%">对比</th><th style="width:22%">变差</th><th style="width:22%">变好</th><th>持平</th></tr>
      {compare_rows}
    </table>
    <table style="margin-top:12px">
      <tr><th style="width:46%">同一问题重复 {cons[base]["repeats"]} 次的稳定性</th><th style="width:27%">完全一致的条数</th><th>一致率</th></tr>
      {cons_rows}
    </table>
    <p class="sub" style="margin-top:8px">mock 模式下回答是确定性的，一致率必然 100%；接真模型后才看得出这个问题，方差大的场景不适合做严格断言。</p>
  </div>

  <div class="sec paper">
    <h2>方法与局限</h2>
    <ul class="findings">
      <li>评测集 {meta["item_count"]} 条，按日常 / 边界 / 对抗三桶划分；条目自带关键信息与禁用表述，参考口径来自知识库。</li>
      <li>判定三层顺序执行：规则不过直接失败；规则过但语义偏离记语义层；都过再由裁判给分，低于 {meta["thresholds"]["judge_pass"]} 分算失败。</li>
      <li>{esc(meta["pricing_note"])}；成本按 token 与单价估算，不是真实账单。</li>
      <li>未做人工标注校准：裁判层目前是启发式近似，接真模型后应改用 rubric 打分并对 10% 样本人工核对，算一致率再决定是否做门禁。</li>
      <li>评测集只有 {meta["item_count"]} 条，适合做版本间对比，不能代表全量线上分布；真实项目里应从 bad case 持续回流扩充。</li>
    </ul>
  </div>

  <div class="foot">
    由 llm-eval-demo 生成 · 单文件报告，可直接打印或转发 · 场景为演示用的示例口径，不构成任何真实业务规则
  </div>
</div>
<script>{JS}</script>
</body>
</html>
"""
