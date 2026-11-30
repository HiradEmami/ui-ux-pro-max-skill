# HISTORICAL: this script belongs to milestone m943717d3 and is kept as a record.
# It needs the prepared .temp/m943717d3/artifacts/node-clients folder, which no
# longer exists, so it cannot run as it stands. docs/architecture.md has the
# current invocations for the Node baselines.
param(
  [Parameter(Mandatory)][string]$Run,
  [string]$Browser = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  [string]$Bash = ''
)

$ErrorActionPreference = 'Stop'
if ($Run -notmatch '^[a-zA-Z0-9-]+$') { throw 'Use a simple name for the verification run.' }
$refactorRoot = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$refactorPhase = Join-Path $refactorRoot '.temp/m943717d3'
$refactorClients = Join-Path $refactorPhase 'artifacts/node-clients'
$refactorEvidence = Join-Path $refactorPhase 'test-evidence'
$refactorCli = Join-Path $refactorClients 'cli'
$refactorGallery = Join-Path $refactorClients 'gallery'
$refactorStack = Join-Path $refactorClients 'stack'
if (!$Bash) {
  $refactorGit = (Get-Command git.exe -ErrorAction Stop).Source
  $Bash = Join-Path (Split-Path -Parent (Split-Path -Parent $refactorGit)) 'bin/bash.exe'
}
foreach ($refactorRequired in @(
  $Browser, $Bash, (Join-Path $refactorCli 'dist/index.js'),
  (Join-Path $refactorCli 'node_modules/playwright/index.mjs'),
  (Join-Path $refactorGallery 'node_modules/typescript/bin/tsc'), $refactorStack
)) {
  if (!(Test-Path -LiteralPath $refactorRequired)) { throw "Missing baseline input $refactorRequired." }
}

$env:TEMP = Join-Path $refactorPhase 'tmp'
$env:TMP = $env:TEMP
$env:TMPDIR = $env:TEMP
$env:npm_config_cache = Join-Path $refactorPhase 'cache/npm'
$env:NEXT_TELEMETRY_DISABLED = '1'
$env:UIPRO_REFACTOR_GALLERY_ROOT = $refactorGallery
$env:UIPRO_REFACTOR_PLAYWRIGHT_PATH = Join-Path $refactorCli 'node_modules/playwright/index.mjs'
$env:UIPRO_BASELINE_BROWSER = $Browser
$env:PW_EXECUTABLE_PATH = $Browser
$env:UIPRO_REFACTOR_BASH = $Bash
$env:UIPRO_REFACTOR_STACK_ROOT = $refactorStack
$cliFixtures = Join-Path $refactorCli 'tests/fixtures'
New-Item -ItemType Directory -Force -Path $cliFixtures,$env:TEMP,$refactorEvidence | Out-Null
foreach ($name in @('refactor-cli-baseline.json', 'refactor-cli-probe.mjs')) {
  Copy-Item -LiteralPath (Join-Path $refactorRoot "cli/tests/fixtures/$name") -Destination $cliFixtures
}
Copy-Item -LiteralPath (Join-Path $refactorRoot 'cli/tests/e2e/refactor-cli-baseline.spec.ts') -Destination (Join-Path $refactorCli 'tests/e2e')
Copy-Item -LiteralPath (Join-Path $refactorRoot 'gallery/lib/parseStyles.test.ts') -Destination (Join-Path $refactorGallery 'lib/parseStyles.test.ts')

function Invoke-Baseline([string]$Directory, [string]$Name, [string[]]$Command) {
  Push-Location $Directory
  try {
    & node @Command 2>&1 | Tee-Object -FilePath (Join-Path $refactorEvidence "node-$Name-run-$Run.txt")
    if ($LASTEXITCODE -ne 0) { throw "Node baseline test $Name exited $LASTEXITCODE." }
  } finally { Pop-Location }
}

Invoke-Baseline $refactorCli 'cli' @(
  'node_modules/playwright/cli.js', 'test', 'tests/e2e/refactor-cli-baseline.spec.ts',
  '--workers', '1', '--reporter', 'line', '--output', (Join-Path $refactorClients "cli-contract-runs-$Run")
)
Invoke-Baseline $refactorGallery 'gallery-compile' @('node_modules/typescript/bin/tsc', '-p', 'tsconfig.test.json')
Invoke-Baseline $refactorGallery 'gallery-data' @('--test', '--test-name-pattern', 'release baseline', '.test-dist/lib/parseStyles.test.js')
Invoke-Baseline $refactorRoot 'gallery-browser' @('--test', 'gallery/tests/refactor-browser-baseline.test.mjs')
Invoke-Baseline $refactorRoot 'stack' @('--test', 'stack/tests/refactor-stack-baseline.test.mjs')
