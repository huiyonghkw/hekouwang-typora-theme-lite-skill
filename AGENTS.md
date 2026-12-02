# AGENTS.md

> 面向首次接触本仓库的 AI 编码代理。所有命令默认在仓库根目录执行。项目文档与注释以中文为主；修改文档时沿用中文和现有术语。

## 项目概览

本仓库是 **hekouwang Typora 主题工程**，不是 Web 应用或后端服务。核心交付物是适用于中文长文读写的 Typora CSS 主题，以及让 Agent 能修改、验证和发布主题的 Skill 文档与脚本。

- 免费版 / Lite：`hekouwang-typora-theme-lite-skill`，MIT；免费 V2 包含 `Hekouwang` 与 `Hekouwang Dark` 两套主题。
- 专业版 / Pro：`hekouwang-typora-theme-skill`，专有许可；V1、V2 Pro、V3–V6 各含浅色和深色，共 12 份 CSS。免费 V2 与付费 V2 Pro 是不同主题。
- 本机根目录是 Lite 主仓，`edition/` 是独立本地仓中的 Pro 增量。公开 GitHub 仓库和 GitHub Pages 只发布 Lite；Pro 通过 SkillPay zip 交付。
- 根 `SKILL.md` 是 Lite Skill 入口，`_meta.json` 是 Lite 元数据；它们不是应用启动配置。
- `services/README.md` 明确记录本期没有按次服务或独立后端。

运行时没有本项目的服务器进程：Typora 直接加载 CSS 和相对路径字体。浏览器验收脚本只生成临时 HTML/PDF 探针；`docs/` 是静态 GitHub Pages 站点。

## 技术栈与配置事实

| 部分 | 实际技术 / 配置 |
|---|---|
| 主题生成 | Python 3，标准库 `string.Template`、JSON、正则；主实现为 `scripts/build.py` |
| 主题产物 | CSS；`theme/hekouwang.css` 与 `theme/hekouwang-dark.css` 是公开、入库的免费产物 |
| 配置真源 | `scripts/tokens.json`、`scripts/palettes.json`；Pro 另用 `edition/scripts/palettes.paid.json` |
| 测试 | 标准库 `unittest`，测试文件只有 `scripts/test_contrast_check.py` |
| 浏览器预检 | 本机 Chrome / Chromium，由 Python `subprocess` 启动 headless 浏览器 |
| 安装 | macOS Bash；Windows PowerShell |
| 官网 | 静态 HTML/CSS/原生 JavaScript；`docs/index.html` 通过 CDN 使用 Tailwind，没有前端构建步骤 |
| CI | GitHub Actions，`.github/workflows/ci.yml`，Ubuntu + Python 3.12 |
| 打包 | Bash、`rsync`、`zip`，Python `zipfile` 做包内容检查 |

仓库**没有** `pyproject.toml`、`package.json`、`Cargo.toml`、`requirements.txt`、`setup.py`、`tox.ini` 或 Makefile，也没有配置统一的 linter/formatter。不要凭空增加 `npm install`、虚拟环境或依赖安装步骤。

常规构建、对比度检查和单元测试只需要 Python 标准库。额外工具的适用范围：

- `scripts/sample_colors.py` 只有读取截图取色时需要 Pillow；`--solve-alpha` 不需要 Pillow。
- `verify_layout.py`、`verify_export_pdf.py`、`verify_render.py` 需要 Chrome/Chromium，可用 `--chrome` 指定路径。
- `verify_export_pdf.py` 还需要 Poppler 提供的 `pdftotext` 与 `pdfinfo`。
- `shoot_previews.sh` / `shoot_formats.sh` 是 macOS Typora 真机自动化，会控制并重启 Typora，不是普通 headless 测试。

## 目录与模块分工

