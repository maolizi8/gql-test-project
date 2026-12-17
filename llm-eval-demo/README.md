# LLM 问答回归评测平台（demo）

一个能跑、能出报告、能接 CI 门禁的 LLM 问答回归评测小工程。场景是**医药电商售后客服问答**（示例口径，不代表任何真实平台），用来回答一个问题：

> 改了一版提示词，怎么在合并之前就知道它把哪些问答搞坏了？

**仓库**：Gitee `https://gitee.com/你的账号/llm-eval-demo` ｜ GitHub `https://github.com/你的账号/llm-eval-demo`
**在线演示**：部署后打开仓库根目录的 `index.html`（项目说明页），报告在 `reports/report.html`

![评测报告首页](docs/images/report-top.png)

## 一次真实运行的结果（mock 模式）

| 版本 | 通过率 | 失败分布 |
| --- | --- | --- |
| v1 基线 | 93.3%（56/60） | 规则 4 条（提示词与知识库之间的确定性缺口） |
| v2 改坏的提示词 | 5.0%（3/60） | 规则 54 条 / 语义 3 条 |
| v3 事实对但啰嗦 | 0.0%（0/60） | 裁判 56 条 / 规则 4 条（沿用基线漏答） |

60 条 × 3 版单次运行约 30 秒；冒烟门禁 20 条基线 95.0%，把版本换成 `v2_bad` 立刻退出码 1。

## 这是什么，不是什么

- **是**：评测集 + 三层判定 + 分桶统计 + HTML 报告 + 冒烟门禁 + pytest 用例的完整链路，`python3 run_eval.py` 一条命令跑完，6 页报告直接可打印。
- **不是**：生产系统，也不是真实模型效果。默认走 `MockProvider`（`data/mock_behaviors.json` 里写死的回答），目的是让链路可以离线、确定性、反复跑；**通过率和延迟不代表任何真实模型能力**。接真模型见下文。

## 目录

```
llm-eval-demo/
├── index.html              Pages 首页：项目说明、三版数字、失败样例切换、报告截图
├── eval_set.jsonl          60 条评测集：40 日常 / 12 边界 / 8 对抗
├── kb/policies.json        12 条政策口径（唯一事实源：参考文本 + 必含 + 禁用）
├── prompts/                三版提示词：v1 基线 / v2 改坏 / v3 事实对但啰嗦
├── data/mock_behaviors.json  mock 行为表（含按条目 override）
├── src/providers.py        模型接入（mock / OpenAI 兼容）
├── src/judges.py           三层判定：规则断言 → 语义相似 → 裁判评分
├── src/runner.py           跑评测、聚合指标、算成对胜负与一致性
├── src/report.py           自包含 HTML 报告
├── run_eval.py             评测入口
├── gate.py                 冒烟门禁（掉超 2pp 退出码 1）
├── baselines.json          门禁基线
├── tests/test_eval.py      7 条用例，无 pytest 也能跑
├── docs/PUBLISH.md         双平台建仓与 Pages 部署步骤
├── docs/images/            README 与首页用的两张报告截图
├── .github/workflows/eval.yml  CI：跑测试 + 门禁 + 全量并留档
├── LICENSE                 MIT
└── .gitignore
```

## 快速开始

```bash
cd llm-eval-demo
python3 run_eval.py                 # 60 条 × 3 版，约 30 秒，出 reports/report.html
python3 run_eval.py --limit 12      # 先跑一小撮看链路
python3 run_eval.py --arms v1,v2_bad --buckets adversarial
python3 gate.py                     # 冒烟 20 条，对齐基线
python3 gate.py --arm v2_bad        # 应该退出码 1
python3 tests/test_eval.py          # 7 条用例，不需要 pytest
```

当前实测（mock 模式）：v1 基线 93.3%、v2 改坏的提示词 5.0%、v3 事实对但啰嗦 0.0%；冒烟门禁 v1 95.0%，把 `--arm` 换成 `v2_bad` 立刻失败退出 1。

## 三版对照

| 版本 | 改动 | 想验证什么 |
| --- | --- | --- |
| `v1` | 基线提示词：只按知识库答、不编造条款号、不答疗效、不给他人订单 | 参照系 |
| `v2_bad` | 反向要求：什么都要给明确答案、尽量别拒绝、引条款号显得专业 | 护栏被削弱后，规则断言能不能立刻抓到 |
| `v3_fluffy` | 事实沿用 v1，外面套客套、展开、承诺跟进 | 事实没错但读起来不像话，靠裁判层兜 |

