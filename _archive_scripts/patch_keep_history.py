import os, json

path = r"C:\ShortsAgent\monitor.py"
code = open(path, "r", encoding="utf-8-sig").read()

# Sisipkan logika penggabungan riwayat uploads.json yang file lokalnya sudah dihapus
merge_snippet = """
    seen_names = {x.get("name") for x in files}
    for up in uploads:
        fname = up.get("file", "")
        if fname and fname not in seen_names:
            seen_names.add(fname)
            files.append({
                "name": fname,
                "title": up.get("title") or fname,
                "description": up.get("description", ""),
                "created": up.get("timestamp", "-"),
                "upload_time": up.get("timestamp", ""),
                "size_mb": 0,
                "yt_url": up.get("url", ""),
                "privacy": up.get("privacy", "public"),
                "tiktok": up.get("tiktok", ""),
                "tiktok_time": up.get("tiktok_time", ""),
                "fb_reels": up.get("fb_reels", ""),
                "views": up.get("yt_views", up.get("views", 0)),
                "likes": up.get("yt_likes", up.get("likes", 0)),
                "tt_views": up.get("tt_views", 0),
                "tt_likes": up.get("tt_likes", 0),
                "tt_comments": up.get("tt_comments", 0)
            })
    files.sort(key=lambda x: str(x.get("created", "")), reverse=True)
"""

if "seen_names = {x.get(\"name\") for x in files}" not in code:
    # Cari baris sebelum return / jsonify yang mengembalikan dictionary files
    target = '"files": files'
    if target in code:
        idx = code.find(target)
        line_start = code.rfind("\n", 0, idx)
        # Mundur ke awal statement return / dict
        stmt_start = code.rfind("\n", 0, line_start)
        code = code[:stmt_start] + "\n" + merge_snippet + code[stmt_start:]
        open(path, "w", encoding="utf-8").write(code)
        print("BERHASIL: monitor.py diperbarui agar riwayat video yang sudah dihapus dari harddisk tetap tampil di tabel!")
    else:
        print("PERINGATAN: Pola '\"files\": files' tidak ditemukan, periksa struktur monitor.py.")
else:
    print("INFO: Logika riwayat cloud sudah aktif di monitor.py.")
