#!/usr/bin/env bash
# ============================================================
# pack-skill-zip.sh — ClawHub / SkillHub 社区用 Lite 瘦身包
#
#   ./scripts/pack-skill-zip.sh
#   ./scripts/pack-skill-zip.sh /path/to/out.zip
#
# 与根目录 .clawhubignore 对账；产物：
#   dist/clawhub/hekouwang-typora-theme-lite-skill-<version>.zip
#   dist/skillhub/ 同名 zip（同哈希镜像）+ skillhub.md
# ============================================================
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IGNORE="$ROOT/.clawhubignore"
VER="$(tr -d '[:space:]' < "$ROOT/edition/VERSION" 2>/dev/null || tr -d '[:space:]' < "$ROOT/VERSION")"
DIST_DIR="$ROOT/dist/clawhub"
DEFAULT_OUT="$DIST_DIR/hekouwang-typora-theme-lite-skill-${VER}.zip"
OUT="${1:-$DEFAULT_OUT}"
STAGE="$(mktemp -d "${TMPDIR:-/tmp}/hkw-typora-lite-pack.XXXXXX")"
trap 'rm -rf "$STAGE"' EXIT

g='\033[1;32m'; r='\033[1;31m'; b='\033[1;34m'; o='\033[0m'
ok()  { printf "  ${g}✓${o} %s\n" "$*"; }
bad() { printf "  ${r}✗${o} %s\n" "$*"; }

echo -e "${b}hekouwang · pack lite skill zip${o}"
echo "────────────────────────────────────────"

[ -f "$IGNORE" ] || { bad "缺少 .clawhubignore"; exit 1; }
[ -f "$ROOT/SKILL.md" ] || { bad "缺少 SKILL.md"; exit 1; }

TOP="hekouwang-typora-theme-lite-skill-$VER"
DEST="$STAGE/$TOP"
mkdir -p "$DEST"

# rsync：排除 .clawhubignore 中的模式；不跟 .git
RSYNC_EXCLUDES=()
while IFS= read -r line || [ -n "$line" ]; do
  line="${line%%#*}"
  line="$(echo "$line" | sed 's/[[:space:]]*$//;s/^[[:space:]]*//')"
  [ -z "$line" ] && continue
  RSYNC_EXCLUDES+=(--exclude="$line")
done < "$IGNORE"

rsync -a \
  --exclude='.git/' \
  --exclude='.gstack/' \
  --exclude='.cursor/' \
  --exclude='.claude/' \
  --exclude='dist/' \
  --exclude='edition/' \
  --exclude='roadmap/' \
  --exclude='__pycache__/' \
  --exclude='*.pyc' \
  --exclude='.DS_Store' \
  "${RSYNC_EXCLUDES[@]}" \
  "$ROOT/" "$DEST/"

# 强制再剔（与标准铁律对账；STRUCTURE.md 保留——SKILL 有链）
for p in materials listing-skillpay.md edition roadmap plans services dist archive \
  RELEASE.md .clawhubignore .gitignore .github .gstack .cursor .claude; do
  rm -rf "$DEST/$p"
done
# 站点非运行时
rm -f "$DEST/docs/site.css" "$DEST/docs/site.js"
rm -rf "$DEST/docs/archive"

# 付费 CSS / Pro 源不得进 Lite 包（本机可能已构建或误拷到 scripts/）
rm -f "$DEST"/theme/hekouwang-v{1,3,4,5,6}.css \
  "$DEST"/theme/hekouwang-v{1,3,4,5,6}-dark.css \
  "$DEST"/theme/hekouwang-v2-pro.css \
  "$DEST"/theme/hekouwang-v2-pro-dark.css
rm -f "$DEST/scripts/craft_paid.py" "$DEST/scripts/palettes.paid.json" \
  "$DEST/LICENSE-PRO.txt" "$DEST/LICENSE-PRO.md"
rm -rf "$DEST/theme/hekouwang/fonts-local"

# SkillHub：无扩展名顶层文件 / 任意字体二进制会 400（保留 LICENSE.txt；主题靠系统字体回退）
rm -f "$DEST/LICENSE" "$DEST/VERSION"
rm -rf "$DEST/docs/fonts"
find "$DEST" \( -name '*.woff2' -o -name '*.woff' -o -name '*.otf' -o -name '*.ttf' \) -type f -delete
# 空 fonts 目录可留 README/OFL；无二进制即可

# 维护者工具不进 ClawHub / SkillHub 包
for p in scripts/pack.sh scripts/pack-skill-zip.sh scripts/bump_version.py \
  scripts/sync_dist_materials.py scripts/pack-opencoder-zip.py \
  scripts/unlock.sh scripts/unlock-windows.ps1 \
  scripts/shoot_previews.sh scripts/shoot_formats.sh \
  scripts/sync_preview.py; do
  rm -f "$DEST/$p"
done

