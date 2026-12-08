from cleanup_uploaded import cleanup_uploaded_videos
import os, json
from datetime import datetime
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

WORK_DIR    = os.path.dirname(os.path.abspath(__file__))
TOKEN_PATH  = os.path.join(WORK_DIR, "token.json")
UPLOADS_LOG = os.path.join(WORK_DIR, "uploads.json")

def sync_youtube_exact():
    creds = Credentials.from_authorized_user_file(TOKEN_PATH)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open(TOKEN_PATH, "w", encoding="utf-8") as f:
            f.write(creds.to_json())

    yt = build("youtube", "v3", credentials=creds)

    # 1. Ambil playlist 'uploads' resmi dari channel Anda
    ch_res = yt.channels().list(part="contentDetails", mine=True).execute()
    items = ch_res.get("items", [])
    if not items:
        print("[Sync YT] Channel tidak ditemukan.")
        return

    uploads_pl = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    pl_items = yt.playlistItems().list(part="snippet,contentDetails", playlistId=uploads_pl, maxResults=50).execute()

    yt_videos = {}
    for it in pl_items.get("items", []):
        vid_id = it["contentDetails"]["videoId"]
        yt_videos[vid_id] = {
            "title": it["snippet"]["title"],
            "published": it["snippet"]["publishedAt"][:19].replace("T", " ")
        }

    if not yt_videos:
        print("[Sync YT] Belum ada video di channel.")
        return

    # 2. Ambil statistik real-time (views, likes, comments) untuk semua video channel
    stats_res = yt.videos().list(part="snippet,statistics,status", id=",".join(yt_videos.keys())).execute()
    live_map = {}
    total_yt_views = 0

    for v in stats_res.get("items", []):
        vid = v["id"]
        st  = v.get("statistics", {})
        sn  = v.get("snippet", {})
        stt = v.get("status", {})
        views = int(st.get("viewCount", 0))
        likes = int(st.get("likeCount", 0))
        comms = int(st.get("commentCount", 0))
        total_yt_views += views
        live_map[vid] = {
            "title": sn.get("title", ""),
            "views": views,
            "likes": likes,
            "comments": comms,
            "privacy": stt.get("privacyStatus", "public"),
            "published": sn.get("publishedAt", "")[:19].replace("T", " ")
        }

    # 3. Sinkronkan ke uploads.json (perbarui yang sudah ada & tambahkan jika belum tercatat)
    records = []
    if os.path.exists(UPLOADS_LOG):
        try:
            with open(UPLOADS_LOG, "r", encoding="utf-8-sig") as f:
                data = json.load(f)
                if isinstance(data, list):
                    records = data
        except Exception:
            records = []

    seen_ids = set()
    for r in records:
        vid = r.get("video_id", "")
        if vid in live_map:
            info = live_map[vid]
            r["title"]    = info["title"]
            r["views"]    = info["views"]
            r["yt_views"] = info["views"]
            r["likes"]    = info["likes"]
            r["comments"] = info["comments"]
            r["privacy"]  = info["privacy"]
            r["url"]      = r.get("url") or f"https://www.youtube.com/shorts/{vid}"
            seen_ids.add(vid)

    for vid, info in live_map.items():
        if vid not in seen_ids:
            records.insert(0, {
                "timestamp": info["published"] or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "title": info["title"],
                "file": f"yt_{vid}.mp4",
                "format": "shorts",
                "video_id": vid,
                "url": f"https://www.youtube.com/shorts/{vid}",
                "privacy": info["privacy"],
                "views": info["views"],
                "yt_views": info["views"],
                "likes": info["likes"],
                "comments": info["comments"],
                "tiktok": ""
            })

    with open(UPLOADS_LOG, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    print(f"[Sync YT] Sukses! {len(live_map)} video YouTube disinkronkan | Total Views: {total_yt_views:,}")
    for vid, info in live_map.items():
        print(f"  - {info['views']:>6} views | {info['title']}")

if __name__ == "__main__":
    sync_youtube_exact()

try:
    cleanup_uploaded_videos()
except Exception as _ce:
    print('[Cleanup] Dilewati:', _ce)
