import os
﻿import http.server, json, os, re, subprocess
from datetime import datetime
from urllib.parse import unquote

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(WORK_DIR, "output")
HISTORY_FILE = os.path.join(WORK_DIR, "history.json")
UPLOADS_FILE = os.path.join(WORK_DIR, "uploads.json")
TOKEN_FILE = os.path.join(WORK_DIR, "token.json")
HTML_FILE = os.path.join(WORK_DIR, "index.html")
PORT = 8099
ACCESS_PIN = "123456"

def load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8-sig") as f: return json.load(f)
        except Exception: return default
    return default

def get_task_status():
    try:
        res = subprocess.check_output(["powershell", "-NoProfile", "-Command", "(Get-ScheduledTask -TaskName 'YouTubeShortsAutopilot' -ErrorAction SilentlyContinue).State"], text=True, timeout=4).strip()
        return res if res else "Belum Terdaftar"
    except Exception: return "Tidak Diketahui"

def get_yt_stats(video_ids):
    stats_map = {}
    clean_ids = [v for v in video_ids if v]
    if not clean_ids or not os.path.exists(TOKEN_FILE): return stats_map
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        yt = build("youtube", "v3", credentials=Credentials.from_authorized_user_file(TOKEN_FILE))
        res = yt.videos().list(part="statistics", id=",".join(clean_ids[:50])).execute()
        for item in res.get("items", []):
            st = item.get("statistics", {})
            stats_map[item["id"]] = {"views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0))}
    except Exception: pass
    return stats_map
LOGIN_PAGE = """<!DOCTYPE html><html lang="id"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><title>Login</title><style>body{font-family:'Segoe UI',sans-serif;background:#0f172a;color:#e2e8f0;display:flex;align-items:center;justify-content:center;height:100vh;margin:0}.box{background:#1e293b;padding:28px;border-radius:14px;border:1px solid #334155;width:300px;text-align:center}input{width:100%;padding:12px;margin:14px 0;border-radius:8px;border:1px solid #475569;background:#0f172a;color:#fff;font-size:1.1rem;text-align:center;box-sizing:border-box}button{width:100%;padding:12px;border:none;border-radius:8px;background:#2563eb;color:#fff;font-weight:600;cursor:pointer}</style></head><body><div class="box"><h3 style="margin:0;color:#38bdf8">Shorts Autopilot Online</h3><p style="font-size:0.85rem;color:#94a3b8">Masukkan PIN Akses</p><input type="password" id="pin" placeholder="******" autofocus onkeydown="if(event.key==='Enter')login()"><button onclick="login()">Masuk</button><p id="err" style="color:#f87171;font-size:0.82rem"></p></div><script>async function login(){const r=await fetch('/api/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({pin:document.getElementById('pin').value})});if(r.ok)location.reload();else document.getElementById('err').textContent='PIN salah';}</script></body></html>"""

class MonitorHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args): pass
    def is_authorized(self):
        host = self.headers.get("Host", "")
        if host.startswith("127.0.0.1") or host.startswith("localhost"): return True
        return (f"shorts_pin={ACCESS_PIN}" in self.headers.get("Cookie", "")) or (f"pin={ACCESS_PIN}" in self.path)

    def do_POST(self):
        if self.path == "/api/login":
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode("utf-8"))
            if str(body.get("pin", "")) == ACCESS_PIN:
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Set-Cookie", f"shorts_pin={ACCESS_PIN}; Path=/; Max-Age=2592000; SameSite=Lax"); self.end_headers(); self.wfile.write(b'{"ok":true}')
            else:
                self.send_response(401); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b'{"ok":false}')
            return
        if not self.is_authorized(): self.send_error(403); return
        if self.path == "/api/run":
            subprocess.Popen(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(WORK_DIR, "run-agent.ps1")], cwd=WORK_DIR)
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b'{"status":"started"}')


    def do_HEAD(self):
        if not self.is_authorized():
            self.send_response(401); self.end_headers(); return
        if self.path.startswith("/video/"):
            clean_vpath = self.path.split("?", 1)[0]
            filepath = os.path.join(OUTPUT_DIR, os.path.basename(unquote(clean_vpath[len("/video/"):])))
            if not os.path.exists(filepath): self.send_error(404); return
            self.send_response(200)
            self.send_header("Content-Type", "video/mp4")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(os.path.getsize(filepath)))
            self.end_headers()
            return
        self.send_response(200); self.end_headers()

    def do_GET(self):
        if not self.is_authorized():
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(LOGIN_PAGE.encode("utf-8")); return
        if self.path.startswith("/api/data"):
            history = load_json(HISTORY_FILE, {"titles": [], "video_ids": [], "bgm_ids": []})
            uploads_raw = load_json(UPLOADS_FILE, [])
            uploads = uploads_raw if isinstance(uploads_raw, list) else [uploads_raw]
            upload_map = {u.get("file"): u for u in uploads if isinstance(u, dict)}
            yt_stats = get_yt_stats([u.get("video_id") for u in uploads if isinstance(u, dict) and u.get("video_id")])
            files = []
            if os.path.exists(OUTPUT_DIR):
                for name in sorted(os.listdir(OUTPUT_DIR), reverse=True):
                    if name.endswith(".mp4"):
                        full = os.path.join(OUTPUT_DIR, name)
                        stat = os.stat(full)
                        up = upload_map.get(name, {})
                        st = yt_stats.get(up.get("video_id", ""), {"views": 0, "likes": 0})


                        files.append({"name": name, "size_mb": round(stat.st_size/(1024*1024), 2), "created": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"), "title": up.get("title", name), "description": up.get("description", "Konten otomatis YouTube Shorts Autopilot."), "tiktok": up.get("tiktok", ""), "upload_time": up.get("timestamp", ""), "tiktok_time": up.get("tiktok_time", ""), "fb_reels": up.get("fb_reels", ""), "yt_url": up.get("url", ""), "privacy": up.get("privacy", "local"), "views": st["views"], "likes": st["likes"]})
            seen_names = {x.get("name") for x in files}
            for up in uploads:
                if not isinstance(up, dict): continue
                fname = up.get("file", "")
                if fname and fname not in seen_names:
                    seen_names.add(fname)
                    st = yt_stats.get(up.get("video_id", ""), {"views": up.get("yt_views", 0), "likes": up.get("yt_likes", 0)})
                    files.append({
                        "name": fname,
                        "size_mb": 0,
                        "created": up.get("timestamp", "-"),
                        "title": up.get("title") or fname,
                        "description": up.get("description", "Konten otomatis YouTube Shorts Autopilot."),
                        "tiktok": up.get("tiktok", ""),
                        "upload_time": up.get("timestamp", ""),
                        "tiktok_time": up.get("tiktok_time", ""),
                        "fb_reels": up.get("fb_reels", ""),
                        "yt_url": up.get("url", ""),
                        "privacy": up.get("privacy", "public"),
                        "views": st.get("views", up.get("yt_views", 0)),
                        "likes": st.get("likes", up.get("yt_likes", 0)),
                        "tt_views": up.get("tt_views", 0),
                        "tt_likes": up.get("tt_likes", 0),
                        "tt_comments": up.get("tt_comments", 0)
                    })
            files.sort(key=lambda x: str(x.get("created", "")), reverse=True)
            payload = {"total_renders": len(files), "total_uploads": len([u for u in uploads if isinstance(u, dict) and u.get("url")]), "total_views": sum(v["views"] for v in yt_stats.values()), "unique_titles": len(history.get("titles", [])), "unique_bgms": len(history.get("bgm_ids", [])), "has_token": os.path.exists(TOKEN_FILE), "task_status": get_task_status(), "files": files}
            self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8"); self.end_headers(); self.wfile.write(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
        elif self.path.startswith("/video/"):
            clean_vpath = self.path.split("?", 1)[0]
            filepath = os.path.join(OUTPUT_DIR, os.path.basename(unquote(clean_vpath[len("/video/"):])))
            if not os.path.exists(filepath): self.send_error(404); return
            file_size = os.path.getsize(filepath)
            range_header = self.headers.get("Range")
            if range_header:
                m = re.search(r"bytes=(\d+)-(\d*)", range_header)
                start = int(m.group(1)) if m else 0
                end = min(int(m.group(2)) if m and m.group(2) else file_size - 1, file_size - 1)
                self.send_response(206); self.send_header("Content-Type", "video/mp4"); self.send_header("Accept-Ranges", "bytes"); self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}"); self.send_header("Content-Length", str(end - start + 1)); self.end_headers()
                with open(filepath, "rb") as f: f.seek(start); self.wfile.write(f.read(end - start + 1))
            else:
                self.send_response(200); self.send_header("Content-Type", "video/mp4"); self.send_header("Accept-Ranges", "bytes"); self.send_header("Content-Length", str(file_size)); self.end_headers()
                with open(filepath, "rb") as f: self.wfile.write(f.read())
        else:
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Cache-Control", "no-store"); self.send_header("Set-Cookie", f"shorts_pin={ACCESS_PIN}; Path=/; Max-Age=2592000; SameSite=Lax") if f"pin={ACCESS_PIN}" in self.path else None; self.end_headers()
            with open(HTML_FILE, "rb") as f: self.wfile.write(f.read())

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("0.0.0.0", PORT), MonitorHandler).serve_forever()

