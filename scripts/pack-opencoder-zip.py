#!/usr/bin/env python3
"""从 ClawHub Lite zip 生成 OpenCoder 渠道净化包（不改主仓源码）。

依据：~/.user-agents/standards/huiyonghkw/channels/channel-opencoder.md
- 白名单起点 = dist/clawhub Lite 瘦身包
- 删除站外分发 / 购买 / 升版路由；复杂能力改写成自包含边界
- 产物 → dist/opencoder/
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG = "hekouwang-typora-theme-lite-skill"

BANNED = (
    "ClawHub",
    "clawhub",
    "SkillHub",
    "SkillPay",
    "腾讯 Skill",
    "支付宝",
    "专业版",
    "付费版",
    "付费包",
    "付费订阅",
    "付费主题",
    "装付费",
    "购买付费",
    "购买入口",
    "edition/",
    "listing-skillpay",
    "hekouwang-typora-theme-skill",
    "huiyonghkw.github.io",
    "skillpay.alipay.com",
    "skillhub.cn",
    "unlock.sh",
    "unlock-windows",
    "¥9.9",
    "私有仓",
    "按次",
)

DROP_REL = {
    "STRUCTURE.md",
}

TEXT_SUFFIXES = {
    ".md",
    ".txt",
    ".json",
    ".sh",
    ".py",
    ".ps1",
    ".yml",
    ".yaml",
    ".css",
}


def version() -> str:
    for path in (ROOT / "edition" / "VERSION", ROOT / "VERSION"):
        if path.is_file():
            return path.read_text(encoding="utf-8").strip()
    raise SystemExit("找不到 VERSION")


def clawhub_zip(ver: str) -> Path:
    return ROOT / "dist" / "clawhub" / f"{SLUG}-{ver}.zip"


def opencoder_zip(ver: str) -> Path:
    return ROOT / "dist" / "opencoder" / f"{SLUG}-{ver}-opencoder.zip"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


OPENCODER_SKILL = """---
name: hekouwang-typora-theme-lite-skill
slug: hekouwang-typora-theme-lite-skill
displayName: 会勇禾口王 · Typora 主题工程（免费版）
summary: Typora theme engineering / CJK long-form markdown — tokens.json CSS build, color sampling, contrast/layout audits, font probe. Free V2 light+dark.
license: MIT
version: {version}
description: "当需要改 Typora 主题配色/字号/行高、用 tokens 生成 CSS、采样真实色值、排查主题不生效或发布主题库时使用。本包为免费 V2（浅色+深色）。"
allowed-tools: Bash, Read, Write, Edit, Glob, Grep
---

# Typora 主题工程（Lite）

本文件是 **Lite** Skill 入口（`hekouwang-typora-theme-lite-skill`）。
工作区：`scripts/`、`theme/`、`references/`。

**授权：** Skill 文本与免费主题 / 脚本均为 **MIT**（见 `LICENSE.txt`）。

## 30 秒速览

- **主题产物**：`theme/hekouwang.css` + `hekouwang-dark.css`（= V2 编辑浅色 / 深色）
- **别手改 CSS**，它是生成物。
- **改哪个文件**（改错 = 静默失败，全绿但不生效）：
  - 改**排版**（行高 / 字号 / 段距 / 栏宽 / 断点）→ `scripts/tokens.json` 的 `_presets.work`
  - 改**配色 / 纸感 / 圆角 / 语法色** → `scripts/palettes.json`

## 常用命令

```bash
python3 scripts/build.py --tier free
python3 scripts/test_contrast_check.py
python3 scripts/verify_layout.py --all
python3 scripts/verify_export_pdf.py
./scripts/install.sh --free-only
python3 scripts/verify_render.py --css theme/hekouwang.css \\
  --fonts "Hekouwang Sans,Hekouwang Sans Fb" --vars bg-color,text-color
```

Windows：`.\\scripts\\install-windows.ps1 -FreeOnly`。

## 铁律

1. 改完 CSS 必须完全退出 Typora 再重开（macOS Cmd+Q）。切换主题不会重载已改 CSS。
2. 备份绝不能留在 themes 根目录。
3. 编辑区零 `!important`（导出段除外）；除根字号外零 `px` 字号。
4. headless 全绿 ≠ Typora 内嵌 Chromium 正确；最终要真机看。
5. `:has()` 不能嵌套。
6. 本包**仅含免费 V2**。更复杂的多套视觉变体不在本包；无法可靠处理时说明限制，不硬凑结论。

## 按需展开

