import os, json, argparse, urllib.request, urllib.parse

WORK_DIR    = os.path.dirname(os.path.abspath(__file__))
FB_CFG_PATH = os.path.join(WORK_DIR, "fb_config.json")

def _api_post(url: str, data: dict) -> dict:
    encoded = urllib.parse.urlencode(data).encode("utf-8")
    req = urllib.request.Request(url, data=encoded, method="POST")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))

def publish_facebook_reel(file_path: str, caption: str) -> str:
    if not os.path.exists(FB_CFG_PATH):
        raise FileNotFoundError("fb_config.json tidak ditemukan.")
    cfg = json.load(open(FB_CFG_PATH, "r", encoding="utf-8-sig"))
    page_id = cfg["page_id"]
    token = cfg["page_access_token"]
    file_size = os.path.getsize(file_path)
    base_url = f"https://graph.facebook.com/v27.0/{page_id}/video_reels"

    start_res = _api_post(base_url, {"upload_phase": "start", "access_token": token})
    video_id = start_res["video_id"]

    with open(file_path, "rb") as f:
        video_bytes = f.read()
    up_req = urllib.request.Request(f"https://rupload.facebook.com/video-upload/v27.0/{video_id}", data=video_bytes, method="POST")
    up_req.add_header("Authorization", f"OAuth {token}")
    up_req.add_header("offset", "0")
    up_req.add_header("file_size", str(file_size))
    up_req.add_header("Content-Type", "application/octet-stream")
    with urllib.request.urlopen(up_req, timeout=180) as up_resp:
        up_json = json.loads(up_resp.read().decode("utf-8"))
        if not up_json.get("success"):
            raise RuntimeError(f"Upload biner gagal: {up_json}")

    fin_res = _api_post(base_url, {
        "access_token": token,
        "video_id": video_id,
        "upload_phase": "finish",
        "video_state": "PUBLISHED",
        "description": caption[:2200]
    })
    if not fin_res.get("success"):
        raise RuntimeError(f"Publish Reels gagal: {fin_res}")

    print(f"[FB Reels] Sukses terbit! Video ID: {video_id}")
    return video_id

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--caption", default="Fakta Menarik Hari Ini! #reels #faktaunik #viral")
    args = ap.parse_args()
    publish_facebook_reel(args.file, args.caption)
