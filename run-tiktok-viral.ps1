$ErrorActionPreference = "Stop"
$WorkDir     = "C:\ShortsAgent"
$PixabayKey  = "16895671-ce7f213edd92dd09f783e9860"
$HistoryFile = "$WorkDir\history.json"

if (Test-Path $HistoryFile) {
    $History = Get-Content $HistoryFile -Raw | ConvertFrom-Json
    $PastTitles   = @($History.titles)
    $UsedVideoIds = @($History.video_ids)
} else {
    $PastTitles   = @()
    $UsedVideoIds = @()
}

$RecentTitlesText = if ($PastTitles.Count -gt 0) { ($PastTitles | Select-Object -Last 35) -join "`n- " } else { "(Belum ada riwayat)" }

$ViralThemes = @(
    @{ Name = "Psikologi Gelap & Bahasa Tubuh"; Angle = "trik psikologi tersembunyi, tanda orang berbohong, atau efek manipulasi halus sehari-hari"; Visual = "silhouette dark moody, chess shadow"; Hashtag = "#fyp #viral #psikologi #faktapsikologi #shorts" },
    @{ Name = "Misteri & Kejadian Tak Terpecahkan"; Angle = "kasus hilangnya kapal/pesawat misterius, eksperimen rahasia, atau tempat terlarang di bumi"; Visual = "foggy forest night, deep ocean abyss"; Hashtag = "#fyp #viral #misteri #faktamisteri #shorts" },
    @{ Name = "Psikologi Uang & Rahasia Finansial"; Angle = "jebakan psikologis yang membuat orang susah kaya atau aturan diam-diam orang kaya"; Visual = "luxury watch dark, gold bars dark"; Hashtag = "#fyp #viral #finansial #edukasikeuangan #shorts" },
    @{ Name = "Teknologi AI & Masa Depan"; Angle = "kemampuan AI terbaru yang mengejutkan atau hal yang akan punah dalam 5 tahun ke depan"; Visual = "futuristic neon city, artificial intelligence circuit"; Hashtag = "#fyp #viral #teknologi #ai #shorts" },
    @{ Name = "Sains Ekstrem & Luar Angkasa"; Angle = "fenomena mengerikan di lubang hitam, planet ekstrem, atau efek luar angkasa pada manusia"; Visual = "black hole space, supernova nebula"; Hashtag = "#fyp #viral #sains #luarangkasa #shorts" },
    @{ Name = "Sejarah Tersembunyi Masa Lalu"; Angle = "kebiasaan aneh peradaban kuno atau kebetulan sejarah paling mustahil"; Visual = "ancient ruins torch, medieval castle fog"; Hashtag = "#fyp #viral #sejarah #faktasejarah #shorts" },
    @{ Name = "Tubuh Manusia & Survival Ekstrem"; Angle = "kemampuan tersembunyi otak saat bahaya atau sinyal tubuh yang sering diabaikan"; Visual = "human brain neurons, heartbeat monitor dark"; Hashtag = "#fyp #viral #kesehatan #faktatubuh #shorts" },
    @{ Name = "Paradoks & Eksperimen Pikiran"; Angle = "paradoks logika terkenal atau dilema pikiran yang bikin penonton menonton ulang"; Visual = "hourglass sand dark, infinite mirror tunnel"; Hashtag = "#fyp #viral #paradoks #faktaunik #shorts" }
)
$SelectedTheme = $ViralThemes | Get-Random
Write-Host "[FYP Agent] Tema Viral Terpilih: $($SelectedTheme.Name)" -ForegroundColor Magenta

