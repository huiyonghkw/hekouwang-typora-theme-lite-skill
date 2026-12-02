#!/usr/bin/env python3
"""
同步 dist/<channel>/ 当版材料（不进 git）：

- SkillPay：从 listing-skillpay.md 生成 skillpay.md（上传后重贴真源）
- SkillHub 社区：镜像 ClawHub Lite zip（同哈希）+ skillhub.md
- 各渠道：只保留当前最新 zip（单包策略）
- 根 dist/README.md：渠道索引

组织标准：skill-structure 第 8 节；skill-monetize 第 5.1 节；skill-delivery-quality 第 7.1 节。
本仓特例：无按次（C1），故 dist/skillhub/ 放社区免费版渠道副本，不混放 Pro / OpenCoder。
"""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
LISTING = ROOT / "listing-skillpay.md"
PRODUCT_NAME = "会勇禾口王 · Typora 主题工程"
SKILLPAY_URL = (
    "https://skillpay.alipay.com/shelf/product?"
    "productId=P0806000213890180&merchantCode=huiyonghkw"
)
SKILLHUB_URL = (
    "https://skillhub.cn/skills/indiv-huiyonghkw/hekouwang-typora-theme-lite-skill"
)
LITE_SLUG = "hekouwang-typora-theme-lite-skill"
LITE_DISPLAY = "会勇禾口王 · Typora 主题工程（免费版）"
LITE_SUMMARY = (
    "Typora theme engineering / CJK long-form markdown — tokens.json CSS build, "
    "color sampling, contrast/layout audits, font probe. Free V2 light+dark."
)
LITE_DESCRIPTION = (
    "当需要改 Typora 主题配色/字号/行高、用 tokens 生成 CSS、采样真实色值、"
    "排查主题不生效或发布主题库时使用"
)
LITE_TAGS = "Typora,主题,Markdown,中文排版,CSS"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_listing_fields(text: str) -> tuple[str, str, str]:
    name_m = re.search(
        r"## 商品名称\s*\n+(.*?)\n+(?:（|\n## )",
        text,
        re.S,
    )
    name = PRODUCT_NAME
    if name_m:
        first = name_m.group(1).strip().splitlines()[0].strip()
        if first:
            name = first

    desc_m = re.search(
        r"## 商品描述[^\n]*\n+```text\n(.*?)```",
        text,
        re.S,
    )
    if not desc_m:
        raise SystemExit("listing-skillpay.md 缺少「商品描述」```text``` 段")
    desc = desc_m.group(1).strip()

    log_m = re.search(
        r"## 版本更新日志[^\n]*\n.*?```text\n(.*?)```",
        text,
        re.S,
    )
    version_log = log_m.group(1).strip() if log_m else f"【{date.today().isoformat()}】上传后重贴商品名与描述。"
    return name, desc, version_log


def prune_channel_zips(channel: str, keep: Path) -> list[Path]:
    folder = DIST / channel
    folder.mkdir(parents=True, exist_ok=True)
    removed: list[Path] = []
    for path in folder.glob("*.zip"):
        if path.resolve() != keep.resolve():
            path.unlink()
            removed.append(path)
    return removed


def write_skillpay_md(version: str, zip_path: Path) -> Path:
    if not LISTING.is_file():
        raise SystemExit(f"缺少 {LISTING}")
    name, desc, version_log = extract_listing_fields(LISTING.read_text(encoding="utf-8"))
    plain_len = len(desc.replace("\n", ""))
    digest = sha256_file(zip_path)
    out = DIST / "skillpay" / "skillpay.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    body = f"""# SkillPay 平台填写材料 · v{version}

> 状态：**本机构建包 {version}**（{date.today().isoformat()}；线上以支付宝商品页回读为准）。商品 `P0806000213890180`，¥9.9 买断。
> 真源：仓库根目录 `listing-skillpay.md`（成稿）+ `edition/VERSION` = {version}。本文件只做平台适配与上传后重贴，不另立商品描述。
> 通用提醒：上传安装包会重置商品描述，传完必须**清空描述字段，重新粘贴本文件下方的完整成稿**（平台计 **{plain_len} 字**，上限 500）；商品名填「{name}」（不要带「专业版」；平台可能按包内 `name` 自动填成 slug，要手动改回）；核对 0 次试用；记录包 SHA256：`{digest}`。
> 商品页：{SKILLPAY_URL}

## 商品名称（上传后核对）

{name}

## 商品描述（上传 ZIP 后重贴）

> 本段与仓库根目录 `listing-skillpay.md` 的成稿逐字一致，平台计 **{plain_len} 字（去换行）**。每次上传 ZIP 后，先清空平台自动填入的描述，再完整粘贴本段；不要只粘贴包内 `SKILL.md` 的 description。

```text
{desc}
```

## 版本更新说明（200 字以内）

```text
{version_log}
```

## 售卖设定（回读用）