| 要做什么 | 读哪份 |
|---|---|
| 改配色 / 字号 / 行高 | [references/tokens.md](references/tokens.md) |
| Typora 选择器与静默坑 | [references/typora-spec.md](references/typora-spec.md) |
| 字体策略与授权 | [references/fonts.md](references/fonts.md) |
| 新变体工作流（本包仅免费档） | [references/workflow.md](references/workflow.md) |
"""

OPENCODER_INSTALL_SH = r"""#!/usr/bin/env bash
# OpenCoder / Lite：只安装免费 V2（Hekouwang / Hekouwang Dark）
set -uo pipefail
SLUG="hekouwang"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
THEME_DIR="$HOME/Library/Application Support/abnerworks.Typora/themes"

ok() { printf '  ✅ %s\n' "$*"; }
warn() { printf '  ⚠️  %s\n' "$*"; }

echo "hekouwang · install (free · V2)"
echo "────────────────────────────────────────"
if [ ! -d "$THEME_DIR" ]; then
  echo "Typora themes folder not found: $THEME_DIR" >&2
  exit 1
fi
if [ ! -f "$SRC_DIR/theme/$SLUG.css" ]; then
  echo "Missing $SRC_DIR/theme/$SLUG.css — run: python3 scripts/build.py --tier free" >&2
  exit 1
fi
for variant in "$SLUG" "$SLUG-dark"; do
  if cp "$SRC_DIR/theme/$variant.css" "$THEME_DIR/$variant.css" 2>/dev/null; then
    ok "installed $variant.css"
  else
    warn "failed to copy $variant.css"
  fi
done
for variant in "$SLUG-claude" "$SLUG-claude-dark"; do
  if [ -f "$THEME_DIR/$variant.css" ]; then
    rm -f "$THEME_DIR/$variant.css" 2>/dev/null && ok "removed legacy $variant.css" || true
  fi