| 路径 | 职责 |
|---|---|
| `scripts/build.py` | 大型 CSS 模板、token 合并、派生色/纸感、免费深色补充、构建断言；调用对比度审计后写 `theme/` |
| `scripts/tokens.json` | `_presets.work` 中的排版与布局指标，以及共享字体栈、透明度阶、圆角兜底；另有默认不构建的 `_presets.read` |
| `scripts/palettes.json` | 免费 V2 的浅色/深色配色、纸感、圆角和语法色 |
| `scripts/contrast_check.py` | 生成 CSS 的颜色解析、透明色合成与 WCAG 对比度审计；导入时不依赖 `build.py`，CLI 才反向导入构建器 |
| `scripts/test_contrast_check.py` | 7 个单元测试，覆盖颜色数学、解析器和真实免费构建产物 |
| `scripts/verify_layout.py` | 布局几何预检：7 档宽度、200% 缩放、文字间距覆盖、40rem 用户栏宽、代码/表格/图片/源码模式 |
| `scripts/verify_export_pdf.py` | A4/A5 的长代码完整性、长表按行分页、页边距及页眉页脚预检 |
| `scripts/verify_render.py` | 字体真实加载、fallback 基准、CSS 变量与 Windows 字体栈探针 |
| `scripts/sample_colors.py` | 从参照截图采样颜色、反解透明叠加色 |
| `scripts/sync_preview.py` | 将免费 CSS 与 Inter 字体同步到 `docs/live/theme/`；`--check` 是 CI 门禁 |
| `scripts/install.sh` / `install-windows.ps1` | 安装免费主题；检测到付费 CSS（含 SkillPay 解压树）时顺带装 V1–V6 |
| `scripts/unlock.sh` / `unlock-windows.ps1` | 从付费 zip 安装 V1–V6；开发树可同步回 `edition/`（macOS unlock） |
| `scripts/unlock.sh` | 校验并安装付费 zip；在开发树中还会把 Pro 文件同步回 `edition/` |
| `scripts/pack.sh` / `pack-skill-zip.sh` | Pro SkillPay 包与 Lite 包；验漏；写 `skillpay.md`；镜像 `dist/skillhub/` |
| `scripts/pack-opencoder-zip.py` | OpenCoder 净化 Lite（自 ClawHub zip；站外/购买引导清零） |
| `scripts/sync_dist_materials.py` | 渠道材料同步（由 pack 调用；也可单独跑） |
| `scripts/bump_version.py` | 同步并检查 Lite/Pro 版本点 |
| `scripts/shoot_*.sh` | 从 Typora 应用窗口重拍官网预览和格式截图 |
| `theme/` | 生成 CSS 与随包 Inter latin 字体；不要手改 CSS |
| `references/` | token 职责、Typora 选择器/陷阱、字体授权、新增变体与主题库发布流程 |
| `demo/` | Typora 人工验收样张、展示样张与字体诊断样张 |
| `docs/` | GitHub Pages 落地页、截图和 `live/` 真 CSS 体验页 |
| `edition/` | 被主仓 `.gitignore` 排除的本地 Pro 仓：付费色板、`craft_paid.py`、许可与元数据 |
| `roadmap/` | 被主仓忽略的本地规划仓，不属于运行时代码 |
| `materials/`、`dist/` | 本地运营物料与 zip 产物，均被主仓忽略，不进入公开 Git |

`docs/index.html`、`docs/site.css`、`docs/site.js` 是落地页；`docs/live/` 是直接加载生成 CSS 的静态体验页。免费 CSS 或随包字体变化后，必须同步后者。

## 生成与运行架构

构建数据流为：

```text
tokens.json 基座（字体 / alpha / shape）
  → palette 覆盖（color / paper / syntax / shape / dark）
  → _presets 中的 type / layout 阅读预设
  → build.py 派生可读文字色、透明边框、纸面与导出样式
  → 每套主题 × 每个启用 preset × 浅色/深色 CSS
  → 构建断言 + 对比度审计
```

`build.resolve_theme()` 是全仓库唯一的 token 合并实现。修改合并规则时，不要在测试或 `contrast_check.py` 中另写一份副本。

```bash
python3 scripts/build.py --tier free   # 只生成免费 V2：2 份 CSS；公开 CI 使用此命令
python3 scripts/build.py --tier paid   # 需要 edition/：生成付费 12 份 CSS
python3 scripts/build.py --tier all    # 免费 + 本机可用的付费主题
python3 scripts/build.py               # 默认 all；无付费色板时自动降级为 free
```

