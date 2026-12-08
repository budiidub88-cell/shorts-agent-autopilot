from cleanup_uploaded import cleanup_uploaded_videos
from upload_fb_reels import publish_facebook_reel
import os, sys, json, subprocess
from datetime import datetime
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from english_generator import build_en_short, build_en_landscape

WORK_DIR    = os.path.dirname(os.path.abspath(__file__))
TOKEN_PATH  = os.path.join(WORK_DIR, "token.json")
UPLOADS_LOG = os.path.join(WORK_DIR, "uploads.json")

def get_yt():
    creds = Credentials.from_authorized_user_file(TOKEN_PATH)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        open(TOKEN_PATH, "w", encoding="utf-8").write(creds.to_json())
    return build("youtube", "v3", credentials=creds)

def update_log(fname, title, desc, video_id="", fmt="shorts-en", tt_posted=False):
    records = []
    if os.path.exists(UPLOADS_LOG):
        try:
            records = json.load(open(UPLOADS_LOG, "r", encoding="utf-8-sig"))
        except Exception:
            records = []
    records = [r for r in records if r.get("file") != fname]
    records.insert(0, {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "title": f"[EN] {title}",
        "description": desc,
        "file": fname,
        "format": fmt,
        "video_id": video_id,
        "url": f"https://www.youtube.com/{'watch?v=' if 'landscape' in fmt else 'shorts/'}{video_id}" if video_id else "",
        "privacy": "public" if video_id else "tiktok-only",
        "tiktok": "posted" if tt_posted else "",
        "tiktok_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S") if tt_posted else ""
    })
    json.dump(records, open(UPLOADS_LOG, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

def run_en(mode="shorts"):
    if mode == "landscape":
        meta = build_en_landscape()
        yt = get_yt()
        req = yt.videos().insert(
            part="snippet,status",
            body={"snippet": {"title": meta["title"][:100], "description": meta["description"], "tags": meta["tags"], "categoryId": "27"}, "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}},
            media_body=MediaFileUpload(meta["file"], mimetype="video/mp4", resumable=True)
        )
        res = None
        while res is None: _, res = req.next_chunk()
        vid_id = res["id"]
        try:
            yt.thumbnails().set(videoId=vid_id, media_body=MediaFileUpload(meta["thumbnail"], mimetype="image/jpeg")).execute()
        except Exception as e:
            print(f"[EN Landscape] Thumbnail note: {e}")
        update_log(os.path.basename(meta["file"]), meta["title"], meta["description"], vid_id, "landscape-en", False)
        print(f"[EN Landscape] Terbit: https://www.youtube.com/watch?v={vid_id}")

    elif mode == "tiktok":
        meta = build_en_short("en_tiktok")
        caption = f"{meta['title'].replace('#Shorts','').strip()} #psychology #facts #storytime"
        subprocess.run([sys.executable, os.path.join(WORK_DIR, "upload_tiktok.py"), "--file", meta["file"], "--caption", caption], check=False)
        update_log(os.path.basename(meta["file"]), meta["title"], meta["description"], "", "tiktok-en", True)

    else:
        meta = build_en_short("en_short")
        yt = get_yt()
        req = yt.videos().insert(
            part="snippet,status",
            body={"snippet": {"title": meta["title"][:100], "description": meta["description"], "tags": meta["tags"], "categoryId": "27"}, "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}},
            media_body=MediaFileUpload(meta["file"], mimetype="video/mp4", resumable=True)
        )
        res = None
        while res is None: _, res = req.next_chunk()
        vid_id = res["id"]
        caption = f"{meta['title'].replace('#Shorts','').strip()} #facts #didyouknow #shorts"
        subprocess.run([sys.executable, os.path.join(WORK_DIR, "upload_tiktok.py"), "--file", meta["file"], "--caption", caption], check=False)
        try:
            publish_facebook_reel(meta["file"], caption)
        except Exception as fb_err:
            print(f"[FB Reels EN] Dilewati: {fb_err}")
        update_log(os.path.basename(meta["file"]), meta["title"], meta["description"], vid_id, "shorts-en", True)
        print(f"[EN Shorts + TikTok] Terbit: https://youtube.com/shorts/{vid_id}")


def catchup_pending_en(mode="shorts"):
    out_dir = os.path.join(WORK_DIR, "output")
    if not os.path.exists(UPLOADS_LOG) or not os.path.exists(out_dir):
        return
    try:
        records = json.load(open(UPLOADS_LOG, "r", encoding="utf-8-sig"))
    except Exception:
        return
    if not isinstance(records, list):
        return

    yt = None
    if mode == "shorts" and os.path.exists(os.path.join(WORK_DIR, "client_secrets.json")) and os.path.exists(TOKEN_PATH):
        try:
            yt = get_yt()
        except Exception as e:
            print(f"[CatchUp-EN] Gagal inisialisasi YouTube client: {e}")

    for r in list(records):
        if not isinstance(r, dict):
            continue
        fname = str(r.get("file") or "")
        if not fname.startswith("en_short_"):
            continue
        fpath = os.path.join(out_dir, fname)
        if not os.path.exists(fpath):
            continue

        needs_yt = mode == "shorts" and not r.get("video_id")
        needs_tt = (r.get("tiktok") != "posted") and os.path.exists(os.path.join(WORK_DIR, "tiktok_profile"))

        if not needs_yt and not needs_tt:
            continue

        raw_title = str(r.get("title") or fname).replace("[EN]", "").strip()
        desc = str(r.get("description") or f"{raw_title} #shorts #facts")
        vid_id = str(r.get("video_id") or "")
        tt_done = r.get("tiktok") == "posted"

        if needs_yt and yt is not None:
            try:
                print(f"[CatchUp-EN] Mengunggah ke YouTube Shorts: {fname}")
                req = yt.videos().insert(
                    part="snippet,status",
                    body={
                        "snippet": {
                            "title": f"{raw_title} #Shorts"[:100],
                            "description": desc,
                            "tags": ["shorts", "facts", "psychology", "didyouknow"],
                            "categoryId": "27"
                        },
                        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}
                    },
                    media_body=MediaFileUpload(fpath, mimetype="video/mp4", resumable=True)
                )
                res = None
                while res is None:
                    _, res = req.next_chunk()
                vid_id = res.get("id", "")
                print(f"[CatchUp-EN] YT Terbit: https://youtube.com/shorts/{vid_id}")
            except Exception as ye:
                print(f"[CatchUp-EN] Gagal upload YT {fname}: {ye}")

        if needs_tt:
            try:
                caption = f"{raw_title.replace('#Shorts', '').strip()} #facts #didyouknow #shorts"
                print(f"[CatchUp-EN] Mengunggah ke TikTok: {fname}")
                subprocess.run(
                    [sys.executable, os.path.join(WORK_DIR, "upload_tiktok.py"), "--file", fpath, "--caption", caption],
                    check=False
                )
                tt_done = True
            except Exception as te:
                print(f"[CatchUp-EN] Gagal upload TT {fname}: {te}")

        if vid_id or tt_done:
            update_log(fname, raw_title, desc, vid_id, "shorts-en", tt_done)

if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "shorts"
    run_en(m)
    catchup_pending_en(m)

try:
    cleanup_uploaded_videos()
except Exception as _ce:
    print('[Cleanup] Dilewati:', _ce)
