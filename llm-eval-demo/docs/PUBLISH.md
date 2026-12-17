# 发布说明：双平台仓库与在线演示

这份文档把「本地跑通的 demo」变成「面试官能点开的作品」。Gitee 作为主仓（国内访问快，日常改动用它），GitHub 作为镜像（里程碑和大改时同步）。

## 0 发布前先替换三处占位

| 位置 | 现在写的是 | 换成 |
| --- | --- | --- |
| `index.html` 的「代码」区块 | `https://gitee.com/你的账号/llm-eval-demo` | 你的 Gitee 用户名 |
| `index.html` 同上 | `https://github.com/你的账号/llm-eval-demo` | 你的 GitHub 用户名 |
| `README.md` 顶部「仓库」一行 | 同上两处 | 同上 |

`LICENSE` 里写的是 `llm-eval-demo contributors`，想署自己名字就改成 `Copyright (c) 2026 <你的名字>`。

## 1 本地首次提交

```bash
cd llm-eval-demo
python3 run_eval.py          # 让 reports/report.html 是最近一次真实运行的结果
python3 gate.py              # 确认门禁通过
git init
git add -A
git commit -m "feat: LLM 问答回归评测平台 demo（60 条评测集 + 三层判定 + 报告 + 门禁）"
```

提交前扫一遍有没有不该出现的内部信息（这三个词应该是零命中）：

```bash
grep -rni "teambition\|钉钉\|1药网\|内部系统" --exclude-dir=.git . || echo "干净"
```

## 2 Gitee 建主仓

网页端新建仓库：仓库名 `llm-eval-demo`，**不要勾选「使用 Readme 初始化」**（要空仓，否则首次 push 会冲突）。

```bash
git remote add origin git@gitee.com:<你的Gitee用户名>/llm-eval-demo.git
git push -u origin main
```

推送前确认本机 Gitee 的 SSH key 已配置；用 HTTPS 的话把 `git@` 换成 `https://gitee.com/`。

## 3 GitHub 建镜像仓

网页端新建空仓库，名字同 `llm-eval-demo`，同样不要初始化。

日常只推 Gitee、里程碑推 GitHub 的写法（推荐）：

```bash
git remote add gh git@github.com:<你的GitHub用户名>/llm-eval-demo.git
git push gh main          # 只在里程碑或大改时执行
```

如果希望一条命令同时推两端，把两个 push 地址挂在 origin 上：

```bash
git remote set-url --add --push origin git@gitee.com:<你的Gitee用户名>/llm-eval-demo.git
git remote set-url --add --push origin git@github.com:<你的GitHub用户名>/llm-eval-demo.git
git push origin main      # Gitee 与 GitHub 一起更新
```

注意：配置了双 push 地址之后，`git push origin main` 会依次推两个远端，任意一个失败整条命令就是失败；想单独推某端时改用远端名（`git push gh main`）。

## 4 开在线演示（Pages）

仓库根目录的 `index.html` 就是演示首页：项目说明、三版数字、失败样例切换、两张报告截图、「打开完整评测报告」按钮（相对链接到 `reports/report.html`）。所以**部署目录选仓库根**即可，别只部署 `reports/`。

**Gitee Pages（优先）**

1. 仓库页 → 服务 → Gitee Pages；
2. 部署分支 `main`，部署目录留空（根目录）；
3. Gitee Pages 需要实名认证；免费版首次开通和每次更新有时要手动点「更新」，改完内容记得重新部署；
4. 地址形如 `https://<你的Gitee用户名>.gitee.io/llm-eval-demo/`。

如果当前账号开不了 Gitee Pages，别纠缠，走下面两条备选。

**GitHub Pages（备选）**

1. 仓库 → Settings → Pages → Source 选 `Deploy from a branch`；
2. 分支 `main`，目录 `/ (root)`，保存；
3. 一两分钟后地址是 `https://<你的GitHub用户名>.github.io/llm-eval-demo/`。

**完全不开 Pages** 也可以：把 `reports/report.html` 当附件发给对方。它单文件自包含，离线双击就能看，这在面试里反而省事。

## 5 发布后自检

- 打开 Pages 首页，确认两张截图没有裂图（相对路径 `docs/images/` 必须跟着仓库一起提交）；
- 点「打开完整评测报告」，确认跳到 `reports/report.html` 且内容是最新一次运行；
- 报告首页顶部的黄色提示条要保留——它是「当前是 mock 模拟器」的声明，别删；
- 仓库 About 里填一句话描述和 3 个 topics（`llm-eval`、`prompt-testing`、`qa`），GitHub 端便于被搜到；
- 简历、公众号文章里只放 Gitee 地址（国内打开快），GitHub 地址附在 README 里做备用。

## 6 日常更新流程

改了提示词或评测集之后，固定四步：

```bash
python3 run_eval.py      # 出新的 reports/report.html
python3 gate.py          # 门禁过不过
git add -A && git commit -m "eval: 调整退货口径，v1 通过率 xx%"
git push origin main     # 推 Gitee；里程碑时再 git push gh main
```

改完报告要重新部署 Pages（Gitee Pages 尤其要手动点更新），否则线上还是旧报告。

## 7 常见问题

- **Pages 打开是 404**：确认部署分支是 `main`、部署目录是根、根目录有 `index.html`（大小写敏感）。
- **首页样式在、但图片裂了**：图片没提交。检查 `git ls-files docs/images`，应该有两个 png。
- **报告点不开**：`reports/report.html` 被 `.gitignore` 排除了？只忽略 `reports/_*.html`，正常报告不该被忽略。
- **仓库体积大**：两张截图为 png，合计约 1 MB 以内可接受；要更小就转 webp 或压到 200 KB 以下再提交。
- **Gitee Pages 更新不生效**：免费版需要手动点「更新」，或等缓存刷新，几十秒到几分钟。
- **提交里混进了 `.env` 或 key**：立刻从提交中移除并作废该 key（`git rm --cached`），不要只删文件。