因此，公开 Lite clone 与本机完整开发树的默认构建范围不同。Pro 源位于 `edition/scripts/`；付费包解压后，构建器也支持从包内 `scripts/` 找到它们。Pro 的 `craft_paid.py` 在共享样式之后追加各套工艺。

Typora 的字体策略是：本机已有 Anthropic 字体时通过 `local()` 使用，随后回退到随包 Inter，最后回退系统字体。中文始终依赖系统中文字体，不打包 CJK 字库；Windows 使用 `body.os-windows` 下的独立字体栈。

## 开发约定与代码风格

### 先改真源，不要改生成物

| 改动 | 应修改的位置 |
|---|---|
| 字号、行高、段距、栏宽、断点、表格列档 | `scripts/tokens.json` → `_presets.work.type` / `.layout` |
| 免费版浅色配色 | `scripts/palettes.json` → `themes[].color` |
| 免费版深色配色 | `scripts/palettes.json` → `themes[].dark.color` / `.alpha` |
| 纸面、gutter、颗粒 | `scripts/palettes.json` → `themes[].paper` |
| 语法色、圆角 | `scripts/palettes.json` → `themes[].syntax` / `.shape` |
| 字体栈、共享透明度阶 | `scripts/tokens.json` → `font` / `alpha` |
| 共享 CSS 选择器或生成逻辑 | `scripts/build.py` |
| 付费色板与独立视觉工艺 | `edition/scripts/palettes.paid.json` / `craft_paid.py` |

不要把 `color`、`paper`、`dark`、`type` 或 `layout` 加回 `tokens.json` 顶层；`check_source_layout()` 会拒绝这些会被覆盖的死配置。新增免费变体时，在 `palettes.json` 的 `themes[]` 中增加条目；不要为每个变体复制阅读指标。

构建通过后还应检查产物确实包含新值，并用 `git diff -- theme/` 审查实际变化。仅重构生成逻辑时，已定稿产物应字节级不变；有意改变视觉时，则应提交相应的免费 CSS 和 `docs/live/theme/` 同步结果。

### CSS / Typora 约束

- 主题文件名使用小写和连字符，不用大写或空格。
- 除 `html` 根字号外，`font-size` 不用 `px`，使用 `rem`/`em`，否则 Typora 偏好设置中的字号调节会失效。
- 编辑区不使用 `!important`，优先覆盖 Typora 官方变量并依靠 `#write` 特异性；只有“导出 / 打印”段可为覆盖打印基础样式而使用。
- 纸面与窗口背景不要使用 `var(--bg-color)`：Typora 可能用上一个主题的缓存色覆盖它。使用构建出的实色。
- 不嵌套 `:has()`；目标 Chromium 会丢弃这类规则。改动后用浏览器探针确认规则确实生效。
- 纸感画在 `#write`，`content` 负责 gutter；导出时压平浮层、保持整页纸面色，长表按行分页。
- CodeMirror 编辑代码块使用 `.cm-s-inner`，源码模式使用 `.cm-s-typora-default`，二者都要覆盖。
- 遵循现有生成模板与注释风格；不要绕过构建器直接修补单个出货 CSS。

### Python / Shell / 文档

- 保持脚本的直接执行方式和现有标准库依赖；测试同时支持直接运行与 `python3 -m unittest`。
- 沿用文件内已有的命名、路径处理和错误报告方式。新增测试应使用 `unittest`，除非项目另行引入测试框架。
- 文档和面向用户的输出以中文为主；技术标识、命令和 CSS token 保持原文。
- 不新建已废止的 `plans/`、`public/` worktree 或旁路 Lite 工作树；目录真源见 `STRUCTURE.md`。

## 构建、测试与验收

### 常规自动检查

