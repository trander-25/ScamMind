param(
    [int]$Port = 8080,
    [string]$ListenAddress = '127.0.0.1'
)

$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path -Parent $PSScriptRoot
$taskPreviousPythonPath = $env:PYTHONPATH
Push-Location -LiteralPath $taskRoot
try {
    $env:PYTHONPATH = $taskRoot
    if (Test-Path -LiteralPath (Join-Path $taskRoot 'scripts/frontend/node_modules/esbuild')) {
        & node scripts/build_frontend.cjs
        if ($LASTEXITCODE -ne 0) { throw 'Frontend build failed' }
    }
    & uv run --locked --extra product uvicorn apps.api.main:app --host $ListenAddress --port $Port --workers 1 --no-access-log --timeout-graceful-shutdown 110 --limit-concurrency 64 --backlog 128 --timeout-keep-alive 5
    if ($LASTEXITCODE -ne 0) { throw "ScamMind exited with code $LASTEXITCODE" }
}
finally {
    $env:PYTHONPATH = $taskPreviousPythonPath
    Pop-Location
}
