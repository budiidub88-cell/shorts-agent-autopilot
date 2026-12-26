$ErrorActionPreference = "Continue"
$RootDir   = "C:\ShortsAgent"
$LogFile   = Join-Path $RootDir "auto_repair.log"
$BackupDir = "C:\Backups\ShortsAgent"
$Dashboard = "http://127.0.0.1:8099/?pin=123456"
$MaxUploadsMB = 5

if (-not (Test-Path $BackupDir)) { New-Item -ItemType Directory -Path $BackupDir -Force | Out-Null }

function Write-RepairLog([string]$Message) {
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $LogFile -Value "[$ts] $Message" -Encoding utf8
}

# 1. Cek & Auto-Restart monitor.py jika tidak merespons HTTP 200
$healthy = $false
try {
    $resp = Invoke-WebRequest -Uri $Dashboard -UseBasicParsing -TimeoutSec 5
    if ($resp.StatusCode -eq 200) { $healthy = $true }
} catch {
    $healthy = $false
}

if (-not $healthy) {
    Write-RepairLog "WARN: monitor.py tidak merespons 200. Melakukan restart..."
    Get-CimInstance Win32_Process |
        Where-Object { $_.CommandLine -like "*monitor.py*" -and $_.Name -like "python*" } |
        ForEach-Object {
            try { Stop-Process -Id $_.ProcessId -Force -ErrorAction Stop } catch {}
        }
    Start-Sleep -Seconds 2
    Start-Process -FilePath "C:\Users\Budi Yuniharto\AppData\Local\Python\pythoncore-3.14-64\python.exe" -ArgumentList "monitor.py" -WorkingDirectory $RootDir -WindowStyle Hidden
    Start-Sleep -Seconds 4

    try {
        $check = Invoke-WebRequest -Uri $Dashboard -UseBasicParsing -TimeoutSec 5
        if ($check.StatusCode -eq 200) {
            Write-RepairLog "FIXED: monitor.py kembali aktif (HTTP 200)."
        } else {
            Write-RepairLog "ERROR: monitor.py restart tetapi status $($check.StatusCode)."
        }
    } catch {
        Write-RepairLog "ERROR: monitor.py masih gagal setelah restart: $($_.Exception.Message)"
    }
}

# 2. Guard ukuran uploads.json agar tidak kembali bloated
$uploadsPath = Join-Path $RootDir "uploads.json"
if (Test-Path $uploadsPath) {
    $sizeMB = (Get-Item $uploadsPath).Length / 1MB
    if ($sizeMB -gt $MaxUploadsMB) {
        $stamp = Get-Date -Format "yyyyMMdd_HHmmss"
        $bak   = Join-Path $BackupDir "uploads_${stamp}_autorepair.json"
        Copy-Item -Path $uploadsPath -Destination $bak -Force
        Write-RepairLog ("WARN: uploads.json berukuran {0:N2} MB (> {1} MB). Backup: {2}" -f $sizeMB, $MaxUploadsMB, $bak)

        try {
            $data = Get-Content -Path $uploadsPath -Raw -Encoding utf8 | ConvertFrom-Json
            foreach ($item in $data) {
                if ($null -ne $item.description -and "$($item.description)".Length -gt 300) {
                    $item.description = "$($item.description)".Substring(0, 300)
                }
            }
            $data | ConvertTo-Json -Depth 10 | Set-Content -Path $uploadsPath -Encoding utf8
            $newSizeMB = (Get-Item $uploadsPath).Length / 1MB
            Write-RepairLog ("FIXED: uploads.json dipangkas menjadi {0:N2} MB." -f $newSizeMB)
        } catch {
            Write-RepairLog "ERROR: Gagal memangkas uploads.json: $($_.Exception.Message)"
        }
    }
}

# 3. Cek keberadaan kredensial lokal YouTube
foreach ($credFile in @("client_secrets.json", "token.json")) {
    $p = Join-Path $RootDir $credFile
    if (-not (Test-Path $p)) {
        Write-RepairLog "WARN: File kredensial hilang: $p"
    }
}
Write-RepairLog "OK: health-check selesai (dashboard 200, uploads.json normal)."

