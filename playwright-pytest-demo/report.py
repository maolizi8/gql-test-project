# -*- coding: utf-8 -*-
"""把一次 pytest 运行结果渲染成自包含的 HTML 报告。"""
from __future__ import annotations

import html
import re
from datetime import datetime

STATUS_META = {
    "passed": {"label": "通过", "cls": "ok"},
    "failed": {"label": "失败", "cls": "no"},
    "xfailed": {"label": "预期失败", "cls": "warn"},
    "xpassed": {"label": "意外通过", "cls": "warn"},
    "skipped": {"label": "跳过", "cls": "skip"},
}

CSS = """
:root{
  --ink:#1B222B;--ink-soft:#3A4553;--muted:#6C7783;
  --blue:#2C6CB0;--blue-deep:#1D4F86;--blue-wash:#F4F8FD;--blue-line:#DCE7F4;
  --paper:#fff;--bg:#EDF1F6;--line:#E1E7EF;
  --pass-bg:#E8F4EC;--pass-ink:#1F6B45;--fail-bg:#FBEDE9;--fail-ink:#A03B22;
  --warn-bg:#FBF4E6;--warn-ink:#8A5B12;--skip-bg:#F0F2F5;--skip-ink:#5A6470;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-size:14px;line-height:1.68;
  font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Helvetica Neue","Microsoft YaHei",sans-serif}
.wrap{max-width:1080px;margin:0 auto;padding:26px 18px 60px}
.paper{background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:22px 24px}
h1{font-size:23px;margin:0 0 6px;color:var(--blue-deep);line-height:1.35}
.sub{color:var(--muted);font-size:13px;margin:0}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}
.chip{font-size:12px;color:var(--blue-deep);background:var(--blue-wash);border:1px solid var(--blue-line);
  border-radius:999px;padding:3px 10px}

.kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-top:14px}
.kpi{background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:13px 14px}
.kpi .k{font-size:11.5px;color:var(--muted)}
.kpi .v{font-size:22px;font-weight:700;color:var(--blue-deep);margin-top:2px;line-height:1.2}

.banner{margin-top:14px;border-radius:8px;padding:11px 14px;font-size:13px}
.banner.fail{background:var(--fail-bg);color:var(--fail-ink);border:1px solid #F0C6BC}
.banner.warn{background:var(--warn-bg);color:var(--warn-ink);border:1px solid #EFDFC2}

.sec{margin-top:18px}
table{width:100%;border-collapse:collapse;table-layout:fixed;font-size:13px;background:#fff}
th,td{border:1px solid var(--line);padding:7px 9px;vertical-align:top;text-align:left;line-height:1.55;overflow-wrap:anywhere;word-break:break-word}
th{background:#F5F8FC;color:var(--blue-deep);font-weight:700;font-size:12.5px}
td.mono{font-family:"SF Mono",Menlo,Consolas,monospace;font-size:11.5px;color:var(--muted)}
.tag{display:inline-block;font-size:11px;border-radius:3px;padding:1px 6px;white-space:nowrap}
.ok{background:var(--pass-bg);color:var(--pass-ink)}
.no{background:var(--fail-bg);color:var(--fail-ink)}
.warn{background:var(--warn-bg);color:var(--warn-ink)}
.skip{background:var(--skip-bg);color:var(--skip-ink)}
.mark{display:inline-block;font-size:11px;color:var(--ink-soft);background:#F2F4F7;border-radius:3px;padding:1px 6px;margin-right:4px}
.summary{color:var(--ink-soft);white-space:pre-wrap;font-size:12px}
.empty{color:var(--muted)}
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
  .kpi,.banner{break-inside:avoid}
  tr{break-inside:avoid}
}
"""


def esc(text: str | None) -> str:
    return html.escape("" if text is None else str(text))