```bash
python3 scripts/build.py --tier free
python3 scripts/sync_preview.py --check
python3 scripts/test_contrast_check.py
python3 scripts/contrast_check.py --tier free --all
python3 scripts/bump_version.py --check       # 完整开发树；公开 Lite 无 edition/ 时不适用

git diff --quiet -- theme/                    # 构建产物与已提交产物一致
# 若同步了预览资源，也应检查：
git diff --quiet -- theme/ docs/live/theme/
```

`test_contrast_check.py` 当前有 7 个测试，也可运行：

```bash
python3 -m unittest scripts.test_contrast_check
```

`contrast_check.py` 默认只显示失败并返回非零状态；`--all` 显示所有检查，`--json` 输出机器可读报告。构建器本身已经会对每份生成 CSS 做对比度审计，独立命令用于查看详情。

### 浏览器与 PDF 预检

```bash
python3 scripts/verify_layout.py --all
python3 scripts/verify_export_pdf.py
python3 scripts/verify_export_pdf.py --css theme/hekouwang-dark.css
python3 scripts/verify_render.py --css theme/hekouwang.css \
  --fonts "Hekouwang Sans,Hekouwang Sans Fb" --vars bg-color,text-color
```

- `verify_layout.py --all` 检查 `theme/hekouwang*.css` 中当前存在的所有变体，因此本机有 Pro 产物时覆盖范围更大。
- `verify_export_pdf.py` 默认只测免费浅色；改动其他变体时用 `--css` 分别检查。
- `verify_render.py --windows` 可预检 Windows 字体栈，但不能替代 Windows 真机。
- 这些脚本提供早期回归信号；系统 Chrome 全绿不代表 Typora 内嵌 Chromium 中正确。

### Typora 真机验收

1. 构建后安装；只装免费档时使用 `./scripts/install.sh --free-only`，Windows 使用 `.\scripts\install-windows.ps1 -FreeOnly`。
2. **完全退出再重开 Typora**（macOS 用 Cmd+Q）。切换主题不会重新加载已修改的 CSS。
3. 打开 `demo/验收样张.md`，检查浅色/深色、侧栏展开/收起、窄窗/宽屏、正文、代码、各列数表格、图片、数学公式、Mermaid、Callout、源码模式和专注模式。
4. 检查 Typora 原生 PDF、HTML、图片导出；PDF 要覆盖多页长代码与长表。Windows 发布前需单独完成 Win10/Win11 真机回归。
5. 视觉改动需要更新预览时，用 `shoot_previews.sh` / `shoot_formats.sh` 拍 Typora 真机图，不要用 headless 截图冒充。

安装器会直接覆盖同名 CSS，不自动备份，并会移除旧 `hekouwang-claude*` 主题。若自行备份，备份必须放进主题目录的子目录，不能留在 themes 根目录。

## CI 与部署 / 发布

### CI 实际门禁

`.github/workflows/ci.yml` 在 `main` push、pull request 和手动触发时运行：

1. `python3 scripts/build.py --tier free`（含真源边界、CSS 断言和对比度审计）。
2. `python3 scripts/sync_preview.py --check`。
3. `python3 scripts/test_contrast_check.py`。
4. 检查公开树未出现 `scripts/craft_paid.py`、`scripts/palettes.paid.json`、`LICENSE-PRO.txt`。
5. `git diff --quiet -- theme/`，防止生成逻辑变化后漏提交免费产物。
6. 始终生成并上传 `contrast-report.json`；该报告步骤使用 `|| true`，不是额外失败门禁。

CI 没有运行浏览器布局/PDF 探针、版本一致性检查或 Typora 真机验收，不要在交付说明中把这些写成已由 CI 覆盖。

### 版本与发布流程

版本真源是完整开发树中的 `edition/VERSION`。使用脚本同步，不要只改一处：

```bash
python3 scripts/bump_version.py 2.0.5 --changelog   # 示例；CHANGELOG 空条目仍需补全
python3 scripts/bump_version.py --check
```

同步点为 `edition/VERSION`、根 `VERSION`、`SKILL.md` frontmatter、`_meta.json`、`edition/meta.paid.json`。公开 Lite 没有 `edition/` 时，版本 bump/check 工具不适用。

发布前按 `RELEASE.md` 执行并验收，再制作渠道包：

