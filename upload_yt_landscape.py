import os, json
from datetime import datetime
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from landscape_maker import build_landscape_video

WORK_DIR    = os.path.dirname(os.path.abspath(__file__))
TOKEN_PATH  = os.path.join(WORK_DIR, "token.json")
UPLOADS_LOG = os.path.join(WORK_DIR, "uploads.json")

def get_yt_service():
    creds = Credentials.from_authorized_user_file(TOKEN_PATH)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open(TOKEN_PATH, "w", encoding="utf-8") as f:
            f.write(creds.to_json())
    return build("youtube", "v3", credentials=creds)

def log_landscape_upload(file_path, title, description, video_id, privacy="public"):
    records = []
    if os.path.exists(UPLOADS_LOG):
        try:
            with open(UPLOADS_LOG, "r", encoding="utf-8-sig") as f:
                data = json.load(f)
                if isinstance(data, list):
                    records = data
        except Exception:
            records = []

    fname = os.path.basename(file_path)
    records = [r for r in records if r.get("file") != fname]
    records.insert(0, {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "title": title,
        "description": description,
        "file": fname,
        "format": "landscape",
        "video_id": video_id,
        "url": f"https://www.youtube.com/watch?v={video_id}" if video_id else "",
        "privacy": privacy if video_id else "local",
        "tiktok": ""
    })
    with open(UPLOADS_LOG, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

def run_pipeline(privacy="public"):
    print("[Landscape] Merender video Full HD 1920x1080 multi-bab...")
    meta = build_landscape_video()
    print(f"[Landscape] Render selesai ({meta['duration_sec']} detik): {meta['file']}")

    yt = get_yt_service()
    body = {
        "snippet": {
            "title": meta["title"][:100],
            "description": meta["description"],
            "tags": meta["tags"],
            "categoryId": "27"
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False
        }
    }
    media = MediaFileUpload(meta["file"], mimetype="video/mp4", resumable=True, chunksize=1024*1024*4)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        _, response = req.next_chunk()

    video_id = response["id"]
    print(f"[Landscape] Video terbit di YouTube: https://www.youtube.com/watch?v={video_id}")

    # Pasang Custom Thumbnail HD 1920x1080 resmi via YouTube API
    if os.path.exists(meta["thumbnail"]):
        try:
            yt.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(meta["thumbnail"], mimetype="image/jpeg")
            ).execute()
            print("[Landscape] Custom Thumbnail 1920x1080 berhasil dipasang!")
        except Exception as e:
            print(f"[Landscape] Catatan thumbnail (butuh verifikasi nomor HP di YouTube Studio jika belum aktif): {e}")

    log_landscape_upload(meta["file"], meta["title"], meta["description"], video_id, privacy)

if __name__ == "__main__":
    run_pipeline("public")
