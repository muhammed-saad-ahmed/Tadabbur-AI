$ErrorActionPreference = "Stop"
Write-Host "Tadabbur AI - safe GitHub update" -ForegroundColor Cyan
if (-not (Test-Path ".git")) { Write-Host "Run this script from your existing Tadabbur-AI repository folder." -ForegroundColor Red; exit 1 }
if (-not (Test-Path "requirements.txt")) { Write-Host "requirements.txt is missing. Copy all ZIP contents into this folder first." -ForegroundColor Red; exit 1 }
if (Test-Path "tatus") { Remove-Item "tatus" -Force }

# Scan tracked files for a Groq key pattern without printing any matching value.
$prefix = 'g' + 'sk_'
$tracked = git ls-files
foreach ($file in $tracked) {
    if (Test-Path -LiteralPath $file -PathType Leaf) {
        $content = Get-Content -LiteralPath $file -Raw -ErrorAction SilentlyContinue
        if ($content -match ([regex]::Escape($prefix) + '[A-Za-z0-9_-]{20,}')) {
            Write-Host "A possible Groq API key remains in tracked file: $file" -ForegroundColor Red
            Write-Host "Remove it from source files. Keep it only in the ignored .env or Streamlit Cloud Secrets." -ForegroundColor Yellow
            exit 1
        }
    }
}

git add -A
$staged = git diff --cached --name-only
if ($staged -contains ".env" -or $staged -contains ".streamlit/secrets.toml") {
    Write-Host "A secrets file is staged. Aborting." -ForegroundColor Red
    git reset -- .env .streamlit/secrets.toml
    exit 1
}
Write-Host "Staged changes:" -ForegroundColor Green
git diff --cached --name-status
$answer = Read-Host "If this list is correct and contains no secrets, type PUSH"
if ($answer -ne "PUSH") { Write-Host "Cancelled. Nothing was pushed." -ForegroundColor Yellow; exit 0 }

git commit --amend --no-edit
if ($LASTEXITCODE -ne 0) { throw "Commit amend failed." }
git remote set-url origin "https://github.com/muhammed-saad-ahmed/Tadabbur-AI.git"
if ($LASTEXITCODE -ne 0) { throw "Could not update remote URL." }
git push origin main
if ($LASTEXITCODE -ne 0) { throw "Push failed. Do not bypass GitHub secret protection." }
Write-Host "SUCCESS: Tadabbur AI pushed to GitHub." -ForegroundColor Green