[ -f "$DEST/SKILL.md" ] || { bad "包内缺 SKILL.md"; exit 1; }
[ -f "$DEST/_meta.json" ] || { bad "包内缺 _meta.json"; exit 1; }
[ -f "$DEST/LICENSE.txt" ] || { bad "包内缺 LICENSE.txt"; exit 1; }
[ -f "$DEST/theme/hekouwang.css" ] || { bad "包内缺免费 V2 theme/hekouwang.css"; exit 1; }
[ -f "$DEST/theme/hekouwang-dark.css" ] || { bad "包内缺 theme/hekouwang-dark.css"; exit 1; }
[ ! -e "$DEST/theme/hekouwang-v1.css" ] || { bad "Lite 包不得含付费 CSS"; exit 1; }
[ ! -e "$DEST/scripts/craft_paid.py" ] || { bad "Lite 包不得含 scripts/craft_paid.py"; exit 1; }
[ ! -e "$DEST/scripts/palettes.paid.json" ] || { bad "Lite 包不得含 scripts/palettes.paid.json"; exit 1; }
[ ! -e "$DEST/LICENSE-PRO.txt" ] || { bad "Lite 包不得含 LICENSE-PRO.txt"; exit 1; }
[ ! -e "$DEST/LICENSE" ] || { bad "包内不得含无扩展名 LICENSE（SkillHub 拒收）"; exit 1; }
[ ! -e "$DEST/VERSION" ] || { bad "包内不得含无扩展名 VERSION（SkillHub 拒收）"; exit 1; }
[ ! -e "$DEST/docs/fonts" ] || { bad "包内不得含 docs/fonts/（SkillHub 拒收字体）"; exit 1; }
[ ! -e "$DEST/materials" ] || { bad "包内不得含 materials/"; exit 1; }
[ ! -e "$DEST/edition" ] || { bad "包内不得含 edition/"; exit 1; }
[ ! -e "$DEST/listing-skillpay.md" ] || { bad "包内不得含 listing-skillpay.md"; exit 1; }
ok "舞台树就绪（已剔 materials/edition/listing/Pro 源/SkillHub 拒收项/维护者脚本）"

mkdir -p "$DIST_DIR"
# 同渠道旧 zip 由 sync_dist_materials 按单包策略清理；不碰 skillpay/
rm -f "$OUT"
(
  cd "$STAGE"
  zip -rq "$OUT" "$TOP"
)

python3 - "$OUT" "$TOP" <<'PY'
import re, sys, zipfile
out, top = sys.argv[1], sys.argv[2]
need = [f"{top}/SKILL.md", f"{top}/_meta.json", f"{top}/references/tokens.md"]
forbid_substr = (
    "/materials/",
    "/edition/",
    "/listing-skillpay.md",
    "/roadmap/",
    "/plans/",
    "/docs/fonts/",
    "/.gstack/",
    "/.cursor/",
    "/.claude/",
)
z = zipfile.ZipFile(out)
if z.testzip():
    print("CORRUPT:", z.testzip())
    sys.exit(1)
names = z.namelist()
need.append(f"{top}/STRUCTURE.md")
missing = [n for n in need if n not in names]
if missing:
    print("MISSING:", *missing, sep="\n  ")
    sys.exit(1)
leaked = [n for n in names if any(s in n for s in forbid_substr)]
# Pro 源文件名（即使路径不在 edition/）
forbid_basenames = {
    "craft_paid.py",
    "palettes.paid.json",
    "LICENSE-PRO.txt",
    "LICENSE-PRO.md",
}
# SkillHub 拒收：顶层无扩展名 LICENSE/VERSION；任意字体二进制
bad_ext = []
oversized = []
pro_files = []
for n in names:
    if n.endswith("/"):
        continue
    info = z.getinfo(n)
    if info.file_size > 1_000_000:
        oversized.append(f"{n} ({info.file_size})")
    rel = n[len(top) + 1 :] if n.startswith(top + "/") else n
    base = rel.split("/")[-1]
    if base in forbid_basenames or re.search(r"hekouwang-v\d", base) or "v2-pro" in base:
        if base.endswith(".css") or base in forbid_basenames:
            pro_files.append(n)
    if rel in ("LICENSE", "VERSION") or base.endswith((".woff2", ".woff", ".otf", ".ttf")):
        bad_ext.append(n)
if leaked or bad_ext or oversized or pro_files:
    print("LEAKED / SkillHub-reject / oversized:")
    for n in (leaked + bad_ext + oversized + pro_files)[:40]:
        print(" ", n)
    sys.exit(1)
if sum(1 for n in names if not n.endswith("/")) > 80:
    print("WARN: file count high:", sum(1 for n in names if not n.endswith("/")))
total = sum(z.getinfo(n).file_size for n in names if not n.endswith("/"))
if total > 50 * 1024 * 1024:
    print("PACKAGE TOO LARGE:", total)
    sys.exit(1)
lic_txt = f"{top}/LICENSE.txt"
if lic_txt not in names:
    print("MISSING:", lic_txt)
    sys.exit(1)
print(len(names), "entries; required ok; no leaks")
PY

ok "验包通过 → $OUT"

python3 "$ROOT/scripts/sync_dist_materials.py" \
  --version "$VER" \
  --clawhub-zip "$OUT"
ok "已同步 dist/clawhub + dist/skillhub（镜像）与 README 索引"

printf "  大小：%s\n" "$(du -h "$OUT" | cut -f1 | tr -d ' ')"
