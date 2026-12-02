#!/usr/bin/env python3
"""
同步 dist/<channel>/ 当版材料（不进 git）：

- SkillPay：从 listing-skillpay.md 生成 skillpay.md（上传后重贴真源）
- 各渠道：只保留当前最新 zip（单包策略）
- 根 dist/README.md：渠道索引

组织标准：skill-structure 第 8 节；skill-monetize 第 5.1 节；skill-delivery-quality 第 7.1 节。
"""
from __future__ import annotations

import argparse
import hashlib
import re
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


def write_dist_readme(version: str) -> Path:
    DIST.mkdir(parents=True, exist_ok=True)
    rows = []
    claw = DIST / "clawhub"
    pay = DIST / "skillpay"
    claw_zips = sorted(claw.glob("*-lite-skill-*.zip")) if claw.is_dir() else []
    pay_zips = sorted(pay.glob("*-paid.zip")) if pay.is_dir() else []
    claw_cell = claw_zips[-1].name if claw_zips else "（尚未打包）"
    pay_cell = (
        f"{pay_zips[-1].name} + `skillpay.md`"
        if pay_zips
        else "（尚未打包）"
    )
    hashes = []
    for label, path in (
        ("clawhub", claw_zips[-1] if claw_zips else None),
        ("skillpay", pay_zips[-1] if pay_zips else None),
    ):
        if path and path.is_file():
            hashes.append(f"{sha256_file(path)}  {label}/{path.name}")

    text = f"""# dist/ 渠道索引（不进 git）

> 组织标准：`~/.user-agents/standards/huiyonghkw/skills/skill-structure.md` 第 8 节（渠道轴）。  
> 本目录只放**当前最新**包与当版填写材料；历史 zip 不留。  
> 打包时间：{date.today().isoformat()}。

| 渠道 | 产品 | 版本 | 包 / 材料 |
|---|---|---|---|
| GitHub / Pages | 免费版 `hekouwang-typora-theme-lite-skill` | **{version}** | 推 `origin` → `docs/`（不经本目录 zip） |
| ClawHub / SkillHub 社区 | 免费版 | **{version}** | `clawhub/{claw_cell}` |
| SkillPay | 专业版 `hekouwang-typora-theme-skill` | **{version}** | `skillpay/{pay_cell}` |
| SkillHub 按次 | — | — | **本期不做**（C1） |
| OpenCoder | — | — | **本期不做**（可选渠道，未启用） |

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
```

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

    readme = write_dist_readme(version)
    print(f"dist/README.md → {readme.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
