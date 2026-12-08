import re

path = r"C:\ShortsAgent\monitor.py"
code = open(path, "r", encoding="utf-8-sig").read()

# Hapus sisipan rec.get jika variabel dict di monitor.py bukan bernama rec
match = re.search(r'([a-zA-Z_][a-zA-Z0-9_]*)\.get\(["\']url["\']', code)
var_name = match.group(1) if match else "u"

code = code.replace(
    '"tiktok": rec.get("tiktok", ""), "tiktok_time": rec.get("tiktok_time", ""), "fb_reels": rec.get("fb_reels", ""), ',
    f'"tiktok": {var_name}.get("tiktok", ""), "tiktok_time": {var_name}.get("tiktok_time", ""), "fb_reels": {var_name}.get("fb_reels", ""), '
)
code = code.replace('rec.get("yt_views", rec.get("views", 0))', f'{var_name}.get("yt_views", {var_name}.get("views", 0))')
code = code.replace("rec.get('yt_views', rec.get('views', 0))", f"{var_name}.get('yt_views', {var_name}.get('views', 0))")
code = code.replace('rec.get("yt_likes", rec.get("likes", 0))', f'{var_name}.get("yt_likes", {var_name}.get("likes", 0))')
code = code.replace("rec.get('yt_likes', rec.get('likes', 0))", f"{var_name}.get('yt_likes', {var_name}.get('likes', 0))")

open(path, "w", encoding="utf-8").write(code)
print(f"BERHASIL: Variabel dict disesuaikan ke '{var_name}'!")
