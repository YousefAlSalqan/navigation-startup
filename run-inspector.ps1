# Start the built local inspector. The service binds only to 127.0.0.1.
# Pass -Python with an explicit Python 3.12+ executable on other machines.
param([string]$Python, [int]$Port = 8765)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (-not $Python) {
    $candidate = Get-Command python -ErrorAction SilentlyContinue
    if ($candidate -and $candidate.Source -notlike '*\Microsoft\WindowsApps\*') {
        $Python = $candidate.Source
    } else {
        $runtimePattern = Join-Path $env:ProgramFiles 'WindowsApps\OpenAI.CodexPrimaryRuntime*\dependencies\python\python.exe'
        $bundled = Get-ChildItem -Path $runtimePattern -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
        if ($bundled) { $Python = $bundled.FullName }
    }
}
if (-not $Python -or -not (Test-Path -LiteralPath $Python)) {
    throw 'Python not found. Run with -Python followed by an absolute Python 3.12+ executable path.'
}
if (-not (Test-Path -LiteralPath '.local\built\reports.json')) {
    throw 'Real snapshots have not been built. Follow the acquisition and build commands in README.md.'
}
& $Python -m inspector.server --port $Port
exit $LASTEXITCODE
