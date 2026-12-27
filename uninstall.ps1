<#
.SYNOPSIS
  Habit-Evolver safe Windows PowerShell uninstaller.
  Preserves ~/.habit-evolver user memory by default unless -PurgeData is passed.
#>

[CmdletBinding()]
param(
  [switch]$PurgeData,
  [string]$MemoryDir = ""
)

$ErrorActionPreference = "Continue"
$HomeDir = $env:USERPROFILE
if (-not $MemoryDir) {
  $MemoryDir = if ($env:HABIT_EVOLVER_DIR) { $env:HABIT_EVOLVER_DIR } else { Join-Path $HomeDir ".habit-evolver" }
}

$CanonicalDir = Join-Path $HomeDir ".agents\skills\habit-evolver"
$CliPath = Join-Path $CanonicalDir "scripts\habit_evolver.py"

if (Test-Path $CliPath) {
  foreach ($cand in @("python3", "python", "py")) {
    if (Get-Command $cand -ErrorAction SilentlyContinue) {
      $prefix = if ($cand -eq "py") { @("-3") } else { @() }
      & $cand @prefix $CliPath uninstall-schedule 2>$null | Out-Null
      & $cand @prefix $CliPath uninstall-hooks 2>$null | Out-Null
      break
    }
  }
}

$RemovePaths = @(
  (Join-Path $HomeDir ".gemini\config\skills\habit-evolver"),
  (Join-Path $HomeDir ".gemini\skills\habit-evolver"),
  (Join-Path $HomeDir ".claude\skills\habit-evolver"),
  (Join-Path $HomeDir ".cursor\skills\habit-evolver"),
  (Join-Path $HomeDir ".codeium\windsurf\skills\habit-evolver"),
  (Join-Path $HomeDir ".gemini\config\rules\habit-evolver.md"),
  (Join-Path $HomeDir ".cursor\rules\habit-evolver.mdc"),
  $CanonicalDir
)

foreach ($p in $RemovePaths) {
  if (Test-Path $p) {
    Remove-Item -Recurse -Force $p -ErrorAction SilentlyContinue
    Write-Host "[OK] Removed $p"
  }
}

if ($PurgeData) {
  if (Test-Path $MemoryDir) {
    Remove-Item -Recurse -Force $MemoryDir -ErrorAction SilentlyContinue
    Write-Host "[OK] Purged local memory directory: $MemoryDir"
  }
} else {
  Write-Host "[KEEP] Your personal habit memory was preserved at: $MemoryDir"
}
