$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env. Open it and set BOT_TOKEN before running again."
    exit 1
}

$envText = Get-Content -Raw ".env"
if ($envText -match "BOT_TOKEN=PUT_NEW_BOT_TOKEN_HERE" -or $envText -match "BOT_TOKEN=\s*(\r?\n|$)") {
    Write-Host "Please put your regenerated BotFather token in .env first."
    exit 1
}

docker compose up --build

