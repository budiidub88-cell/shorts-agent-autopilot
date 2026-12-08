from cleanup_uploaded import cleanup_uploaded_videos
from upload_fb_reels import publish_facebook_reel
import argparse
import json
import os
from datetime import datetime
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from booster import optimize_video_loop, clean_hook_title
from cover_maker import generate_short_cover

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
WORK_DIR = os.path.dirname(os.path.abspath(__file__))
CLIENT_SECRETS = os.path.join(WORK_DIR, "client_secrets.json")
TOKEN_FILE = os.path.join(WORK_DIR, "token.json")
UPLOADS_LOG = os.path.join(WORK_DIR, "uploads.json")

def log_upload(file_path, title, description, video_id, privacy):
    records = []
    if os.path.exists(UPLOADS_LOG):
        try:
            with open(UPLOADS_LOG, "r", encoding="utf-8-sig") as f:
                records = json.load(f)
        except Exception:
            records = []
    fname = os.path.basename(file_path)
    preserved = {}
    for r in records:
        if isinstance(r, dict) and r.get("file") == fname:
            for k in ("tiktok", "tiktok_time", "tt_views", "tt_likes", "tt_comments", "last_synced"):
                if k in r and r[k] not in (None, ""):
                    preserved[k] = r[k]
    records = [r for r in records if not (r.get("file") == fname and r.get("privacy") == "local")]
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "title": title,
        "description": description,
        "file": fname,
        "video_id": video_id,
        "url": f"https://youtube.com/shorts/{video_id}",
        "privacy": privacy
    }
    entry.update(preserved)
    records.insert(0, entry)
    with open(UPLOADS_LOG, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)

def get_youtube_service():
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())
    return build("youtube", "v3", credentials=creds)

def upload_video(file_path, title, description, privacy="public"):
    print("[Booster] Memproses seamless loop, trim jeda hening & variasi anti-duplikat...")
    optimize_video_loop(file_path)
    boosted_title = clean_hook_title(title)
    generate_short_cover(file_path, boosted_title)
    boosted_desc = f"{description.strip()}\n\nMenurut kalian bagian mana yang paling mengejutkan? Tulis di komentar! 👇\n#shorts #faktaunik #edukasi"

    youtube = get_youtube_service()
    body = {
        "snippet": {
            "title": boosted_title,
            "description": boosted_desc,
            "tags": ["Shorts", "FaktaUnik", "Edukasi", "FaktaMenarik", "TahukahKamu"],
            "categoryId": "27"
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False
        }
    }
    media = MediaFileUpload(file_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Progress upload: {int(status.progress() * 100)}%")
    video_id = response["id"]
    log_upload(file_path, boosted_title, boosted_desc, video_id, privacy)
    print(f"Upload selesai! Link: https://youtube.com/shorts/{video_id}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--desc", required=True)
    parser.add_argument("--privacy", default="public")
    args = parser.parse_args()
    upload_video(args.file, args.title, args.desc, args.privacy)

try:
    cleanup_uploaded_videos()
except Exception as _ce:
    print('[Cleanup] Dilewati:', _ce)