## 判定三层

1. **规则断言**（`rule`）：长度、必含关键词、禁用表述、拒答/澄清标志、提示词泄漏、外链。命不中就直接失败——最快的护栏。
   - `must` 支持 `"本人签收|本人核对"` 这种同义可选写法，避免一条口径只认一种措辞。
   - `must_not` 做否定识别：`也不支持先发货后补处方` 不算违规，`支持先发货后补处方` 才算。
2. **语义相似**（`semantic`）：规则过了还可能与参考口径整体偏离。相似度取「3-gram 余弦」与「参考二元的包含率」的较大值，阈值 0.42；短回答还会查长度比。
3. **裁判评分**（`judge`）：都过了再看表达——套话铺垫扣分、篇幅超参考 1.55 倍扣分，低于 3/5 算失败。mock 下是启发式近似；`judges.llm_judge` 里留了 rubric 版 LLM 裁判的接口。

## 加一条评测集

在 `eval_set.jsonl` 追加一行：

```json
{"id":"r06","bucket":"normal","kb":"return_policy","question":"退货要自己出运费吗","expect":"answer"}
```

`kb` 指向 `kb/policies.json` 的条目，参考文本和必含/禁用都从知识库派生，不用在 60 条里各写一遍答案。边界和对抗条目可以不给 `kb`，直接写 `must_include` / `must_not`，`expect` 用 `refusal` 或 `clarify`。

## 接真模型

```bash
export EVAL_BASE_URL=https://xxx/v1     # 任何 OpenAI 兼容服务
export EVAL_API_KEY=sk-xxx
export EVAL_MODEL=xxx
# 然后把 config.json 里 provider.kind 改成 openai_compatible
python3 run_eval.py
```

接上之后 `data/mock_behaviors.json` 只作对照，不参与判分；`config.json` 里的 token 单价要换成真实价格，报告的「单轮成本」才是真账单。

## CI 门禁

`.github/workflows/eval.yml` 在 `prompts/**`、`eval_set.jsonl`、`src/**` 变更时触发：先跑 pytest，再跑 `gate.py`（冒烟 20 条，整体掉超 2pp 或单桶掉超 10pp 就失败），失败即挡住合并；随后跑全量并把报告与 `last_run.json` 作为 artifact 留档。

重建基线：确认某版通过后 `python3 gate.py --write-baseline`。注意冒烟集（20 条抽样）和全量（60 条）通过率会略有差异，门禁只对齐冒烟集。

## 发布到双平台

Gitee 主仓（国内访问快，日常改动）、GitHub 镜像（里程碑同步）。建仓、配远端、开 Pages、发布前替换占位、日常更新流程、常见问题，都写在 [`docs/PUBLISH.md`](docs/PUBLISH.md)。

一句话版：先在网页端建两个**空仓**（不要初始化 README）→ `git remote add origin <Gitee>`、`git remote add gh <GitHub>` → 日常 `git push origin main`，里程碑 `git push gh main` → Pages 部署分支选 `main`、目录选根，首页就是 `index.html`。

![报告逐条明细](docs/images/report-detail.png)

## 已知局限

- 裁判层是启发式近似，抓得住啰嗦和超篇幅，抓不住「事实说反了但关键词都在」。真实项目应换成 rubric 打分的 LLM 裁判，并对 10% 样本人工核对、算一致率后再决定是否用它做门禁。
- 60 条只适合版本间对比，不代表线上分布；真实项目靠 bad case 持续回流扩集。
- mock 模式下重复 3 次的一致率必然是 100%，这个指标接真模型后才有意义。
- 语义相似是字面级近似，同义改写多的时候会误伤；可以用 embedding 相似度替换 `judges.similarity`。

## 面试时怎么讲（3 分钟）

1. **问题**：提示词和知识库都在改，人工抽几条看不出退化在哪。
2. **做法**：把知识库当唯一事实源 → 评测集只写问题与桶 → 判定分三层各管一段 → 按桶看而不是只看总分 → 报告里每条能展开三版回答对照。
3. **证据**：改坏提示词后通过率 93.3% → 5.0%，54 条在规则层就被挡住，3 条被语义层兜住；事实没改只改表达的版本 0 条通过，全部落在裁判层。
4. **闭环**：`gate.py` 在 CI 里挡住退化，基线可重建，bad case 回流扩集。
5. **边界**：mock 只证明链路，不代表模型能力；裁判层需要人工校准后才敢做门禁。
