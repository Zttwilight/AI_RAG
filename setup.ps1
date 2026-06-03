# RAG MVP 环境初始化脚本 (Windows PowerShell)
# 用法: 在项目根目录执行  .\setup.ps1

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "=== RAG MVP 环境检查 ===" -ForegroundColor Cyan

# 查找 Python（排除 Windows 商店占位符）
function Test-RealPython([string]$exe) {
    if (-not (Test-Path $exe)) { return $false }
    if ($exe -match "WindowsApps") { return $false }
    try {
        $ver = & $exe --version 2>&1
        return ($LASTEXITCODE -eq 0) -and ($ver -match "Python \d")
    } catch { return $false }
}

$pythonCmd = $null
$candidates = @("python", "python3", "py")
foreach ($cmd in $candidates) {
    $resolved = (Get-Command $cmd -ErrorAction SilentlyContinue).Source
    if ($resolved -and (Test-RealPython $resolved)) {
        $pythonCmd = $cmd
        $ver = & $cmd --version 2>&1
        Write-Host "找到 Python: $ver ($resolved)" -ForegroundColor Green
        break
    }
}

# 常见安装路径兜底
if (-not $pythonCmd) {
    $paths = Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe" -ErrorAction SilentlyContinue
    foreach ($p in $paths) {
        if (Test-RealPython $p.FullName) {
            $pythonCmd = $p.FullName
            $ver = & $pythonCmd --version 2>&1
            Write-Host "找到 Python: $ver ($pythonCmd)" -ForegroundColor Green
            break
        }
    }
}

if (-not $pythonCmd) {
    Write-Host ""
    Write-Host "未检测到可用的 Python。" -ForegroundColor Red
    Write-Host ""
    Write-Host "若运行 python --version 没有任何输出，通常是 Windows 商店占位符，不是真 Python。" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "请按以下步骤操作:" -ForegroundColor Cyan
    Write-Host "  1. 设置 -> 应用 -> 高级应用设置 -> 应用执行别名"
    Write-Host "     关闭 [python.exe] 和 [python3.exe] 两个开关"
    Write-Host "  2. 打开 https://www.python.org/downloads/ 安装 Python 3.10+"
    Write-Host "     安装时务必勾选 [Add python.exe to PATH]"
    Write-Host "  3. 完全关闭 PowerShell 后重新打开"
    Write-Host "  4. 再运行: python --version  应显示 Python 3.x.x"
    Write-Host "  5. 最后运行: .\setup.ps1"
    exit 1
}

# 统一使用绝对路径，避免 PATH 问题
if ($pythonCmd -notmatch "\\") {
    $pythonCmd = (Get-Command $pythonCmd).Source
}

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

# 若 .venv 不完整则删除重建
if ((Test-Path ".venv") -and -not (Test-Path $venvPython)) {
    Write-Host "检测到不完整的 .venv，正在删除并重建..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force ".venv"
}

if (-not (Test-Path $venvPython)) {
    Write-Host "创建虚拟环境 .venv ..." -ForegroundColor Yellow
    & "$pythonCmd" -m venv ".venv"
    if (-not (Test-Path $venvPython)) {
        Write-Host "创建虚拟环境失败，请手动执行:" -ForegroundColor Red
        Write-Host "  `"$pythonCmd`" -m venv .venv"
        exit 1
    }
    Write-Host "虚拟环境创建成功" -ForegroundColor Green
} else {
    Write-Host "虚拟环境 .venv 已存在" -ForegroundColor Green
}

Write-Host "安装依赖（首次较慢，需下载 torch 等）..." -ForegroundColor Yellow
& "$venvPython" -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { exit 1 }
& "$venvPython" -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { exit 1 }

if (-not (Test-Path ".env")) {
    # UTF8NoBOM 避免 Windows 记事本编码导致读不到 API Key
    $utf8NoBom = New-Object System.Text.UTF8Encoding $false
    [System.IO.File]::WriteAllText(
        (Join-Path $PSScriptRoot ".env"),
        ([System.IO.File]::ReadAllText((Join-Path $PSScriptRoot ".env.example"))),
        $utf8NoBom
    )
    Write-Host "已创建 .env，请编辑并填入 DASHSCOPE_API_KEY" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=== 安装完成 ===" -ForegroundColor Green
Write-Host "后续命令请使用虚拟环境内的 Python:"
Write-Host "  .\.venv\Scripts\python.exe scripts\ingest.py"
Write-Host "  .\.venv\Scripts\python.exe -m streamlit run streamlit_app.py"
Write-Host ""
Write-Host "或先激活环境再运行:"
Write-Host "  .\.venv\Scripts\Activate.ps1"
Write-Host "  python scripts\ingest.py"
Write-Host "  streamlit run streamlit_app.py"
