param(
  [Parameter(Mandatory=$false)]
  [string]$Target = ".",
  [switch]$SkipImpeccable
)

$ErrorActionPreference = "Stop"
$Bundle = Split-Path -Parent $MyInvocation.MyCommand.Path
$Target = (Resolve-Path $Target).Path

Write-Host "Installing Autonomous Product Factory v2.3 Codex Edition into $Target"

if (-not $SkipImpeccable) {
  if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python 3 was not found."
  }
  Write-Host "Installing/updating Impeccable for Codex from public npm registry..."
  & python (Join-Path $Bundle "install-impeccable-latest.py") --target $Target
  if ($LASTEXITCODE -ne 0) { throw "Impeccable installation failed." }
}

$srcSkill = Join-Path $Bundle ".agents\skills\autonomous-product-factory"
$dstSkill = Join-Path $Target ".agents\skills\autonomous-product-factory"
$srcAgents = Join-Path $Bundle ".codex\agents"
$dstAgents = Join-Path $Target ".codex\agents"

New-Item -ItemType Directory -Force -Path (Split-Path $dstSkill) | Out-Null
New-Item -ItemType Directory -Force -Path $dstAgents | Out-Null

$bundleResolved = (Resolve-Path $Bundle).Path.TrimEnd('\')
$targetResolved = (Resolve-Path $Target).Path.TrimEnd('\')
$inPlace = $bundleResolved -ieq $targetResolved

if ($inPlace) {
  Write-Host "Bundle is already extracted in the target project; using in-place installation."
  if (-not (Test-Path (Join-Path $dstSkill "SKILL.md"))) {
    throw "In-place Product Factory skill is missing."
  }
} else {
  if (Test-Path $dstSkill) {
    Write-Host "Refreshing existing Product Factory skill..."
    Remove-Item -Recurse -Force $dstSkill
  }
  Copy-Item -Recurse $srcSkill $dstSkill
  Get-ChildItem $srcAgents -Filter *.toml | ForEach-Object {
    Copy-Item -Force $_.FullName (Join-Path $dstAgents $_.Name)
  }
}

# If in-place, custom agents are already present in .codex/agents.
if (-not $inPlace) {
  Write-Host "Installed Product Factory custom agents."
}

# Codex config: create only if absent; otherwise never overwrite.
$configPath = Join-Path $Target ".codex\config.toml"
if (-not (Test-Path $configPath)) {
  New-Item -ItemType Directory -Force -Path (Split-Path $configPath) | Out-Null
  Copy-Item (Join-Path $Bundle ".codex\config.example.toml") $configPath
  Write-Host "Created .codex\config.toml"
} else {
  Write-Host "Existing .codex\config.toml left unchanged."
  Write-Host "Ensure its [agents] section enables multi-agent and sets max_concurrent_threads_per_session as desired."
}

$agentsMd = Join-Path $Target "AGENTS.md"
if (-not (Test-Path $agentsMd)) {
  Copy-Item (Join-Path $Bundle "AGENTS.product-factory.md") $agentsMd
  Write-Host "Created AGENTS.md"
} else {
  Write-Host "Existing AGENTS.md left unchanged. Merge AGENTS.product-factory.md if desired."
}

Write-Host "Validating bundle..."
& python (Join-Path $dstSkill "scripts\validate_bundle.py") $Target
if ($LASTEXITCODE -ne 0) { throw "Bundle validation failed." }

if (-not $SkipImpeccable) {
  & python (Join-Path $dstSkill "scripts\check_impeccable.py") $Target
}

Write-Host ""
Write-Host "Installation complete."
Write-Host "Restart Codex if it was open."
Write-Host "In Codex run /hooks and approve the Impeccable project hook."
Write-Host "Then invoke via /skills or mention `$autonomous-product-factory."
