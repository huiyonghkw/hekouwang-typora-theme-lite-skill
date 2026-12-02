# 渠道与版本矩阵

> 组织标准：structure · monetize · playbook · delivery-quality  
> OpenCoder：`~/.user-agents/standards/huiyonghkw/channels/channel-opencoder.md`  
> 本仓特例：[`STRUCTURE.md`](STRUCTURE.md) · 技术方案：`roadmap/产品技术方案-typora-theme-2.1.md`  
> 公开面 = **策略 A**。拍板 **A1+B1+C1**（SkillPay 买断 ¥9.9；无按次）。  
> 双产物：`python3 scripts/bump_version.py --check`  
> 更新：2026-12-02（免费渠道含 ClawHub / SkillHub 社区 / OpenCoder；线上仍以平台回读为准）

## 一、产品

| # | 产品 | slug | 许可 |
|---|---|---|---|
| 1 | 免费版 | `hekouwang-typora-theme-lite-skill` | MIT |
| 2 | 专业版 | `hekouwang-typora-theme-skill` | Proprietary |
| 3 | 按次 | — | 本期不做（C1） |

## 二、渠道矩阵

四种状态分列：**源码版** · **已构建**（`dist/<channel>/`）· **审核中** · **线上版**。未公开回读不得把候选写成线上。

| 渠道 | 产品 | 包 / 源 | 价格 / 说明 | 线上状态 |
|---|---|---|---|---|
| GitHub / Pages | 免费版 | `origin` → `*-lite-skill`；Pages = **`docs/`** | MIT | 已上线 |
| ClawHub | 免费版 | `./scripts/pack-skill-zip.sh` → `dist/clawhub/…-lite-skill-….zip` | 免费 | **2.0.6 已发布**；展示名「会勇禾口王 · Typora 主题工程（免费版）」；[详情页](https://clawhub.ai/huiyonghkw/skills/hekouwang-typora-theme-lite-skill) |
| 腾讯 SkillHub（社区） | 免费版 | 同上构建 → **`dist/skillhub/`** 同哈希镜像 + `skillhub.md` | 免费 | **2.0.6 已发布**；展示名「会勇禾口王 · Typora 主题工程（免费版）」；[详情页](https://skillhub.cn/skills/indiv-huiyonghkw/hekouwang-typora-theme-lite-skill) |
| OpenCoder | 免费版净化变体 | `pack-opencoder-zip.py` → `dist/opencoder/…-opencoder.zip` + 材料 | 免费，MIT | **本地候选 2.0.6**（自测通过；未提交审核前不得写已上架） |
| 支付宝 SkillPay | 专业版 | `listing-skillpay.md` → `./scripts/pack.sh` → `dist/skillpay/…-paid.zip` + **`skillpay.md`** | **¥9.9 买断** | **本机已备 2.0.6**（与免费同号）；线上曾 **2.0.4**，上传须授权 |
| SkillHub 按次 | — | — | — | **不做**（C1；`dist/skillhub/` 只放社区免费版） |

SkillPay 商品深链（真源亦见 `scripts/links.sh` → `HKW_URL_SKILLPAY`）：  
https://skillpay.alipay.com/shelf/product?productId=P0806000213890180&merchantCode=huiyonghkw  

商品名：**会勇禾口王 · Typora 主题工程**。官网 `#buy` CTA 直达本链。

## 三、远程

| Remote | GitHub |
|---|---|
| `origin` | `huiyonghkw/hekouwang-typora-theme-lite-skill`（公开） |
| `paid` | `huiyonghkw/hekouwang-typora-theme-skill`（private，可选备份） |

## 四、`dist/<channel>/`

渠道轴（structure 第 8.2 节）。每渠道目录只放**当前最新** ZIP + 当版填写材料；新包验收后删除同产品版本线旧 ZIP。本机索引：`dist/README.md`（不进 git）。

| 渠道目录 | 当前应有 |
|---|---|
| `dist/clawhub/` | `hekouwang-typora-theme-lite-skill-<version>.zip` |
| `dist/skillhub/` | **同名 zip（与 clawhub 同哈希）** + `skillhub.md`（社区免费；非按次） |
| `dist/opencoder/` | `…-opencoder.zip` + `opencoder.md` + self-test + `media/` |
| `dist/skillpay/` | `hekouwang-typora-theme-skill-<version>-paid.zip` + `skillpay.md` |

组织标准第 8.2 节默认图含 `skillhub/`；本仓无按次，故该目录承载**社区免费版**渠道副本（一眼一渠道），不得混放 Pro / OpenCoder。

## 五、发版摘要

1. bump → `--check`  
2. `build.py --tier free`（有 edition 时再 `--tier paid`）+ `sync_preview.py`  
3. 对账 `listing-skillpay.md` ↔ 平台 ↔ 官网价  
4. `pack-skill-zip.sh` → `dist/clawhub/` + 自动镜像 `dist/skillhub/` + `skillhub.md`  
5. `python3 scripts/pack-opencoder-zip.py --force` → `dist/opencoder/`（须已有 ClawHub zip）  
6. `pack.sh` → `dist/skillpay/` + `skillpay.md`  
7. 核对四渠道目录均有当前包；核对 `skillhub.md` / `skillpay.md` / `opencoder.md`  
8. `git push origin`  
9. 各商店上传 / 提审（须授权）；回执在对话返回  

对外推送、上传、提审均需明确授权；审核子代理只读时不得代发。