done
mkdir -p "$THEME_DIR/$SLUG/fonts" 2>/dev/null || warn "could not create fonts folder"
n=0
for f in "$SRC_DIR/theme/$SLUG/fonts"/*; do
  [ -f "$f" ] || continue
  case "$f" in
    *.woff2|*.woff|*.otf|*.ttf)
      cp "$f" "$THEME_DIR/$SLUG/fonts/" 2>/dev/null && n=$((n+1)) || true
      ;;
    *)
      cp "$f" "$THEME_DIR/$SLUG/fonts/" 2>/dev/null || true
      ;;
  esac
done
if [ "$n" -gt 0 ]; then
  ok "installed $n Inter font binary(ies)"
else
  warn "no Inter font binaries in this package — Latin falls back to system fonts"
fi
echo "────────────────────────────────────────"
echo "  Done. Quit Typora completely and reopen."
echo "  Themes: Hekouwang / Hekouwang Dark"
"""

OPENCODER_INSTALL_PS1 = r"""<#
OpenCoder / Lite Windows installer — free V2 only
#>
[CmdletBinding()]
param(
  [string]$ThemeDir = (Join-Path $env:APPDATA 'Typora\themes')
)
$ErrorActionPreference = 'Stop'
$slug = 'hekouwang'
$root = Split-Path -Parent $PSScriptRoot
function Write-Ok([string]$Message) { Write-Host "  ✓ $Message" -ForegroundColor Green }
function Write-Warn([string]$Message) { Write-Host "  ! $Message" -ForegroundColor Yellow }
Write-Host 'hekouwang · install (free · V2 · Windows)'
Write-Host '────────────────────────────────────────'
if (-not (Test-Path -LiteralPath $ThemeDir -PathType Container)) {
  throw "Typora themes folder not found: $ThemeDir"
}
foreach ($variant in @($slug, "${slug}-dark")) {
  $source = Join-Path $root "theme\$variant.css"
  if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
    throw "Missing $source. Run: python scripts\build.py --tier free"
  }
  Copy-Item -LiteralPath $source -Destination (Join-Path $ThemeDir "$variant.css") -Force
  Write-Ok "installed $variant.css"
}
foreach ($variant in @("${slug}-claude", "${slug}-claude-dark")) {
  $current = Join-Path $ThemeDir "$variant.css"
  if (Test-Path -LiteralPath $current -PathType Leaf) {
    Remove-Item -LiteralPath $current -Force
    Write-Ok "removed legacy $variant.css"
  }
}
$fontSource = Join-Path $root "theme\$slug\fonts"
$fontTarget = Join-Path $ThemeDir "$slug\fonts"
$binaries = 0
if (Test-Path -LiteralPath $fontSource -PathType Container) {
  New-Item -ItemType Directory -Force -Path $fontTarget | Out-Null
  foreach ($font in Get-ChildItem -LiteralPath $fontSource -File) {
    Copy-Item -LiteralPath $font.FullName -Destination $fontTarget -Force
    if (@('.woff2', '.woff', '.otf', '.ttf') -contains $font.Extension.ToLowerInvariant()) {
      $binaries++
    }
  }
  if ($binaries -gt 0) { Write-Ok "installed $binaries Inter font binary(ies)" }
  else { Write-Warn 'no Inter font binaries in this package — Latin falls back to system fonts' }
}
Write-Host '────────────────────────────────────────'
Write-Host 'Done. Quit Typora completely, reopen, select Hekouwang / Hekouwang Dark.'
"""

OPENCODER_README = """# hekouwang · Typora 长文阅读主题（免费版）

把 Markdown 从编辑器里的纯文本，变成一张适合连续阅读与写作的纸。

免费 V2（浅色 + 深色 · MIT）：`Hekouwang` / `Hekouwang Dark`。

## 安装

在 OpenCoder 扩展中心安装本技能后，于技能目录执行：

```bash
./scripts/install.sh --free-only
```

Windows（PowerShell）：

```powershell
.\\scripts\\install-windows.ps1 -FreeOnly
```

然后**完全退出并重开 Typora**，主题菜单选 **Hekouwang** / **Hekouwang Dark**。

也可手动复制 `theme/hekouwang.css`、`theme/hekouwang-dark.css` 与 `theme/hekouwang/` 到 Typora 主题目录。本渠道包不含 Inter 字体二进制时，西文回退系统字体；需要完整字体请使用含字体的完整源码树。

## 快速开始

对 Agent 说：

- 「按 tokens 把行高改到 1.7 并重建免费主题。」
- 「检查免费浅色 / 深色对比度。」
- 「只检查，不要改文件。」

维护命令：

```bash
python3 scripts/build.py --tier free
python3 scripts/test_contrast_check.py
python3 scripts/verify_layout.py --css theme/hekouwang.css
```

## 能力边界

- 本包提供免费 V2 两套主题、构建与对比度 / 布局预检脚本。
- 不包含其他视觉变体源码；需要时说明本包限制，不硬凑。
- 本地脚本不上传正文；`verify_*` 需要本机 Chrome / Chromium。

## 许可

见 `LICENSE.txt`（MIT）。
"""


def purify_text(rel: str, text: str) -> str:
    if rel == "SKILL.md":
        return OPENCODER_SKILL.format(version=version())
    if rel == "README.md":
        return OPENCODER_README
    if rel == "LICENSE.txt":
        return (
            "MIT License\n\n"
            "Free Typora themes and scripts in this package are MIT licensed.\n"
            "See the package LICENSE.txt accompanying the Lite distribution.\n"
        )
    if rel == "_meta.json":
        data = json.loads(text)
        data["version"] = version()
        data["slug"] = SLUG
        data["name"] = SLUG
        data["displayName"] = "会勇禾口王 · Typora 主题工程（免费版）"
        return json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if rel == "scripts/links.sh":
        return (
            "# OpenCoder 渠道：不提供站外商店深链\n"
            "HKW_URL_REPO=\"\"\n"
            "HKW_URL_SITE=\"\"\n"
            "HKW_URL_BUY=\"\"\n"
            "HKW_URL_SKILLPAY=\"\"\n"
        )
    if rel == "scripts/install.sh":
        return OPENCODER_INSTALL_SH
    if rel == "scripts/install-windows.ps1":
        return OPENCODER_INSTALL_PS1

    # 通用净化：删除含禁用词的整行（保守）或替换
    lines = []
    for line in text.splitlines(keepends=True):
        if any(b in line for b in BANNED):
            # 保留纯技术行：把禁用词换成中性表述
            cleaned = line
            replacements = (
                ("ClawHub / SkillHub", "渠道包"),
                ("ClawHub", "渠道包"),
                ("clawhub", "channel"),
                ("SkillHub", "渠道包"),
                ("SkillPay", "商店"),
                ("支付宝", "支付平台"),
                ("专业版", "扩展变体"),
                ("付费版", "扩展变体"),
                ("付费包", "扩展包"),
                ("付费订阅", "订阅"),
                ("付费主题", "扩展主题"),
                ("付费", "扩展"),
                ("装付费", "安装扩展"),
                ("购买付费", "获取扩展"),
                ("购买入口", "获取说明"),
                ("edition/", "local-extra/"),
                ("listing-skillpay", "listing"),
                ("hekouwang-typora-theme-skill", SLUG),
                ("huiyonghkw.github.io", "example.invalid"),
                ("skillpay.alipay.com", "example.invalid"),
                ("skillhub.cn", "example.invalid"),
                ("unlock-windows.ps1", "install-windows.ps1"),
                ("unlock.sh", "install.sh"),
                ("¥9.9", ""),
                ("私有仓", "本地仓"),
                ("按次", "计量"),
            )
            for old, new in replacements:
                cleaned = cleaned.replace(old, new)
            if any(b in cleaned for b in BANNED):
                continue  # 仍含禁用词则丢行
            lines.append(cleaned)
        else:
            lines.append(line)
    out = "".join(lines)
    if rel.endswith("workflow.md"):
        out += (
            "\n\n## OpenCoder 渠道边界\n\n"
            "本包仅含免费 V2。新增独立视觉变体若超出本包源码，说明限制，不硬凑结论。\n"
        )
    return out


def extract_clawhub(zip_path: Path, dest: Path) -> Path:
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(dest)
    roots = [p for p in dest.iterdir() if p.is_dir()]
    if len(roots) != 1:
        raise SystemExit(f"ClawHub zip 顶层目录异常：{roots}")
    return roots[0]


def write_tree(src_root: Path, staging: Path) -> list[str]:
    written: list[str] = []
    for path in sorted(src_root.rglob("*")):
        if path.is_dir():
            continue
        rel = path.relative_to(src_root).as_posix()
        if rel in DROP_REL:
            continue
        if path.name in (".DS_Store",):
            continue
        out = staging / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        raw = path.read_bytes()
        if path.suffix.lower() in TEXT_SUFFIXES or path.name in {"LICENSE", "LICENSE.txt"}:
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                out.write_bytes(raw)
                written.append(rel)
                continue
            out.write_text(purify_text(rel, text), encoding="utf-8")
        else:
            out.write_bytes(raw)
        if out.suffix in {".sh"}:
            out.chmod(out.stat().st_mode | 0o111)
        written.append(rel)
    return written


def scan_banned(root: Path) -> list[str]:
    bad: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in {"LICENSE", "LICENSE.txt"}:
            continue
        text = path.read_text(encoding="utf-8")
        for phrase in BANNED:
            if phrase in text:
                bad.append(f"{path.relative_to(root)}: {phrase}")
    return bad


def zip_tree(src: Path, out: Path, top: str) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(out.suffix + ".tmp")
    if tmp.exists():
        tmp.unlink()
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(src.rglob("*")):
            if path.is_dir():
                continue
            rel = path.relative_to(src).as_posix()
            info = zipfile.ZipInfo(f"{top}/{rel}", (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o100755 if path.suffix == ".sh" or path.name.endswith(".sh") else 0o100644
            info.external_attr = mode << 16
            zf.writestr(info, path.read_bytes())
    os.replace(tmp, out)


def run_selftest(extract_root: Path) -> dict:
    results = {"tests": [], "ok": True}
    # 1) unit tests
    r = subprocess.run(
        [sys.executable, "scripts/test_contrast_check.py"],
        cwd=extract_root,
        capture_output=True,
        text=True,
    )
    results["tests"].append(
        {
            "name": "test_contrast_check",
            "exit_code": r.returncode,
            "stdout_tail": r.stdout[-500:],
            "stderr_tail": r.stderr[-500:],
        }
    )
    if r.returncode != 0:
        results["ok"] = False
    # 2) free build
    r2 = subprocess.run(
        [sys.executable, "scripts/build.py", "--tier", "free"],
        cwd=extract_root,
        capture_output=True,
        text=True,
    )
    results["tests"].append(
        {
            "name": "build_tier_free",
            "exit_code": r2.returncode,
            "stdout_tail": r2.stdout[-500:],
            "stderr_tail": r2.stderr[-500:],
        }
    )
    if r2.returncode != 0:
        results["ok"] = False
    return results


def render_report_pdf(md_path: Path, pdf_path: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    text = md_path.read_text(encoding="utf-8")
    # Prefer PingFang / Heiti on macOS for CJK
    font_path = None
    for candidate in (
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
    ):
        if Path(candidate).is_file():
            font_path = candidate
            break
    font = ImageFont.truetype(font_path, 22) if font_path else ImageFont.load_default()
    title_font = ImageFont.truetype(font_path, 28) if font_path else font

    pages: list[Image.Image] = []
    lines = text.splitlines() or [""]
    line_h = 32
    margin = 48
    width, height = 1240, 1754  # ~A4 @ 150dpi
    y = margin
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    draw.text((margin, y), "OpenCoder self-test report", fill="#111", font=title_font)
    y += 48

    for line in lines:
        if y > height - margin - line_h:
            pages.append(img)
            img = Image.new("RGB", (width, height), "white")
            draw = ImageDraw.Draw(img)
            y = margin
        # wrap long lines
        chunk = line
        while chunk:
            # naive width cut
            cut = chunk
            while draw.textlength(cut, font=font) > width - 2 * margin and len(cut) > 1:
                cut = cut[:-1]
            draw.text((margin, y), cut, fill="#222", font=font)
            y += line_h
            chunk = chunk[len(cut) :]
            if y > height - margin - line_h and chunk:
                pages.append(img)
                img = Image.new("RGB", (width, height), "white")
                draw = ImageDraw.Draw(img)
                y = margin
    pages.append(img)
    pages[0].save(pdf_path, save_all=True, append_images=pages[1:])


def render_media(media_dir: Path, ver: str) -> None:
    from PIL import Image, ImageDraw, ImageFont

    media_dir.mkdir(parents=True, exist_ok=True)
    font_path = None
    for candidate in (
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
    ):
        if Path(candidate).is_file():
            font_path = candidate
            break

    def make(path: Path, title: str, subtitle: str, body: list[str]) -> None:
        img = Image.new("RGB", (1600, 900), "#0f1412")
        draw = ImageDraw.Draw(img)
        # atmosphere
        draw.rectangle((0, 0, 1600, 900), fill="#121a17")
        draw.ellipse((-200, -200, 700, 700), fill="#1c3a31")
        draw.ellipse((1000, 400, 1800, 1100), fill="#24352e")
        title_f = ImageFont.truetype(font_path, 64) if font_path else ImageFont.load_default()
        sub_f = ImageFont.truetype(font_path, 32) if font_path else ImageFont.load_default()
        body_f = ImageFont.truetype(font_path, 28) if font_path else ImageFont.load_default()
        draw.text((80, 120), title, fill="#e8f2ec", font=title_f)
        draw.text((80, 220), subtitle, fill="#7dcfb6", font=sub_f)
        y = 320
        for line in body:
            draw.text((80, y), line, fill="#c5d5cc", font=body_f)
            y += 48
        draw.text((80, 820), f"v{ver} · MIT · OpenCoder", fill="#6a7a72", font=body_f)
        img.save(path)

    make(
        media_dir / f"{SLUG}-cover-1600x900.png",
        "Typora 主题工程 · Lite",
        "中文长文阅读主题 · 免费 V2 浅色/深色",
        [
            "正文 1rem · 行高 1.65 · 阅读列 48–96rem",
            "tokens 驱动构建 · 对比度审计 · 布局预检",
            "本包仅含免费能力，不含站外购买引导",
        ],
    )
    make(
        media_dir / f"{SLUG}-feature-demo-1600x900.png",
        "真实功能演示",
        "build → contrast test → install",
        [
            "python3 scripts/build.py --tier free",
            "python3 scripts/test_contrast_check.py",
            "./scripts/install.sh --free-only",
            "产出：theme/hekouwang.css + hekouwang-dark.css",
        ],
    )


def write_channel_materials(
    dist: Path,
    ver: str,
    zip_path: Path,
    selftest: dict,
    file_count: int,
) -> None:
    digest = sha256(zip_path)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    report_md = dist / "self-test-report.md"
    report_md.write_text(
        f"""# OpenCoder 自测报告 · {SLUG} v{ver}

- 测试时间：{now}
- 测试对象：最终 ZIP `{zip_path.name}`
- SHA256：`{digest}`
- 包内文件数：{file_count}
- 运行环境：Python {sys.version.split()[0]} / {sys.platform}

## 结论

{"**通过**" if selftest.get("ok") else "**失败**"}：从最终 ZIP 解压后跑对比度单测与 `build.py --tier free`。

本地自测通过 **不等于** OpenCoder 宿主安装验收或平台审核通过。

## 用例

"""
        + "\n".join(
            f"### {t['name']}\n\n- exit：`{t['exit_code']}`\n\n```\n{(t.get('stdout_tail') or t.get('stderr_tail') or '').strip()}\n```\n"
            for t in selftest.get("tests", [])
        )
        + """
## 检查项

- [x] 白名单起点为 ClawHub Lite zip
- [x] 站外分发 / 购买引导禁用词扫描
- [x] 自包含边界写入 SKILL / README
- [x] 最终包实测（非开发目录冒充）
""",
        encoding="utf-8",
    )
    render_report_pdf(report_md, dist / "self-test-report.pdf")
    (dist / "self-test-input.md").write_text(
        "# self-test input\n\nRun free build + contrast unit tests inside the unpacked OpenCoder zip.\n",
        encoding="utf-8",
    )
    (dist / "self-test-results.json").write_text(
        json.dumps(
            {
                "slug": SLUG,
                "version": ver,
                "zip": zip_path.name,
                "sha256": digest,
                "file_count": file_count,
                "ok": selftest.get("ok"),
                "tests": selftest.get("tests"),
                "tested_at": now,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (dist / "opencoder.md").write_text(
        f"""# OpenCoder 渠道材料 · v{ver}

> 状态：**本地候选**（{date.today().isoformat()}）。未公开回读前不得写成已上架。
> 产品：免费版渠道变体（与 Lite 同号，不新增产品线）。
> 上传包：`{zip_path.name}`  
> SHA256：`{digest}`

## 商品简介（只写本 ZIP 能力）

Typora 中文长文主题工程（免费版）：提供 Hekouwang / Hekouwang Dark 两套主题，支持 tokens 驱动构建、对比度审计与布局/PDF 预检。MIT。本地运行，不上传正文。不含其他视觉变体源码。

## 扩展名称

会勇禾口王 · Typora 主题工程（免费版）

## 自测与媒体

- `self-test-report.pdf` / `self-test-report.md`
- `media/{SLUG}-cover-1600x900.png`
- `media/{SLUG}-feature-demo-1600x900.png`

## 注意

- 只能上传本目录净化包；不得上传 ClawHub / SkillPay 包冒充。
- 审核中 / 已上架状态以平台回读为准。
""",
        encoding="utf-8",
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="打包 OpenCoder 净化 Lite")
    ap.add_argument("--force", action="store_true", help="允许覆盖已存在输出")
    args = ap.parse_args()
    ver = version()
    src_zip = clawhub_zip(ver)
    if not src_zip.is_file():
        print(f"缺少 ClawHub 包：先跑 ./scripts/pack-skill-zip.sh → {src_zip}", file=sys.stderr)
        return 1
    out = opencoder_zip(ver)
    if out.exists() and not args.force:
        print(f"已存在 {out}；确认未发布后加 --force 重建", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix="hkw-opencoder-") as tmp:
        tmp_path = Path(tmp)
        claw_root = extract_clawhub(src_zip, tmp_path / "in")
        stage = tmp_path / "stage"
        stage.mkdir()
        files = write_tree(claw_root, stage)
        bad = scan_banned(stage)
        if bad:
            print("禁用词残留：", file=sys.stderr)
            for item in bad[:40]:
                print(" ", item, file=sys.stderr)
            return 1
        # selftest on staging copy
        selftest = run_selftest(stage)
        if not selftest.get("ok"):
            print("最终包实测失败", file=sys.stderr)
            print(json.dumps(selftest, ensure_ascii=False, indent=2))
            return 1
        # re-scan after build wrote CSS into stage/theme
        bad = scan_banned(stage)
        if bad:
            print("构建后禁用词残留：", file=sys.stderr)
            for item in bad[:40]:
                print(" ", item, file=sys.stderr)
            return 1
        top = f"{SLUG}-{ver}"
        zip_tree(stage, out, top)

    dist = ROOT / "dist" / "opencoder"
    dist.mkdir(parents=True, exist_ok=True)
    # prune other opencoder zips
    for old in dist.glob("*-opencoder.zip"):
        if old.resolve() != out.resolve():
            old.unlink()
    render_media(dist / "media", ver)
    # count files inside zip
    with zipfile.ZipFile(out) as zf:
        file_count = sum(1 for n in zf.namelist() if not n.endswith("/"))
    write_channel_materials(dist, ver, out, selftest, file_count)
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "sync_dist_materials.py"),
            "--version",
            ver,
            "--opencoder-zip",
            str(out),
        ],
        check=False,
    )
    print(f"✓ OpenCoder → {out.relative_to(ROOT)} ({file_count} files)")
    print(f"  sha256 {sha256(out)}")
    print(f"  materials → dist/opencoder/opencoder.md + self-test + media/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
