import os, json, re
from datetime import datetime
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(WORK_DIR, "output")
UPLOADS_LOG = os.path.join(WORK_DIR, "uploads.json")
TOKEN_PATH = os.path.join(WORK_DIR, "token.json")

# Load existing records safely
records = []
if os.path.exists(UPLOADS_LOG):
    try:
        with open(UPLOADS_LOG, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
            if isinstance(data, list):
                records = data
    except Exception:
        records = []

# Connect to YouTube Data API v3 using existing token.json
yt_videos = []
if os.path.exists(TOKEN_PATH):
    creds = Credentials.from_authorized_user_file(TOKEN_PATH)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open(TOKEN_PATH, "w", encoding="utf-8") as tf:
            tf.write(creds.to_json())
    yt = build("youtube", "v3", credentials=creds)
    ch = yt.channels().list(part="contentDetails", mine=True).execute()
    uploads_pl = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    pl_items = yt.playlistItems().list(part="snippet,status", playlistId=uploads_pl, maxResults=25).execute()
    for it in pl_items.get("items", []):
        vid_id = it["snippet"]["resourceId"]["videoId"]
        title = it["snippet"]["title"]
        desc = it["snippet"].get("description", "")
        pub_at = it["snippet"].get("publishedAt", "")
        privacy = it.get("status", {}).get("privacyStatus", "public")
        yt_videos.append({
            "video_id": vid_id,
            "url": f"https://youtube.com/shorts/{vid_id}",
            "title": title,
            "description": desc,
            "published_at": pub_at,
            "privacy": privacy
        })
    print(f"Ditemukan {len(yt_videos)} video aktif di channel YouTube Anda.")

# Daftar file fisik di folder output (diurutkan terbaru)
mp4_files = sorted(
    [f for f in os.listdir(OUTPUT_DIR) if f.endswith(".mp4")],
    key=lambda x: os.path.getmtime(os.path.join(OUTPUT_DIR, x)),
    reverse=True
)

# Pemetaan judul manual untuk file lama + pencocokan otomatis
known_titles = {
    "short_20261204_195714.mp4": "Diam 2 Detik Bisa Mengubah Jawaban #Shorts",
    "short_20261204_163717.mp4": "Fakta Psikologi Yang Jarang Disadari #Shorts",
    "short_20261204_163104.mp4": "Rahasia Otak Manusia Saat Tertekan #Shorts",
    "short_20261204_135533.mp4": "Fenomena Aneh Yang Sulit Dijelaskan #Shorts",
}

new_records = []
used_yt_ids = set()

for idx, fname in enumerate(mp4_files):
    fpath = os.path.join(OUTPUT_DIR, fname)
    mtime_str = datetime.fromtimestamp(os.path.getmtime(fpath)).strftime("%Y-%m-%d %H:%M:%S")
    existing = next((r for r in records if r.get("file") == fname or r.get("name") == fname), {})

    title = existing.get("title") or known_titles.get(fname) or fname
    matched_yt = None

    # Cocokkan berdasarkan title atau urutan upload YouTube terbaru
    for yv in yt_videos:
        if yv["video_id"] in used_yt_ids:
            continue
        if title != fname and title.lower()[:25] in yv["title"].lower():
            matched_yt = yv
            break
    if not matched_yt and fname == "short_20261204_195714.mp4" and yt_videos:
        for yv in yt_videos:
            if yv["video_id"] not in used_yt_ids:
                matched_yt = yv
                break

    rec = {
        "timestamp": existing.get("timestamp") or mtime_str,
        "file": fname,
        "name": fname,
        "title": matched_yt["title"] if matched_yt else title,
        "description": (matched_yt["description"] if matched_yt else existing.get("description")) or f"{title} #shorts #fyp #viral",
        "video_id": matched_yt["video_id"] if matched_yt else existing.get("video_id", ""),
        "url": matched_yt["url"] if matched_yt else existing.get("url", ""),
        "yt_url": matched_yt["url"] if matched_yt else existing.get("yt_url", ""),
        "privacy": matched_yt["privacy"] if matched_yt else ("tiktok-only" if fname.startswith("tiktok_") else existing.get("privacy", "")),
        "tiktok": "posted" if (fname.startswith("tiktok_") or fname in known_titles or fname == "short_20261204_195714.mp4") else existing.get("tiktok", "")
    }
    if matched_yt:
        used_yt_ids.add(matched_yt["video_id"])
    new_records.append(rec)

with open(UPLOADS_LOG, "w", encoding="utf-8") as f:
    json.dump(new_records, f, ensure_ascii=False, indent=2)

print(f"SUKSES: {len(new_records)} entri disinkronkan ke uploads.json (tanpa BOM).")
for r in new_records:
    print(f" - {r['file']} => YT: {r['yt_url'] or 'Belum di YT'} | TikTok: {r['tiktok'] or '-'}")
