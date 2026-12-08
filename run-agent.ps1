$ErrorActionPreference = "Stop"
$WorkDir     = "C:\ShortsAgent"
$PixabayKey  = "16895671-ce7f213edd92dd09f783e9860"
$HistoryFile = "$WorkDir\history.json"

# --- INISIALISASI RIWAYAT ANTI-DUPLIKAT ---
if (Test-Path $HistoryFile) {
    $History = Get-Content $HistoryFile -Raw | ConvertFrom-Json
    # Pastikan properti berupa array
    $PastTitles   = @($History.titles)
    $UsedVideoIds = @($History.video_ids)
} else {
    $PastTitles   = @()
    $UsedVideoIds = @()
}

# Ambil 25 judul terakhir agar prompt tetap ringkas dan tidak mengulang tema
$RecentTitlesText = if ($PastTitles.Count -gt 0) {
    ($PastTitles | Select-Object -Last 25) -join "`n- "
} else {
    "(Belum ada riwayat)"
}

# --- ROTATOR 8 TEMA & FORMAT VIRAL ---
$ViralThemes = @(
    @{
        Name    = "Psikologi Gelap & Bahasa Tubuh"
        Angle   = "trik psikologi tersembunyi, tanda orang berbohong, efek manipulasi halus, atau kebiasaan bawah sadar manusia dalam interaksi sehari-hari"
        Visual  = "silhouette dark moody, chess shadow, eye closeup dark"
        Hashtag = "#shorts #psikologi #faktapsikologi"
    },
    @{
        Name    = "Misteri & Kejadian Tak Terpecahkan"
        Angle   = "kasus hilangnya kapal/pesawat misterius, sinyal luar angkasa aneh, eksperimen rahasia, atau tempat paling terlarang di bumi"
        Visual  = "foggy forest night, abandoned building dark, deep ocean abyss"
        Hashtag = "#shorts #misteri #faktamisteri"
    },
    @{
        Name    = "Psikologi Uang & Rahasia Finansial"
        Angle   = "jebakan psikologis yang membuat orang susah kaya, aturan diam-diam orang kaya, atau kesalahan finansial yang sering tidak disadari"
        Visual  = "luxury watch dark, stock market chart, gold bars dark"
        Hashtag = "#shorts #finansial #edukasikeuangan"
    },
    @{
        Name    = "Teknologi AI & Masa Depan"
        Angle   = "kemampuan AI terbaru yang mengejutkan, teknologi rahasia militer/sains, atau hal yang akan punah dalam 5 tahun ke depan"
        Visual  = "futuristic neon city, artificial intelligence circuit, cybernetic eye"
        Hashtag = "#shorts #teknologi #ai"
    },
    @{
        Name    = "Sains Ekstrem & Luar Angkasa"
        Angle   = "fenomena mengerikan di lubang hitam, planet paling ekstrem, atau apa yang terjadi pada tubuh manusia di luar angkasa"
        Visual  = "black hole space, supernova nebula, astronaut deep space"
        Hashtag = "#shorts #sains #luarangkasa"
    },
    @{
        Name    = "Sejarah Tersembunyi & Fakta Gila Masa Lalu"
        Angle   = "kebiasaan aneh peradaban kuno, senjata/hukuman sejarah yang jarang dibahas di sekolah, atau kebetulan sejarah paling mustahil"
        Visual  = "ancient ruins torch, old library vintage, medieval castle fog"
        Hashtag = "#shorts #sejarah #faktasejarah"
    },
    @{
        Name    = "Tubuh Manusia & Survival Ekstrem"
        Angle   = "kemampuan tersembunyi otak dan tubuh saat dalam bahaya, sinyal bahaya tubuh yang sering diabaikan, atau fakta medis mengejutkan"
        Visual  = "human brain neurons, heartbeat monitor dark, runner night rain"
        Hashtag = "#shorts #kesehatan #faktatubuh"
    },
    @{
        Name    = "Paradoks & Eksperimen Pikiran"
        Angle   = "paradoks logika terkenal, simulasi realitas, atau dilema moral yang membuat otak penonton terus berpikir setelah video selesai"
        Visual  = "hourglass sand dark, infinite mirror tunnel, surreal clock time"
        Hashtag = "#shorts #paradoks #faktaunik"
    }
)
$SelectedTheme = $ViralThemes | Get-Random
Write-Host "Tema Viral Terpilih: $($SelectedTheme.Name)" -ForegroundColor Magenta

