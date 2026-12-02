<#
hekouwang · Install paid Typora theme pack (Windows)

Usage:
  1) From the public Lite repo:
       .\scripts\unlock-windows.ps1 ~\Downloads\hekouwang-typora-theme-skill-2.0.4-paid.zip
  2) From an unpacked SkillPay zip (package root):
       .\unlock-windows.ps1
       # or: .\scripts\unlock-windows.ps1

No network, no unlock codes. Validates zip integrity, then copies V1/V2 Pro/V3–V6
CSS (light + dark) into the Typora themes folder. Install free V2 first with
install-windows.ps1 if needed.
#>
[CmdletBinding()]
param(
  [Parameter(Position = 0)]
  [string]$Zip = '',
  [string]$ThemeDir = (Join-Path $env:APPDATA 'Typora\themes'),
  [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$scriptDir = $PSScriptRoot
$paidVariants = @(
  'hekouwang-v1', 'hekouwang-v1-dark',
  'hekouwang-v2-pro', 'hekouwang-v2-pro-dark',
  'hekouwang-v3', 'hekouwang-v3-dark',
  'hekouwang-v4', 'hekouwang-v4-dark',
  'hekouwang-v5', 'hekouwang-v5-dark',
  'hekouwang-v6', 'hekouwang-v6-dark'
)
$markerRel = 'theme\hekouwang-v1.css'
$buyUrl = 'https://huiyonghkw.github.io/hekouwang-typora-theme-lite-skill/#buy'
$siteUrl = 'https://huiyonghkw.github.io/hekouwang-typora-theme-lite-skill/'
$skillpayUrl = 'https://skillpay.alipay.com/shelf/product?productId=P0806000213890180&merchantCode=huiyonghkw'

function Write-Ok([string]$Message) { Write-Host "  ✓ $Message" -ForegroundColor Green }
function Write-Bad([string]$Message) { Write-Host "  ✗ $Message" -ForegroundColor Red }
function Write-Dim([string]$Message) { Write-Host "  · $Message" -ForegroundColor DarkGray }

function Resolve-PackRootFromDir([string]$Candidate) {
  $direct = Join-Path $Candidate $markerRel
  if (Test-Path -LiteralPath $direct -PathType Leaf) { return $Candidate }
  $nested = Get-ChildItem -LiteralPath $Candidate -Recurse -File -Filter 'hekouwang-v1.css' -ErrorAction SilentlyContinue |
    Where-Object { $_.Directory.Name -eq 'theme' } |
    Select-Object -First 1
  if ($null -ne $nested) {
    return $nested.Directory.Parent.FullName
  }
  return $null
}

Write-Host 'hekouwang · unlock paid pack (Windows)'
Write-Host '────────────────────────────────────────'

$cleanup = $null
$packRoot = $null

if ($Zip) {
  if (-not (Test-Path -LiteralPath $Zip -PathType Leaf)) {
    Write-Bad "找不到文件：$Zip"
    exit 1
  }
  Write-Ok ("zip " + (Get-Item -LiteralPath $Zip).Length + " bytes")
  Add-Type -AssemblyName System.IO.Compression.FileSystem
  try {
    $zipFile = [System.IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath $Zip))
  } catch {
    Write-Bad 'zip 损坏或无法打开（网盘/微信传输常见）。请重新下载后再试。'
    exit 1
  }
  $hasMarker = $false
  foreach ($entry in $zipFile.Entries) {
    $name = $entry.FullName.Replace('/', '\')
    if ($name -eq $markerRel -or $name.EndsWith('\' + $markerRel)) {
      $hasMarker = $true
      break
    }
  }
  $zipFile.Dispose()
  if (-not $hasMarker) {
    Write-Bad "这不是付费主题包（缺少 theme/hekouwang-v1.css）"
    Write-Dim "购买与交付：$buyUrl"
    exit 1
  }
  Write-Ok '确认是付费包（含 theme/hekouwang-v1.css）'
  $work = Join-Path ([System.IO.Path]::GetTempPath()) ("hkw-typora-pack-" + [guid]::NewGuid().ToString('N'))
  New-Item -ItemType Directory -Path $work | Out-Null
  $cleanup = $work
  [System.IO.Compression.ZipFile]::ExtractToDirectory((Resolve-Path -LiteralPath $Zip), $work)
  $packRoot = Resolve-PackRootFromDir $work
  if (-not $packRoot) {
    Write-Bad '解压后找不到 theme/hekouwang-v1.css'
    Remove-Item -LiteralPath $cleanup -Recurse -Force -ErrorAction SilentlyContinue
    exit 1
  }
} else {
  # Unpacked package root: script next to theme\, or scripts\unlock-windows.ps1
  foreach ($candidate in @($scriptDir, (Split-Path -Parent $scriptDir))) {
    $found = Resolve-PackRootFromDir $candidate
    if ($found) { $packRoot = $found; break }
  }
  if (-not $packRoot) {
    Write-Host '用法：'
    Write-Host '  .\scripts\unlock-windows.ps1 ~\Downloads\hekouwang-typora-theme-skill-<version>-paid.zip'
    Write-Host '  # 或在付费包解压目录里：.\unlock-windows.ps1'
    Write-Dim "购买：$buyUrl"
    exit 1
  }
  Write-Ok "使用已解压目录：$packRoot"
}

if (-not (Test-Path -LiteralPath $ThemeDir -PathType Container)) {
  Write-Bad "找不到 Typora 主题目录：$ThemeDir"
  Write-Dim '请先安装 Typora，或 Preferences → Open Theme Folder 核对路径'
  if ($cleanup) { Remove-Item -LiteralPath $cleanup -Recurse -Force -ErrorAction SilentlyContinue }
  exit 1
}
Write-Ok 'Typora 主题目录就绪'

$missing = $false
foreach ($variant in $paidVariants) {
  $src = Join-Path $packRoot "theme\$variant.css"
  if (-not (Test-Path -LiteralPath $src -PathType Leaf)) {
    Write-Bad "缺 theme\$variant.css"
    $missing = $true
  }
}
if ($missing) {
  if ($cleanup) { Remove-Item -LiteralPath $cleanup -Recurse -Force -ErrorAction SilentlyContinue }
  exit 1
}
Write-Ok ("付费 CSS {0} 份齐全（V1/V2 Pro/V3–V6 × 浅深）" -f $paidVariants.Count)

if ($DryRun) {
  Write-Host ''
  Write-Host 'dry-run · 将拷贝到：'
  foreach ($variant in $paidVariants) {
    Write-Dim (Join-Path $ThemeDir "$variant.css")
  }
  if ($cleanup) { Remove-Item -LiteralPath $cleanup -Recurse -Force -ErrorAction SilentlyContinue }
  exit 0
}

$failed = $false
foreach ($variant in $paidVariants) {
  $src = Join-Path $packRoot "theme\$variant.css"
  $dst = Join-Path $ThemeDir "$variant.css"
  try {
    Copy-Item -LiteralPath $src -Destination $dst -Force
    Write-Ok "installed $variant.css"
  } catch {
    Write-Bad "failed to copy $variant.css"
    $failed = $true
  }
}

# Bundle Inter fonts when present in the pack
$fontSource = Join-Path $packRoot 'theme\hekouwang\fonts'
$fontTarget = Join-Path $ThemeDir 'hekouwang\fonts'
if (Test-Path -LiteralPath $fontSource -PathType Container) {
  New-Item -ItemType Directory -Force -Path $fontTarget | Out-Null
  $binaries = 0
  Get-ChildItem -LiteralPath $fontSource -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $fontTarget -Force
    if (@('.woff2', '.woff', '.otf', '.ttf') -contains $_.Extension.ToLowerInvariant()) {
      $binaries++
    }
  }
  if ($binaries -gt 0) {
    Write-Ok "installed $binaries bundled Inter font binary(ies)"
  }
}

if ($failed) {
  if ($cleanup) { Remove-Item -LiteralPath $cleanup -Recurse -Force -ErrorAction SilentlyContinue }
  Write-Bad '安装未完成，请检查主题目录权限后重试'
  exit 1
}

if ($cleanup) { Remove-Item -LiteralPath $cleanup -Recurse -Force -ErrorAction SilentlyContinue }

Write-Host '────────────────────────────────────────'
Write-Host '  Done. Quit Typora completely and reopen.'
Write-Host '  Themes menu · Pack：'
Write-Host '    • Hekouwang V1 / V2 Pro / V3–V6  (+ Dark)'
Write-Host '  Free V2（若还没装）：.\scripts\install-windows.ps1 -FreeOnly'
Write-Host "  图文安装手册：${siteUrl}#unlock"
Write-Host "  购买（SkillPay）：$skillpayUrl"
Write-Host '  售后邮件：huiyonghkw@gmail.com'