```bash
python3 scripts/build.py --tier free
python3 scripts/build.py --tier paid       # 仅完整开发树
python3 scripts/sync_preview.py
./scripts/pack-skill-zip.sh                # dist/clawhub/ + 镜像 dist/skillhub/ + skillhub.md
python3 scripts/pack-opencoder-zip.py --force   # dist/opencoder/*-opencoder.zip + 材料
./scripts/pack.sh                          # dist/skillpay/*-paid.zip + skillpay.md + 单包清理
```

- `origin` 是公开 Lite 仓库，日常公开内容只推 `origin`；`paid` 是可选的私有专业版备份远程。
- GitHub Pages 直接发布 `docs/`，没有单独的前端构建或自动部署脚本。
- **免费三渠**：ClawHub、SkillHub 社区（共用 Lite zip）、OpenCoder（净化变体，同号）。**按次不做**。Pro 走 SkillPay。
- SkillPay：先改 `listing-skillpay.md`，打包后核对当版 `dist/skillpay/skillpay.md`；上传后从该文件重贴。
- SkillHub 社区：上传 `dist/skillhub/`（与 clawhub 同哈希）；核对 `skillhub.md`；按次不做。
- OpenCoder：只上传 `dist/opencoder/` 净化包；状态以 `opencoder.md` 与平台回读为准，候选≠已上架。
- 渠道轴单包：`clawhub` / `skillhub` / `opencoder` / `skillpay` 四个目录均须有当前包与材料。
- 不要擅自执行 push、上传商品或发布平台包；这些是对外操作。

## 安全、授权与仓库边界

- **Pro 不得进入公开 Lite：** 不把 `edition/`、付费色板、付费工艺或付费 CSS 提交/推送到 `origin`，也不要给 `edition/`、`roadmap/` 添加公开远程。Pro 源若误落到 `scripts/craft_paid.py`、`scripts/palettes.paid.json` 或根 `LICENSE-PRO.txt`，`.gitignore` / Lite 验包 / CI 应拦住。
- **包内容不是简单全量复制：** 两个打包脚本使用白名单/排除规则并做泄漏检查。Lite 包会剔除 Pro、`materials/`、`roadmap/`、`dist/`、维护脚本，以及 SkillHub 拒收的无扩展名 `LICENSE`/`VERSION` 和字体二进制；不要误删这些渠道约束。
- **字体授权：** Anthropic Sans/Serif/Mono 是专有字体，不入库、不随包分发。`fonts-local/` 和通配 TTF 已被忽略；Inter 位于 `theme/hekouwang/fonts/`，按 SIL OFL 1.1 分发并保留 `OFL.txt`。
- `install.sh --use-local-anthropic` 仅把用户本机已有字体复制到其主题目录，默认关闭；不要用它向仓库或交付包补充专有字体。
- `.env`、`.env.*`、本机 Agent 目录与浏览器调试产物不得入库或打包。不要在文档中写入真实密钥、订单私密信息或本机私密路径。
- `unlock.sh` 不回连服务器、不使用解锁码；它检查 zip 完整性和付费标记后安装。只处理可信来源的付费包。
- 截图自动化会修改 Typora 偏好、退出并重启应用；运行前确认用户接受，不要在无人值守的普通测试中调用。

## 文档导航

- 使用与安装：`README.md`；详细产品/技术说明：`README.zh.md`
- Agent 工作入口与常见静默失败：`SKILL.md`
- Lite/Pro 目录及公开边界：`STRUCTURE.md`
- token 修改位置：`references/tokens.md`
- 新变体与工作流：`references/workflow.md`
- Typora 选择器、规范与七个陷阱：`references/typora-spec.md`
- 字体降级与授权：`references/fonts.md`
- 渠道、远程与发版：`RELEASE.md`
- 当版变化：`CHANGELOG.md`

完成主题改动时，至少保证：真源修改正确、相关构建通过、自动测试通过、生成物/在线预览同步、差异已审查；涉及用户可见排版或导出时，还必须明确报告 Typora 真机验收是否实际完成，不能用构建或 headless 全绿代替。