def excerpt(longrepr: str | None, lines: int = 6) -> str:
    """从 pytest 失败摘要里挑断言关键行，过滤源码片段、定位器 HTML、Aria 快照等噪声。"""
    if not longrepr:
        return ""
    skip_keywords = (
        "Call log", "Aria snapshot", "locator resolved", "waiting for",
        "ant-tag", "css-var", "anticon", "× locator",
    )
    keep_keywords = ("AssertionError", "Actual", "Expected", "Error", "assert")
    kept: list[str] = []
    for raw in longrepr.splitlines():
        ln = raw[2:] if raw.startswith("E ") else raw
        s = ln.strip()
        if not s or s.startswith("-"):
            continue
        if any(keyword in s for keyword in skip_keywords):
            continue
        if any(keyword in s for keyword in keep_keywords) or re.search(r"\.py:\d+", s):
            kept.append(ln)
    return "\n".join(kept[-lines:])


def render(records: list[dict], meta: dict) -> str:
    total = len(records)
    counts = {key: sum(1 for r in records if r["status"] == key) for key in STATUS_META}
    total_duration = sum(r["duration"] for r in records)

    kpis = [
        ("用例总数", str(total)),
        ("通过", str(counts["passed"])),
        ("失败", str(counts["failed"])),
        ("预期失败", str(counts["xfailed"])),
        ("跳过", str(counts["skipped"] + counts["xpassed"])),
    ]
    kpi_html = "".join(
        f'<div class="kpi"><div class="k">{esc(k)}</div><div class="v">{esc(v)}</div></div>'
        for k, v in kpis
    )

    banners = []
    if counts["failed"]:
        banners.append(
            f'<div class="banner fail">有 {counts["failed"]} 条用例未通过，请先查看失败摘要与 test-results 下的现场留档。</div>'
        )
    if counts["xfailed"]:
        banners.append(
            '<div class="banner warn">预期失败（xfail）用例对应靶场已知缺陷，按设计标记；靶场修复后去掉对应标记即可转为正常断言。</div>'
        )

    rows = []
    for r in records:
        meta_s = STATUS_META[r["status"]]
        marks = "".join(f'<span class="mark">{esc(m)}</span>' for m in r["markers"])
        summary = esc(r["summary"]) or '<span class="empty">—</span>'
        rows.append(
            "<tr>"
            f'<td>{esc(r["name"])}</td>'
            f'<td class="mono">{esc(r["file"])}</td>'
            f'<td><span class="tag {meta_s["cls"]}">{meta_s["label"]}</span></td>'
            f'<td>{marks}</td>'
            f'<td class="mono">{r["duration"]:.2f}s</td>'
            f'<td class="summary">{summary}</td>'
            "</tr>"
        )
    rows_html = "\n".join(rows) or '<tr><td colspan="6" class="empty">没有用例记录</td></tr>'

    generated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Playwright 自动化测试报告</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <div class="paper">
    <h1>Playwright 自动化测试报告</h1>
    <p class="sub">靶场地址：{esc(meta["base_url"])}</p>
    <div class="chips">
      <span class="chip">生成时间：{generated}</span>
      <span class="chip">总耗时：{total_duration:.2f}s</span>
      <span class="chip">退出码：{esc(meta["exit_status"])}</span>
    </div>
    <div class="kpis">{kpi_html}</div>
    {''.join(banners)}
    <div class="sec">
      <table>
        <thead>
          <tr>
            <th style="width:26%">用例</th>
            <th style="width:18%">文件</th>
            <th style="width:10%">状态</th>
            <th style="width:14%">标记</th>
            <th style="width:9%">耗时</th>
            <th style="width:23%">摘要</th>
          </tr>
        </thead>
        <tbody>{rows_html}</tbody>
      </table>
    </div>
    <p class="foot">
      失败现场（trace、截图）保留在 <code>test-results/</code> 目录；用 <code>playwright show-trace test-results/&lt;用例&gt;/trace.zip</code> 打开。
      报告由 <code>report.py</code> 在 pytest 收尾阶段自动生成，内容随每次运行重写。
    </p>
  </div>
</div>
</body>
</html>"""