| 项 | 值 |
|---|---|
| 售卖模式 | 一次性买断 |
| 价格 | ¥9.9 |
| 免费试用 | 0 次 |
| 交付物 | `{zip_path.name}` |

## 使用注意

- 完整货架文案仍以根目录 `listing-skillpay.md` 为准；本文件保证上传 ZIP 后能立刻重贴主描述。
- 上传、改价、提审均需人工授权。
"""
    out.write_text(body, encoding="utf-8")
    return out


def write_skillhub_md(version: str, zip_path: Path, clawhub_zip: Path) -> Path:
    digest = sha256_file(zip_path)
    claw_digest = sha256_file(clawhub_zip)
    if digest != claw_digest:
        raise SystemExit(
            f"skillhub 与 clawhub 哈希不一致：{digest} ≠ {claw_digest}"
        )
    out = DIST / "skillhub" / "skillhub.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    body = f"""# SkillHub 上架材料 · 社区免费版 v{version}

> 对象：社区免费 Lite `hekouwang-typora-theme-lite-skill`（**不是**按次；本仓 C1 不做按次）。  
> 规范：`skill-structure.md` 第 8 节（渠道轴 `dist/skillhub/`）+ SkillHub 八字段契约。  
> 状态：**本机构建包 {version}**（{date.today().isoformat()}；线上以 SkillHub 详情页回读为准）。  
> 商店页：{SKILLHUB_URL}

## 上传包

- 渠道副本：`dist/skillhub/{zip_path.name}`
- 构建真源：`dist/clawhub/{clawhub_zip.name}`（`pack-skill-zip.sh` 产出）
- 两份须哈希一致（打包后自动镜像）。
- SHA256：`{digest}`
- 包内顶层目录：`{LITE_SLUG}-{version}/`（含 `SKILL.md`、`_meta.json`、`theme/`）。

## 平台填写（八字段 + changelog）

| 字段 | 值 |
|---|---|
| slug | `{LITE_SLUG}` |
| version | `{version}` |
| displayName | {LITE_DISPLAY} |
| summary | {LITE_SUMMARY} |
| description | {LITE_DESCRIPTION} |
| tags | {LITE_TAGS} |
| license | MIT |
| homepage | https://github.com/huiyonghkw/hekouwang-typora-theme-lite-skill |

以上 `summary` / `description` / `displayName` 与根 `SKILL.md` frontmatter **逐字一致**（评测会对照）。

## 版本更新说明（changelog）

{version}：免费 V2 浅色/深色；Lite 渠道包剔 Inter 字体二进制（SkillHub 拒收），完整字体见 GitHub clone。

## 手动发布前核对

1. 上传上述 ZIP；勿上传 Pro / OpenCoder / 按次假包。  
2. 核对八字段与 MIT；`version` 须 ≥ 线上 latest。  
3. 平台拒收无扩展名 `LICENSE`/`VERSION` 与字体二进制——本包已剔。  
4. 提审后回读审核状态与线上版本；回执只在对话返回，不落 `roadmap/`。

## 已验证与未验证

- 已通过：Lite 打包泄漏检查；与 `dist/clawhub/` 同哈希。  
- 线上状态以 [`RELEASE.md`](../../RELEASE.md) 与平台公开页为准，本文件不另立上线结论。
"""
    out.write_text(body, encoding="utf-8")
    return out


def mirror_skillhub(version: str, clawhub_zip: Path) -> tuple[Path, Path]:
    """社区免费版：渠道目录自带当前包（与 clawhub 同哈希副本）。"""
    dest_dir = DIST / "skillhub"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / clawhub_zip.name
    if dest.resolve() != clawhub_zip.resolve():
        shutil.copy2(clawhub_zip, dest)
    if sha256_file(dest) != sha256_file(clawhub_zip):
        raise SystemExit("skillhub 镜像复制后哈希不一致")
    removed = prune_channel_zips("skillhub", dest)
    for path in removed:
        print(f"removed old zip → {path.relative_to(ROOT)}")
    md = write_skillhub_md(version, dest, clawhub_zip)
    return dest, md


def write_dist_readme(version: str) -> Path:
    DIST.mkdir(parents=True, exist_ok=True)
    claw = DIST / "clawhub"
    hub = DIST / "skillhub"
    pay = DIST / "skillpay"
    oc = DIST / "opencoder"
    claw_zips = sorted(claw.glob("*-lite-skill-*.zip")) if claw.is_dir() else []
    hub_zips = sorted(hub.glob("*-lite-skill-*.zip")) if hub.is_dir() else []
    pay_zips = sorted(pay.glob("*-paid.zip")) if pay.is_dir() else []
    oc_zips = sorted(oc.glob("*-opencoder.zip")) if oc.is_dir() else []
    claw_cell = claw_zips[-1].name if claw_zips else "（尚未打包）"
    hub_cell = (
        f"{hub_zips[-1].name} + skillhub.md"
        if hub_zips
        else "（尚未打包）"
    )
    pay_cell = (
        f"{pay_zips[-1].name} + skillpay.md"
        if pay_zips
        else "（尚未打包）"
    )
    oc_cell = (
        f"{oc_zips[-1].name} + opencoder.md / self-test / media"
        if oc_zips
        else "（尚未打包）"
    )
    hashes = []
    for label, path in (
        ("clawhub", claw_zips[-1] if claw_zips else None),
        ("skillhub", hub_zips[-1] if hub_zips else None),
        ("skillpay", pay_zips[-1] if pay_zips else None),
        ("opencoder", oc_zips[-1] if oc_zips else None),
    ):
        if path and path.is_file():
            hashes.append(f"{sha256_file(path)}  {label}/{path.name}")

    text = f"""# dist/ 渠道索引（不进 git）