# --- TAHAP 1: GENERATE NASKAH UNIK (ANTI-DUPLIKAT TOPIK) ---
$MaxRetries = 3
$Content = $null

for ($Attempt = 1; $Attempt -le $MaxRetries; $Attempt++) {
    $Prompt = @"
Buatkan 1 ide konten YouTube Shorts viral khusus bertema "$($SelectedTheme.Name)" dengan sudut pandang: $($SelectedTheme.Angle), dalam Bahasa Indonesia (durasi padat 22-28 detik, WAJIB 55-72 kata).

FORMULA WAJIB RETENSION & LOOP:
1. KALIMAT PERTAMA (0-2 DETIK): DILARANG KERAS memakai sapaan ("Halo", "Tahukah kamu", "Pernahkah kamu"). Langsung buka dengan fakta mengejutkan, angka spesifik, atau pernyataan kontras maksimal 9 kata yang menahan orang agar tidak swipe.
2. ISI TENGAH: Jelaskan sebab-akibatnya dalam 2-3 kalimat pendek, tajam, bahasa percakapan santai namun cerdas (tidak kaku seperti buku teks).
3. KALIMAT TERAKHIR (SEAMLESS LOOP): Akhiri dengan kalimat singkat yang langsung menyambung atau terasa sebagai lanjutan dari kalimat pertama saat video berulang otomatis.

PENTING - ATURAN ANTI-DUPLIKAT:
Jangan pernah membuat topik, fakta, atau judul yang sama maupun mirip dengan daftar konten yang sudah pernah dibuat berikut ini:
- $RecentTitlesText

Balas HANYA dalam format JSON valid tanpa markdown dan tanpa teks tambahan:
{
  "title": "Judul curiosity gap singkat max 48 karakter #Shorts",
  "description": "Deskripsi singkat 2 kalimat memancing rasa penasaran $($SelectedTheme.Hashtag)",
  "script": "Teks narasi penuh 55-72 kata tanpa simbol aneh atau emoji agar terbaca mulus oleh TTS.",
  "keyword": "2 kata kunci bahasa Inggris visual sinematik gelap/estetik sesuai tema (inspirasi: $($SelectedTheme.Visual))"
}
"@

    Write-Host "Membuat naskah unik (Percobaan $Attempt/$MaxRetries)..." -ForegroundColor DarkGray
    $ErrorActionPreference = "Continue"
    $RawOutput = ($Prompt | & gemini -m gemini-2.5-flash --skip-trust -p "Balas sesuai instruksi di stdin." 2>$null) -join "`n"
    $ErrorActionPreference = "Stop"

    if ($RawOutput -notmatch '"title"' -or $RawOutput -notmatch '"script"') {
        Write-Host "Gemini CLI sibuk/503, beralih otomatis ke Pollinations API..." -ForegroundColor Yellow
        $FallbackBody = @{
            model = "openai"
            messages = @(@{ role = "user"; content = $Prompt })
        } | ConvertTo-Json -Depth 5
        $Res = Invoke-RestMethod -Uri "https://text.pollinations.ai/openai" `
            -Method Post -ContentType "application/json; charset=utf-8" -Body ([System.Text.Encoding]::UTF8.GetBytes($FallbackBody))
        $RawOutput = $Res.choices[0].message.content
    }

    if ($RawOutput -match '(\{[\s\S]*?"keyword"[\s\S]*?\})') {
        $Candidate = $Matches[1] | ConvertFrom-Json
        $CleanTitle = $Candidate.title.Trim()

        # Cek duplikat judul persis (case-insensitive)
        $IsDuplicate = $PastTitles | Where-Object { $_.ToLower() -eq $CleanTitle.ToLower() }
        if (-not $IsDuplicate) {
            $Content = $Candidate
            break
        } else {
            Write-Host "Judul duplikat terdeteksi ('$CleanTitle'), mengulang generasi..." -ForegroundColor Yellow
        }
    }
}

if (-not $Content) {
    throw "Gagal menghasilkan naskah unik setelah $MaxRetries percobaan."
}

Write-Host "Judul Unik: $($Content.title)" -ForegroundColor Cyan

# --- TAHAP 2: GENERATE SUARA & SUBTITLE ---
$AudioPath = "$WorkDir\assets\voice.mp3"
$SubVtt    = "$WorkDir\assets\subs.vtt"
$SubSrt    = "$WorkDir\assets\subs.srt"

& "C:\Users\Budi Yuniharto\AppData\Local\Programs\Python\Python310\python.exe" -m edge_tts --voice "id-ID-ArdiNeural" --rate="+12%" --text "$($Content.script)" --write-media "$AudioPath" --write-subtitles "$SubVtt"

# --- TAHAP 3: UNDUH VIDEO LATAR UNIK (ANTI-DUPLIKAT PIXABAY ID) ---
$Query      = [uri]::EscapeDataString($Content.keyword)
$SearchUrl  = "https://pixabay.com/api/videos/?key=$PixabayKey&q=$Query&per_page=15"
$PixabayRes = Invoke-RestMethod -Uri $SearchUrl

if ($PixabayRes.hits.Count -eq 0) {
    $PixabayRes = Invoke-RestMethod -Uri "https://pixabay.com/api/videos/?key=$PixabayKey&q=abstract+dark&per_page=15"
}

# Filter video yang ID-nya belum pernah dipakai
$FreshVideos = @($PixabayRes.hits | Where-Object { $UsedVideoIds -notcontains $_.id })
if ($FreshVideos.Count -eq 0) {
    # Jika semua klip untuk keyword ini sudah terpakai, ambil dari pencarian cadangan
    $FallbackPixabay = Invoke-RestMethod -Uri "https://pixabay.com/api/videos/?key=$PixabayKey&q=nature+night+timelapse&per_page=20"
    $FreshVideos = @($FallbackPixabay.hits | Where-Object { $UsedVideoIds -notcontains $_.id })
    if ($FreshVideos.Count -eq 0) { $FreshVideos = @($PixabayRes.hits) }
}

$SelectedVideo = $FreshVideos | Get-Random
$SelectedId    = $SelectedVideo.id
$VideoUrl      = if ($SelectedVideo.videos.large.url) { $SelectedVideo.videos.large.url } else { $SelectedVideo.videos.medium.url }
$BgVideoPath   = "$WorkDir\assets\bg.mp4"
Invoke-WebRequest -Uri $VideoUrl -OutFile $BgVideoPath
Write-Host "Video latar dipilih (Pixabay ID: $SelectedId)" -ForegroundColor DarkGray

# --- TAHAP 4: RENDER VIDEO 9:16 DENGAN FFMPEG ---
$Timestamp  = Get-Date -Format "yyyyMMdd_HHmmss"
$FinalVideo = "$WorkDir\output\short_$Timestamp.mp4"

ffmpeg -y -i "$SubVtt" "$SubSrt"

Push-Location "$WorkDir\assets"
ffmpeg -y -stream_loop -1 -i "bg.mp4" -i "voice.mp3" `
    -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=brightness=-0.06,subtitles='subs.srt':force_style='Alignment=10,FontName=Arial,FontSize=16,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2'" `
    -c:v libx264 -preset fast -crf 28 -maxrate 1500k -bufsize 3000k -c:a aac -b:a 96k -t 55 -shortest "$FinalVideo"
Pop-Location

Write-Host "Video selesai dirender: $FinalVideo" -ForegroundColor Green

# --- PROSES ANTREAN UPLOAD YT TERTUNDA (SESUAI JADWAL TASK) ---
$PendingUploadsLog = "$WorkDir\uploads.json"
if (Test-Path $PendingUploadsLog) {
    $PendingItems = @(Get-Content $PendingUploadsLog -Raw -Encoding UTF8 | ConvertFrom-Json)
    foreach ($item in @($PendingItems)) {
        if ($item -and $item.file -and ([string]::IsNullOrEmpty([string]$item.video_id))) {
            $pendingPath = Join-Path "$WorkDir\output" ([string]$item.file)
            if (Test-Path $pendingPath) {
                Write-Host "[CatchUp-YT] Mengunggah antrean tertunda: $($item.file)" -ForegroundColor Cyan
                & "C:\Users\Budi Yuniharto\AppData\Local\Programs\Python\Python310\python.exe" "$WorkDir\upload_yt.py" --file "$pendingPath" --title "$([string]$item.title)" --desc "$([string]$item.description)" --privacy "public"
            }
        }
    }
}

# --- SIMPAN METADATA LOKAL UNTUK VIEWER ---
$UploadsLog = "$WorkDir\uploads.json"
$ExistingLogs = if (Test-Path $UploadsLog) { @(Get-Content $UploadsLog -Raw | ConvertFrom-Json) } else { @() }
$FileNameOnly = Split-Path $FinalVideo -Leaf
if (-not ($ExistingLogs | Where-Object { $_.file -eq $FileNameOnly })) {
    $NewEntry = [PSCustomObject]@{
        timestamp   = (Get-Date -Format "yyyy-MM-dd HH:mm:ss")
        title       = $Content.title
        description = $Content.description
        file        = $FileNameOnly
        video_id    = ""
        url         = ""
        privacy     = "local"
    }
    $UpdatedLogs = @($NewEntry) + $ExistingLogs
    $UpdatedLogs | ConvertTo-Json -Depth 3 | Set-Content -Path $UploadsLog -Encoding UTF8
}

# --- TAHAP 5: UPLOAD OTOMATIS KE YOUTUBE ---
if (Test-Path "$WorkDir\client_secrets.json") {
    $MaxFileSizeMB = 15
    $RenderedMB = [math]::Round((Get-Item $FinalVideo).Length / 1MB, 2)
    if ($RenderedMB -gt $MaxFileSizeMB) {
        Write-Host "Upload dibatalkan: ukuran $RenderedMB MB melebihi batas $MaxFileSizeMB MB." -ForegroundColor Yellow
        Remove-Item $FinalVideo -Force -ErrorAction SilentlyContinue
        return
    }
    & "C:\Users\Budi Yuniharto\AppData\Local\Programs\Python\Python310\python.exe" "$WorkDir\upload_yt.py" --file "$FinalVideo" --title "$($Content.title)" --desc "$($Content.description)" --privacy "public"

    # --- UPLOAD OTOMATIS KE TIKTOK (CROSS-POST) ---
    if (Test-Path "$WorkDir\tiktok_profile") {
        $TikTokCaption = "$($Content.title -replace '#Shorts','').Trim() - $($Content.description) #fyp #viral #edukasi"
        try {
            $MaxFileSizeMB = 15
    $RenderedMB = [math]::Round((Get-Item $FinalVideo).Length / 1MB, 2)
    if ($RenderedMB -gt $MaxFileSizeMB) {
        Write-Host "Upload dibatalkan: ukuran $RenderedMB MB melebihi batas $MaxFileSizeMB MB." -ForegroundColor Yellow
        Remove-Item $FinalVideo -Force -ErrorAction SilentlyContinue
        return
    }
& "C:\Users\Budi Yuniharto\AppData\Local\Programs\Python\Python310\python.exe" "$WorkDir\upload_tiktok.py" --file "$FinalVideo" --caption "$TikTokCaption"
        } catch {
            Write-Host "Peringatan upload TikTok gagal (sesi mungkin perlu login ulang): $_" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "File client_secrets.json belum ada. Video tersimpan lokal di: $FinalVideo" -ForegroundColor Yellow
}

# --- TAHAP 6: SIMPAN KE RIWAYAT ANTI-DUPLIKAT ---
$PastTitles   += $Content.title.Trim()
$UsedVideoIds += $SelectedId

@{
    titles    = $PastTitles
    video_ids = $UsedVideoIds
    updated   = (Get-Date -Format "yyyy-MM-dd HH:mm:ss")
} | ConvertTo-Json -Depth 3 | Set-Content -Path $HistoryFile -Encoding UTF8

Write-Host "Riwayat disimpan ke $HistoryFile (Total konten: $($PastTitles.Count))" -ForegroundColor DarkGray





