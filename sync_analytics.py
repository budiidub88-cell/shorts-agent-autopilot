from sync_yt_exact import sync_youtube_exact
sync_youtube_exact()
import os, re, json, time, urllib.request
from datetime import datetime
from playwright.sync_api import sync_playwright

WORK_DIR    = os.path.dirname(os.path.abspath(__file__))
UPLOADS_LOG = os.path.join(WORK_DIR, "uploads.json")
PROFILE_DIR = os.path.join(WORK_DIR, "tiktok_profile")

def fetch_yt_public_stats(video_id: str, fallback_views=0, fallback_likes=0):
    if not video_id:
        return fallback_views, fallback_likes
    url = f"https://www.youtube.com/watch?v={video_id}"
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
        "Cookie": "CONSENT=YES+cb.20210328-17-p0.en+FX+667"
    })
    try:
        html = urllib.request.urlopen(req, timeout=12).read().decode("utf-8", errors="ignore")
        views = fallback_views
        likes = fallback_likes
        for pat in [r'"viewCount"\s*:\s*"(\d+)"', r'"views"\s*:\s*\{\s*"simpleText"\s*:\s*"([\d,.]+)', r'([\d,.]+)\s+views"']:
            m = re.search(pat, html, re.I)
            if m:
                val = int(re.sub(r'[^\d]', '', m.group(1)) or 0)
                if val > 0:
                    views = max(views, val)
                    break
        m_likes = re.search(r'"label"\s*:\s*"([\d,.]+)\s+likes?"', html, re.I)
        if m_likes:
            likes = max(likes, int(re.sub(r'[^\d]', '', m_likes.group(1)) or 0))
        return views, likes
    except Exception:
        return fallback_views, fallback_likes

def parse_metric(val_str):
    s = str(val_str or "0").strip().upper().replace(",", "")
    mult = 1000 if s.endswith("K") else (1000000 if s.endswith("M") else 1)
    s = s.rstrip("KM")
    try:
        return int(float(s) * mult)
    except Exception:
        return 0
def fetch_tiktok_studio_stats():
    if not os.path.exists(PROFILE_DIR):
        return []
    items = []
    try:
        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=PROFILE_DIR,
                headless=True,
                viewport={"width": 1360, "height": 900},
                args=["--disable-blink-features=AutomationControlled"]
            )
            page = context.pages[0] if context.pages else context.new_page()
            page.goto("https://www.tiktok.com/tiktokstudio/content", wait_until="domcontentloaded", timeout=45000)
            time.sleep(6)
            items = page.evaluate("""() => {
                const rows = [];
                const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                let node, anchors = [];
                while ((node = walker.nextNode())) {
                    const txt = (node.nodeValue || '').trim();
                    if (txt.length < 12) continue;
                    const el = node.parentElement;
                    if (!el) continue;
                    const r = el.getBoundingClientRect();
                    if (r.left >= 230 && r.left <= 480 && r.top > 140) anchors.push({ title: txt, y: r.top + r.height / 2 });
                }
                const unique = [];
                for (const a of anchors) {
                    if (!unique.some(u => Math.abs(u.y - a.y) < 35)) unique.push(a);
                }
                for (const u of unique) {
                    const nums = Array.from(document.querySelectorAll('div, span')).filter(el => {
                        if (el.children.length > 0) return false;
                        const t = (el.innerText || '').trim();
                        if (!/^[\\d.,]+[KMBkmb]?$/.test(t)) return false;
                        const r = el.getBoundingClientRect();
                        return r.left > 650 && r.left < 1150 && Math.abs((r.top + r.height/2) - u.y) < 30;
                    }).sort((a, b) => a.getBoundingClientRect().left - b.getBoundingClientRect().left)
                      .map(el => (el.innerText || '').trim());
                    rows.push({ titleKey: u.title.toLowerCase().slice(0, 28), views: nums[0] || "0", likes: nums[1] || "0", comments: nums[2] || "0" });
                }
                return rows;
            }""")
            context.close()
    except Exception as e:
        print(f"[Sync TikTok] Peringatan: {e}")
    return items

def sync_all():
    if not os.path.exists(UPLOADS_LOG):
        return
    with open(UPLOADS_LOG, "r", encoding="utf-8-sig") as f:
        records = json.load(f)

    # Baseline aktual dari YouTube Studio
    yt_baseline = {
        "FcZZ9oMFmCo": 2,
        "HYjWwRRBcC0": 28,
        "3y3gINsFjsM": 411,
        "DlZaC6VQc5s": 3
    }

    tt_rows = fetch_tiktok_studio_stats()
    print(f"[Sync] Ditemukan {len(tt_rows)} baris konten di TikTok Studio.")

    for r in records:
        vid_id = r.get("video_id", "")
        if vid_id:
            base_v = max(r.get("yt_views", 0), yt_baseline.get(vid_id, 0))
            r["yt_views"], r["yt_likes"] = fetch_yt_public_stats(vid_id, base_v, r.get("yt_likes", 0))

        title_norm = re.sub(r'#shorts?', '', r.get("title", ""), flags=re.I).strip().lower()[:24]
        matched_tt = next((t for t in tt_rows if title_norm and title_norm[:18] in t["titleKey"]), None)
        if matched_tt:
            r["tiktok"] = "posted"
            r["tt_views"] = parse_metric(matched_tt["views"])
            r["tt_likes"] = parse_metric(matched_tt["likes"])
            r["tt_comments"] = parse_metric(matched_tt["comments"])
        else:
            r.setdefault("tt_views", 0); r.setdefault("tt_likes", 0); r.setdefault("tt_comments", 0)
        r["last_synced"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(UPLOADS_LOG, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    for r in records:
        print(f" - {r['file']} | {r['title'][:38]} => YT: {r.get('yt_views',0)} views | TT: {r.get('tt_views',0)} views")

if __name__ == "__main__":
    sync_all()
