path = r"C:\ShortsAgent\monitor.py"
lines = open(path, "r", encoding="utf-8-sig").read().splitlines()
out = []
inserted = False

for line in lines:
    if not inserted and line.lstrip().startswith('payload = {"total_renders":'):
        indent = line[:len(line) - len(line.lstrip())]
        block = [
            f'{indent}seen_names = {{x.get("name") for x in files}}',
            f'{indent}for up in uploads:',
            f'{indent}    if not isinstance(up, dict): continue',
            f'{indent}    fname = up.get("file", "")',
            f'{indent}    if fname and fname not in seen_names:',
            f'{indent}        seen_names.add(fname)',
            f'{indent}        st = yt_stats.get(up.get("video_id", ""), {{"views": up.get("yt_views", 0), "likes": up.get("yt_likes", 0)}})',
            f'{indent}        files.append({{',
            f'{indent}            "name": fname,',
            f'{indent}            "size_mb": 0,',
            f'{indent}            "created": up.get("timestamp", "-"),',
            f'{indent}            "title": up.get("title") or fname,',
            f'{indent}            "description": up.get("description", "Konten otomatis YouTube Shorts Autopilot."),',
            f'{indent}            "tiktok": up.get("tiktok", ""),',
            f'{indent}            "upload_time": up.get("timestamp", ""),',
            f'{indent}            "tiktok_time": up.get("tiktok_time", ""),',
            f'{indent}            "fb_reels": up.get("fb_reels", ""),',
            f'{indent}            "yt_url": up.get("url", ""),',
            f'{indent}            "privacy": up.get("privacy", "public"),',
            f'{indent}            "views": st.get("views", up.get("yt_views", 0)),',
            f'{indent}            "likes": st.get("likes", up.get("yt_likes", 0)),',
            f'{indent}            "tt_views": up.get("tt_views", 0),',
            f'{indent}            "tt_likes": up.get("tt_likes", 0),',
            f'{indent}            "tt_comments": up.get("tt_comments", 0)',
            f'{indent}        }})',
            f'{indent}files.sort(key=lambda x: str(x.get("created", "")), reverse=True)'
        ]
        out.extend(block)
        inserted = True
    out.append(line)

open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("BERHASIL: Riwayat cloud ditambahkan ke tabel!" if inserted else "GAGAL: Baris payload tidak ditemukan.")
