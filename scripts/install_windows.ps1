<#
.SYNOPSIS
  Windows installer for lightroom-classic-mcp (experimental).
.DESCRIPTION
  1. Installs the Lightroom plugin into %APPDATA%\Adobe\Lightroom\Modules
     (Lightroom Classic auto-loads plugins from there on startup).
  2. Creates .venv in the repo and installs the MCP server into it.
  3. Prints the MCP client config needed to register the server.
  Restart Lightroom Classic afterwards so it loads the plugin.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\install_windows.ps1
#>
param([string]$Python = "python")
$ErrorActionPreference = "Stop"

$repo = Split-Path -Parent $PSScriptRoot
$pluginName = "LightroomMCPCustom.lrplugin"
$modules = Join-Path $env:APPDATA "Adobe\Lightroom\Modules"
New-Item -ItemType Directory -Force $modules | Out-Null
$target = Join-Path $modules $pluginName
if (Test-Path $target) { Remove-Item $target -Recurse -Force }
Copy-Item (Join-Path $repo "plugin\$pluginName") $modules -Recurse
Write-Host "Plugin installed: $target"

$venv = Join-Path $repo ".venv"
& $Python -m venv $venv
if ($LASTEXITCODE) { throw "Creating the virtual environment failed (is Python 3.10+ on PATH?)" }
& "$venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
& "$venv\Scripts\python.exe" -m pip install --quiet -e $repo
if ($LASTEXITCODE) { throw "pip install failed" }
$exe = Join-Path $venv "Scripts\lightroom-classic-mcp.exe"
Write-Host "Server installed: $exe"

$config = @{ mcpServers = @{ "lightroom-classic" = @{ command = $exe; args = @() } } } | ConvertTo-Json -Depth 5
Write-Host "`nClaude Desktop: add to %APPDATA%\Claude\claude_desktop_config.json`n$config"
Write-Host "`nClaude Code:    claude mcp add lightroom-classic -- `"$exe`""
Write-Host "`nRestart Lightroom Classic so it loads the plugin, and keep it open while using the server."
