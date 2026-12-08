targets = [
    r"C:\ShortsAgent\upload_yt.py",
    r"C:\ShortsAgent\run_english_pipeline.py",
    r"C:\ShortsAgent\sync_yt_exact.py"
]

for path in targets:
    code = open(path, "r", encoding="utf-8-sig").read()
    if "cleanup_uploaded_videos" not in code:
        code = "from cleanup_uploaded import cleanup_uploaded_videos\n" + code
        code = code.rstrip() + "\n\ntry:\n    cleanup_uploaded_videos()\nexcept Exception as _ce:\n    print('[Cleanup] Dilewati:', _ce)\n"
        open(path, "w", encoding="utf-8").write(code)
        print("TERPASANG:", path)
    else:
        print("SUDAH ADA:", path)