> 组织标准：`~/.user-agents/standards/huiyonghkw/skills/skill-structure.md` 第 8 节（渠道轴）。  
> OpenCoder：`~/.user-agents/standards/huiyonghkw/channels/channel-opencoder.md`  
> 本目录只放**当前最新**包与当版填写材料；历史 zip 不留。  
> 打包时间：{date.today().isoformat()}。

| 渠道 | 产品 | 版本 | 包 / 材料 |
|---|---|---|---|
| GitHub / Pages | 免费版 `{LITE_SLUG}` | **{version}** | 推 `origin` → `docs/`（不经本目录 zip） |
| ClawHub | 免费版 | **{version}** | `clawhub/{claw_cell}` |
| 腾讯 SkillHub（社区） | 免费版 | **{version}** | `skillhub/{hub_cell}`（与 clawhub 同哈希；**按次不做**） |
| SkillPay | 专业版 `hekouwang-typora-theme-skill` | **{version}** | `skillpay/{pay_cell}` |
| OpenCoder | 免费版净化变体（同号） | **{version}** | `opencoder/{oc_cell}` |

## 校验（本机构建）

```text
{chr(10).join(hashes) if hashes else "（尚无 zip）"}
```

## 重打命令

```bash
python3 scripts/bump_version.py --check
python3 scripts/build.py --tier free
python3 scripts/build.py --tier paid
python3 scripts/sync_preview.py
./scripts/pack-skill-zip.sh
./scripts/pack.sh
python3 scripts/pack-opencoder-zip.py --force
```

SkillHub 社区目录自带当前 Lite zip（镜像自 ClawHub，哈希须一致）。OpenCoder 状态以 `opencoder/opencoder.md` 为准。  
线上状态以 [`RELEASE.md`](../RELEASE.md) 与平台回读为准；本索引不另立上线结论。
"""
    out = DIST / "README.md"
    out.write_text(text, encoding="utf-8")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="同步 dist 渠道材料与单包清理")
    ap.add_argument("--version", required=True)
    ap.add_argument("--skillpay-zip", type=Path, help="刚打好的 Pro zip 路径")
    ap.add_argument("--clawhub-zip", type=Path, help="刚打好的 Lite zip 路径")
    ap.add_argument("--opencoder-zip", type=Path, help="刚打好的 OpenCoder zip 路径")
    args = ap.parse_args()
    version = args.version.strip()

    if args.skillpay_zip:
        zip_path = args.skillpay_zip.resolve()
        if not zip_path.is_file():
            print(f"找不到 Pro zip：{zip_path}", file=sys.stderr)
            return 1
        removed = prune_channel_zips("skillpay", zip_path)
        md = write_skillpay_md(version, zip_path)
        print(f"skillpay.md → {md.relative_to(ROOT)}")
        for path in removed:
            print(f"removed old zip → {path.relative_to(ROOT)}")

    if args.clawhub_zip:
        zip_path = args.clawhub_zip.resolve()
        if not zip_path.is_file():
            print(f"找不到 Lite zip：{zip_path}", file=sys.stderr)
            return 1
        removed = prune_channel_zips("clawhub", zip_path)
        for path in removed:
            print(f"removed old zip → {path.relative_to(ROOT)}")
        hub_zip, hub_md = mirror_skillhub(version, zip_path)
        print(f"skillhub mirror → {hub_zip.relative_to(ROOT)}")
        print(f"skillhub.md → {hub_md.relative_to(ROOT)}")

    if args.opencoder_zip:
        zip_path = args.opencoder_zip.resolve()
        if not zip_path.is_file():
            print(f"找不到 OpenCoder zip：{zip_path}", file=sys.stderr)
            return 1
        removed = prune_channel_zips("opencoder", zip_path)
        for path in removed:
            # keep materials; only remove old zips
            if path.suffix == ".zip":
                print(f"removed old zip → {path.relative_to(ROOT)}")

    readme = write_dist_readme(version)
    print(f"dist/README.md → {readme.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
