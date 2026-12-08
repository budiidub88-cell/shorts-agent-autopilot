import re, subprocess

path = r"C:\ShortsAgent\monitor.py"
code = open(path, "r", encoding="utf-8-sig").read()

# Bersihkan sisa patch rec.get yang menyebabkan API /api/status error
code = code.replace('"tiktok": rec.get("tiktok", ""), "tiktok_time": rec.get("tiktok_time", ""), "fb_reels": rec.get("fb_reels", ""), ', '')
code = code.replace('rec.get("yt_views", rec.get("views", 0))', 'rec.get("views", 0)')
code = code.replace("rec.get('yt_views', rec.get('views', 0))", "rec.get('views', 0)")
code = code.replace('rec.get("yt_likes", rec.get("likes", 0))', 'rec.get("likes", 0)')
code = code.replace("rec.get('yt_likes', rec.get('likes', 0))", "rec.get('likes', 0)")

# Deteksi variabel dict di dalam loop files di monitor.py
match = re.search(r'([a-zA-Z_][a-zA-Z0-9_]*)\.get\(["\']url["\']', code)
v = match.group(1) if match else "u"

# Sisipkan field tiktok, tiktok_time, fb_reels, upload_time, dan perbaiki views/likes
if f'"tiktok": {v}.get' not in code:
    code = code.replace(
        '"yt_url":',
        f'"tiktok": {v}.get("tiktok", ""), "tiktok_time": {v}.get("tiktok_time", ""), "fb_reels": {v}.get("fb_reels", ""), "upload_time": {v}.get("timestamp", ""), "yt_url":'
    )
code = code.replace(f'{v}.get("views", 0)', f'{v}.get("yt_views", {v}.get("views", 0))')
code = code.replace(f"{v}.get('views', 0)", f"{v}.get('yt_views', {v}.get('views', 0))")
code = code.replace(f'{v}.get("likes", 0)', f'{v}.get("yt_likes", {v}.get("likes", 0))')
code = code.replace(f"{v}.get('likes', 0)", f"{v}.get('yt_likes', {v}.get('likes', 0))")

open(path, "w", encoding="utf-8").write(code)
print(f"BERHASIL: monitor.py diperbaiki (variabel '{v}')!")
