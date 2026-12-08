import os, json

UPLOADS_LOG = r"C:\ShortsAgent\uploads.json"
OUTPUT_DIR  = r"C:\ShortsAgent\output"

def flatten(obj):
    items = []
    if isinstance(obj, list):
        for x in obj:
            items.extend(flatten(x))
    elif isinstance(obj, dict):
        if "value" in obj and isinstance(obj["value"], list):
            items.extend(flatten(obj["value"]))
        elif obj.get("file"):
            items.append(obj)
    return items

raw = []
if os.path.exists(UPLOADS_LOG):
    with open(UPLOADS_LOG, "r", encoding="utf-8-sig") as f:
        raw = flatten(json.load(f))

merged = {}
for r in raw:
    fname = r.get("file", "")
    if not fname or not os.path.exists(os.path.join(OUTPUT_DIR, fname)):
        continue
    cur = merged.get(fname, {})
    # Pertahankan video_id, url, dan judul asli YouTube jika tersedia
    vid_id = r.get("video_id") or cur.get("video_id", "")
    url    = r.get("url") or cur.get("url", "")
    title  = r.get("title") if (r.get("video_id") or not cur.get("video_id")) else cur.get("title", fname)
    desc   = r.get("description") if (r.get("video_id") or not cur.get("video_id")) else cur.get("description", "")
    tiktok = "posted" if (r.get("tiktok") == "posted" or cur.get("tiktok") == "posted") else ""

    merged[fname] = {
        "timestamp": r.get("timestamp") or cur.get("timestamp", ""),
        "title": title,
        "description": desc,
        "file": fname,
        "video_id": vid_id,
        "url": url,
        "privacy": "public" if vid_id else (r.get("privacy") or cur.get("privacy", "local")),
        "tiktok": tiktok
    }

clean_list = sorted(merged.values(), key=lambda x: x.get("timestamp", ""), reverse=True)
with open(UPLOADS_LOG, "w", encoding="utf-8") as f:
    json.dump(clean_list, f, ensure_ascii=False, indent=2)

print(f"SUKSES: {len(clean_list)} video dipulihkan ke uploads.json!")
for item in clean_list:
    print(f" - {item['file']} | YT: {item['url'] or 'Belum'} | TikTok: {item['tiktok']}")
