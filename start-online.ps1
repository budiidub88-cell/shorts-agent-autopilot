$WorkDir = "C:\ShortsAgent"
$LogFile = "$WorkDir\tunnel.log"
$UrlFile = "$WorkDir\online_url.txt"

$PortOpen = Get-NetTCPConnection -LocalPort 8099 -State Listen -ErrorAction SilentlyContinue
if (-not $PortOpen) {
    Start-Process -FilePath "python" -ArgumentList "$WorkDir\monitor.py" -WorkingDirectory $WorkDir -WindowStyle Hidden
    Start-Sleep -Seconds 2
}

Get-Process cloudflared -ErrorAction SilentlyContinue | Stop-Process -Force
if (Test-Path $LogFile) { Remove-Item $LogFile -Force }

$CfExe = (Get-Command cloudflared -ErrorAction SilentlyContinue).Source
if (-not $CfExe) {
    $CfExe = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Cloudflare.cloudflared*\cloudflared.exe" -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $CfExe) { throw "cloudflared.exe tidak ditemukan. Install ulang via: winget install Cloudflare.cloudflared" }

Start-Process -FilePath $CfExe -ArgumentList "tunnel --protocol http2 --url http://127.0.0.1:8099" -RedirectStandardError $LogFile -WindowStyle Hidden

Write-Host "Menunggu URL HTTPS publik dari Cloudflare Tunnel (HTTP/2)..." -ForegroundColor Yellow
$PublicUrl = $null
for ($i = 0; $i -lt 25; $i++) {
    Start-Sleep -Seconds 1
    if (Test-Path $LogFile) {
        $LogText = Get-Content $LogFile -Raw -ErrorAction SilentlyContinue
        if ($LogText -match '(https://[a-z0-9-]+\.trycloudflare\.com)') {
            $PublicUrl = "$($Matches[1])/?pin=123456"
            break
        }
    }
}

if ($PublicUrl) {
    $PublicUrl | Set-Content -Path $UrlFile -Encoding UTF8
    Write-Host "`n=== AKSES ONLINE AKTIF ===" -ForegroundColor Green
    Write-Host "URL Dashboard : $PublicUrl" -ForegroundColor Cyan
    Write-Host "Tersimpan di  : $UrlFile" -ForegroundColor DarkGray
} else {
    Write-Host "Gagal menangkap URL otomatis. Log terakhir:" -ForegroundColor Red
    if (Test-Path $LogFile) { Get-Content $LogFile -Tail 15 }
}
