<#
.SYNOPSIS
  Habit-Evolver native Windows PowerShell one-click installer (zero admin required, zero third-party Python dependencies).

.EXAMPLE
  .\install.ps1 -Preset auto -WithRule -WithHooks -Schedule "23:30"
#>

[CmdletBinding()]
param(
  [ValidateSet("auto", "general", "academic-research", "business-finance", "finance-primary-market", "product-engineering", "legal-consulting", "content-teaching")]
  [string]$Preset = "auto",
  [switch]$WithRule,
  [switch]$WithHooks,
  [string]$Clients = "auto",
  [string]$Schedule = "",
  [string]$MemoryDir = ""
)

$ErrorActionPreference = "Stop"

function Resolve-PythonCommand {
  foreach ($cand in @("python3", "python", "py")) {
    $cmd = Get-Command $cand -ErrorAction SilentlyContinue
    if ($null -eq $cmd) { continue }
    $verArgs = if ($cand -eq "py") { @("-3", "-c", "import sys; print(f'{sys.version_info[0]}.{sys.version_info[1]}')") } else { @("-c", "import sys; print(f'{sys.version_info[0]}.{sys.version_info[1]}')") }
    try {
      $ver = (& $cand @verArgs 2>$null).Trim()
      if ($ver -match '^(\d+)\.(\d+)$') {
        $maj = [int]$Matches[1]; $min = [int]$Matches[2]
        if ($maj -gt 3 -or ($maj -eq 3 -and $min -ge 10)) {
          return @{ Exe = $cand; Prefix = $(if ($cand -eq "py") { @("-3") } else { @() }); Version = $ver }
        }
      }
    } catch {}
  }
  throw "Python 3.10+ is required. Please install Python 3.10+ from https://www.python.org/downloads/ and re-run."
}

$py = Resolve-PythonCommand
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$HomeDir = $env:USERPROFILE
if (-not $MemoryDir) {
  $MemoryDir = if ($env:HABIT_EVOLVER_DIR) { $env:HABIT_EVOLVER_DIR } else { Join-Path $HomeDir ".habit-evolver" }
}

# 1. Install canonical skill copy into ~/.agents/skills/habit-evolver
$CanonicalDir = Join-Path $HomeDir ".agents\skills\habit-evolver"
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $CanonicalDir) | Out-Null
if (Test-Path $CanonicalDir) { Remove-Item -Recurse -Force $CanonicalDir }
Copy-Item -Recurse -Force (Join-Path $ScriptDir "skill") $CanonicalDir
Write-Host "[OK] Installed canonical skill -> $CanonicalDir (Python $($py.Version))"

# 2. Link (Windows Junction, falling back cleanly to directory copy) into detected AI client skill directories
$LinkTargets = @(
  (Join-Path $HomeDir ".gemini\config\skills"),
  (Join-Path $HomeDir ".gemini\skills"),
  (Join-Path $HomeDir ".claude\skills"),
  (Join-Path $HomeDir ".cursor\skills"),
  (Join-Path $HomeDir ".codeium\windsurf\skills")
)

foreach ($TargetRoot in $LinkTargets) {
  $ParentDir = Split-Path -Parent $TargetRoot
  $AlwaysEnsure = ($TargetRoot -eq (Join-Path $HomeDir ".gemini\config\skills"))
  if ((Test-Path $ParentDir) -or $AlwaysEnsure) {
    New-Item -ItemType Directory -Force -Path $TargetRoot | Out-Null
    $LinkPath = Join-Path $TargetRoot "habit-evolver"
    if (Test-Path $LinkPath) { Remove-Item -Recurse -Force $LinkPath }
    try {
      New-Item -ItemType Junction -Path $LinkPath -Target $CanonicalDir -ErrorAction Stop | Out-Null
      Write-Host "[OK] Linked skill (junction) -> $LinkPath"
    } catch {
      Copy-Item -Recurse -Force $CanonicalDir $LinkPath
      Write-Host "[OK] Synced skill copy -> $LinkPath"
    }
  }
}

$CliPath = Join-Path $CanonicalDir "scripts\habit_evolver.py"

# 3. Install Antigravity always-on rule & optional cross-client native hooks (Cursor .mdc, Claude Code Hook, Codex AGENTS.md)
if ($WithHooks) {
  [string[]]$ClientList = @($Clients -split '[,\s]+' | Where-Object { $_ })
  $hookArgs = @() + $py.Prefix + @($CliPath, "--memory-dir", $MemoryDir, "install-hooks", "--clients") + $ClientList + @("--rules-dir", (Join-Path $ScriptDir "rules"))
  & $py.Exe @hookArgs
} elseif ($WithRule) {
  $ruleArgs = @() + $py.Prefix + @($CliPath, "--memory-dir", $MemoryDir, "install-hooks", "--clients", "antigravity", "--rules-dir", (Join-Path $ScriptDir "rules"))
  & $py.Exe @ruleArgs
}

# 4. Initialize adaptive local memory store
$initArgs = @() + $py.Prefix + @($CliPath, "--memory-dir", $MemoryDir, "init", "--preset", $Preset)
& $py.Exe @initArgs

# 5. Optional: register Windows Task Scheduler daily mining job (no admin needed for current user)
if ($Schedule -match '^(\d{1,2}):(\d{2})$') {
  $Hour = [int]$Matches[1]
  $Minute = [int]$Matches[2]
  $schArgs = @() + $py.Prefix + @($CliPath, "--memory-dir", $MemoryDir, "install-schedule", "--hour", "$Hour", "--minute", "$Minute")
  & $py.Exe @schArgs
}

Write-Host ""
Write-Host "Habit-Evolver installation complete on Windows!"
Write-Host "  Local memory file : $(Join-Path $MemoryDir 'work_habits.md')"
Write-Host "  Skill location    : $(Join-Path $CanonicalDir 'SKILL.md')"
Write-Host "  Check status      : $($py.Exe) `"$CliPath`" status"
