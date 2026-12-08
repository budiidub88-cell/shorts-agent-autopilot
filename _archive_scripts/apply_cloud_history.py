path = r"C:\ShortsAgent\monitor.py"
code = open(path, "r", encoding="utf-8-sig").read()

target = '            payload = {"total_renders": len(files),'
replacement = '''            seen_names = {x.get("name") for x in files}
            for up in uploads:
                if not isinstance(up, dict):
                    continue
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
            payload = {"total_renders": len(files),'''

if "seen_names = {x.get(" not in code and target in code:
    code = code.replace(target, replacement, 1)
    open(path, "w", encoding="utf-8").write(code)
    print("BERHASIL: Blok riwayat cloud disisipkan presisi di monitor.py!")
else:
    print("INFO: Sudah terpasang atau target tidak ditemukan.")
