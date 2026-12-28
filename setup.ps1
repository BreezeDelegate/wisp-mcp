$ErrorActionPreference = "Stop"

# Native programs do not stop a PowerShell script when they fail, so check every exit code.
function Invoke-Checked {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed ($LASTEXITCODE): $Program $($Arguments -join ' ')"
    }
}

if (Get-Command py -ErrorAction SilentlyContinue) {
    $python = "py"
    $pythonArgs = @("-3")
} else {
    Get-Command python -ErrorAction Stop | Out-Null
    $python = "python"
    $pythonArgs = @()
}

Invoke-Checked $python ($pythonArgs + @("-c", "import sys; sys.exit(sys.version_info < (3, 11) and 'Python 3.11 or newer is required.')"))

$base = Join-Path $env:LOCALAPPDATA "wisp-mcp"
$venv = Join-Path $base "venv"
New-Item -ItemType Directory -Force -Path $base | Out-Null
Invoke-Checked $python ($pythonArgs + @("-m", "venv", $venv))
$pythonExe = Join-Path $venv "Scripts\python.exe"
$wispExe = Join-Path $venv "Scripts\wisp-mcp.exe"
Invoke-Checked $pythonExe @("-m", "pip", "install", "--upgrade", "pip")
Invoke-Checked $pythonExe @("-m", "pip", "install", $PSScriptRoot)
Invoke-Checked $wispExe @("init")
Invoke-Checked $wispExe @("doctor")
Write-Host ""
Write-Host "Installed executable:"
Write-Host $wispExe
Write-Host ""
Write-Host "Use this command in a local MCP client:"
Write-Host "$wispExe stdio"