$Content = $null
for ($Attempt = 1; $Attempt -le 3; $Attempt++) {
    $Prompt = @"
Buatkan 1 ide konten video vertikal viral (TikTok FYP & YouTube Shorts) bertema "$($SelectedTheme.Name)" dengan sudut pandang: $($SelectedTheme.Angle), dalam Bahasa Indonesia (durasi padat 20-26 detik, WAJIB 52-68 kata).
ATURAN ALGORITMA RETENTION:
1. Kalimat pertama (0-2 detik) WAJIB berupa Pattern Interrupt / fakta kontras maksimal 8 kata tanpa sapaan ("Halo", "Tahukah kamu").
2. Kalimat terakhir harus menyambung mulus kembali ke kalimat pertama (seamless loop) dan memancing perdebatan di komentar.
3. DILARANG membuat topik atau judul yang sama/mirip dengan daftar ini:
- $RecentTitlesText

Balas HANYA JSON valid tanpa markdown:
{
  "title": "Hook judul singkat max 46 karakter",
  "description": "Pertanyaan pancingan komentar 1 kalimat $($SelectedTheme.Hashtag)",
  "script": "Narasi penuh 52-68 kata tanpa emoji/simbol aneh untuk TTS.",
  "keyword": "2 kata kunci bahasa Inggris visual sinematik gelap (contoh: $($SelectedTheme.Visual))"
}
"@
    $ErrorActionPreference = "Continue"
    $RawOutput = ($Prompt | & gemini -m gemini-2.5-flash --skip-trust -p "Balas sesuai instruksi di stdin." 2>$null) -join "`n"
    $ErrorActionPreference = "Stop"

    if ($RawOutput -notmatch '"title"' -or $RawOutput -notmatch '"script"') {
        $FallbackBody = @{ model = "openai"; messages = @(@{ role = "user"; content = $Prompt }) } | ConvertTo-Json -Depth 5
        $Res = Invoke-RestMethod -Uri "https://text.pollinations.ai/openai" -Method Post -ContentType "application/json; charset=utf-8" -Body ([System.Text.Encoding]::UTF8.GetBytes($FallbackBody))
        $RawOutput = $Res.choices[0].message.content
    }

    if ($RawOutput -match '(\{[\s\S]*?"keyword"[\s\S]*?\})') {
        $Candidate = $Matches[1] | ConvertFrom-Json
        $CleanTitle = $Candidate.title.Trim()
        if (-not ($PastTitles | Where-Object { $_.ToLower() -eq $CleanTitle.ToLower() })) {
            $Content = $Candidate
            break
        }
    }
}
if (-not $Content) { throw "Gagal membuat naskah viral unik." }
$AudioPath = "$WorkDir\assets\voice_tt.mp3"
$SubVtt    = "$WorkDir\assets\subs_tt.vtt"
$SubSrt    = "$WorkDir\assets\subs_tt.srt"
python -m edge_tts --voice "id-ID-ArdiNeural" --rate="+14%" --text "$($Content.script)" --write-media "$AudioPath" --write-subtitles "$SubVtt"

$Query = [uri]::EscapeDataString($Content.keyword)
$PixabayRes = Invoke-RestMethod -Uri "https://pixabay.com/api/videos/?key=$PixabayKey&q=$Query&per_page=15"
if ($PixabayRes.hits.Count -eq 0) {
    $PixabayRes = Invoke-RestMethod -Uri "https://pixabay.com/api/videos/?key=$PixabayKey&q=dark+abstract&per_page=15"
}
$FreshVideos = @($PixabayRes.hits | Where-Object { $UsedVideoIds -notcontains $_.id })
if ($FreshVideos.Count -eq 0) { $FreshVideos = @($PixabayRes.hits) }
$SelectedVideo = $FreshVideos | Get-Random
$SelectedId    = $SelectedVideo.id
$VideoUrl      = if ($SelectedVideo.videos.large.url) { $SelectedVideo.videos.large.url } else { $SelectedVideo.videos.medium.url }
$BgVideoPath   = "$WorkDir\assets\bg_tt.mp4"
Invoke-WebRequest -Uri $VideoUrl -OutFile $BgVideoPath

$Timestamp  = Get-Date -Format "yyyyMMdd_HHmmss"
$FinalVideo = "$WorkDir\output\tiktok_$Timestamp.mp4"
ffmpeg -y -i "$SubVtt" "$SubSrt"

Push-Location "$WorkDir\assets"
ffmpeg -y -stream_loop -1 -i "bg_tt.mp4" -i "voice_tt.mp3" `
    -vf "scale=1140:2026:force_original_aspect_ratio=increase,crop=1080:1920:x='(iw-1080)/2+sin(t*0.7)*25':y='(ih-1920)/2+cos(t*0.5)*25',eq=brightness=-0.05:contrast=1.06:saturation=1.12,subtitles='subs_tt.srt':force_style='Alignment=2,MarginV=340,FontName=Arial,FontSize=17,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H80000000,BorderStyle=1,Outline=2,Shadow=1'" `
    -c:v libx264 -preset fast -crf 28 -maxrate 1500k -bufsize 3000k -c:a aac -b:a 96k -shortest "$FinalVideo"
Pop-Location

python -c "from booster import optimize_video_loop; optimize_video_loop(r'$FinalVideo')"

$MaxFileSizeMB = 15
$RenderedMB = [math]::Round((Get-Item $FinalVideo).Length / 1MB, 2)
if ($RenderedMB -gt $MaxFileSizeMB) {
    Write-Host "Upload dibatalkan: ukuran $RenderedMB MB melebihi batas $MaxFileSizeMB MB." -ForegroundColor Yellow
    Remove-Item $FinalVideo -Force -ErrorAction SilentlyContinue
    return
}

$TikTokCaption = "$($Content.title) - $($Content.description)"
python "$WorkDir\upload_tiktok.py" --file "$FinalVideo" --caption "$TikTokCaption"

$PastTitles   += $Content.title.Trim()
$UsedVideoIds += $SelectedId
@{
    titles    = $PastTitles
    video_ids = $UsedVideoIds
    updated   = (Get-Date -Format "yyyy-MM-dd HH:mm:ss")
} | ConvertTo-Json -Depth 3 | Set-Content -Path $HistoryFile -Encoding UTF8


