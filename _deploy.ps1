# AtomicLithosphere → Porkbun FTP deploy
# Usage: pwsh -File _deploy.ps1
# Prerequisite: Enable "Web Hosting" for atomiclithosphere.com in Porkbun dashboard
#               and set the FTP password below.

$FTP_HOST = "pixie-ss1-ftp.porkbun.com"
$FTP_USER = "atomiclithosphere.com"
$FTP_PASS = $env:ATOMICLITHOSPHERE_FTP_PASS
if (-not $FTP_PASS) { Write-Error "ATOMICLITHOSPHERE_FTP_PASS not set in environment"; exit 1 }

$dir = Split-Path -Parent $MyInvocation.MyCommand.Path

$files = @(
    @{ local = "$dir\index.html";              remote = "index.html" }
    @{ local = "$dir\explore.html";            remote = "explore.html" }
    @{ local = "$dir\assets\inner-core.svg";   remote = "assets/inner-core.svg" }
    @{ local = "$dir\assets\main-page.svg";    remote = "assets/main-page.svg" }
    @{ local = "$dir\assets\brit-ency.png";    remote = "assets/brit-ency.png" }
)

# Create assets dir on server
cmd /c "curl --ftp-pasv --ftp-create-dirs -Q ""MKD assets"" ""ftp://$FTP_HOST/"" --user ""${FTP_USER}:${FTP_PASS}"" -s -o nul 2>nul"

foreach ($f in $files) {
    Write-Host "Uploading $($f.remote)..." -NoNewline
    $result = cmd /c "curl --ftp-pasv -T ""$($f.local)"" ""ftp://$FTP_HOST/$($f.remote)"" --user ""${FTP_USER}:${FTP_PASS}"" -s -w ""%{http_code}"" -o nul 2>&1"
    if ($LASTEXITCODE -eq 0) { Write-Host " OK" -ForegroundColor Green }
    else { Write-Host " FAIL ($result)" -ForegroundColor Red }
}

Write-Host "`nDone. Visit https://atomiclithosphere.com" -ForegroundColor Cyan
