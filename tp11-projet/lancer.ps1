param(
    [Parameter(Mandatory)]
    [ValidateSet('api', 'flask', 'django', 'flutter')]
    [string]$Service,

    [ValidateSet(8081, 8082)]
    [int]$PortFlutter = 8082
)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if ($Service -eq 'flutter') {
    Set-Location app_fraude
    flutter --no-version-check run -d chrome --web-port $PortFlutter
    exit $LASTEXITCODE
}

$python = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
if (!(Test-Path -LiteralPath $python)) {
    $python = Join-Path $PSScriptRoot '../tp10-api/.venv/Scripts/python.exe'
    if (!(Test-Path -LiteralPath $python) -or !(Test-Path -LiteralPath '.deps/django')) {
        throw "Installez les dependances du TP11 comme indique dans le README."
    }
    $env:PYTHONPATH = (Resolve-Path .deps).Path
}
& $python preparer.py
if ($LASTEXITCODE) { exit $LASTEXITCODE }

switch ($Service) {
    'api' {
        Set-Location api
        & $python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --env-file .env
    }
    'flask' {
        & $python -m flask --app web_flask.app run --host 127.0.0.1 --port 5000
    }
    'django' {
        & $python web_django/manage.py migrate
        if ($LASTEXITCODE) { exit $LASTEXITCODE }
        & $python web_django/manage.py runserver 127.0.0.1:8080 --insecure
    }
}
exit $LASTEXITCODE
