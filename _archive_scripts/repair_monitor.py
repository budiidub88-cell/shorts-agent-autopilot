path = r"C:\ShortsAgent\monitor.py"
code = open(path, "r", encoding="utf-8-sig").read()

# 1. Bersihkan blok sisipan sebelumnya jika masih tersisa
if "seen_names = {x.get(" in code:
    start_idx = code.find("seen_names = {x.get(")
    end_marker = 'files.sort(key=lambda x: str(x.get("created", "")), reverse=True)'
    end_idx = code.find(end_marker)
    if end_idx != -1:
        line_start = code.rfind("\n", 0, start_idx)
        line_end = code.find("\n", end_idx)
        code = code[:line_start] + code[line_end:]

# 2. Pastikan upload_time ikut disertakan di files.append untuk file lokal
if '"upload_time":' not in code:
    code = code.replace(
        '"tiktok": up.get("tiktok", ""),',
        '"tiktok": up.get("tiktok", ""), "upload_time": up.get("timestamp", ""),'
    )

# 3. Sisipkan logika riwayat cloud tepat sebelum baris yang memuat '"files": files'
lines = code.splitlines()
out_lines = []
inserted = False
for line in lines:
    if not inserted and ('"files": files' in line or "'files': files" in line):
        idx = len(out_lines)
        while idx > 0 and not out_lines[idx - 1].lstrip().startswith(("return ", "payload =", "data =", "res =")):
            idx -= 1
        target_idx = idx - 1 if idx > 0 else len(out_lines)
        ref_line = out_lines[target_idx] if target_idx < len(out_lines) else line
        indent = ref_line[:len(ref_line) - len(ref_line.lstrip())]

        snippet = [
            f"{indent}seen_names = {{x.get('name') for x in files}}",
            f"{indent}for up in uploads:",
            f"{indent}    fname = up.get('file', '')",
            f"{indent}    if fname and fname not in seen_names:",
            f"{indent}        seen_names.add(fname)",
            f"{indent}        files.append({{",
            f"{indent}            'name': fname,",
            f"{indent}            'title': up.get('title') or fname,",
            f"{indent}            'description': up.get('description', ''),",
            f"{indent}            'created': up.get('timestamp', '-'),",
            f"{indent}            'upload_time': up.get('timestamp', ''),",
            f"{indent}            'size_mb': 0,",
            f"{indent}            'yt_url': up.get('url', ''),",
            f"{indent}            'privacy': up.get('privacy', 'public'),",
            f"{indent}            'tiktok': up.get('tiktok', ''),",
            f"{indent}            'tiktok_time': up.get('tiktok_time', ''),",
            f"{indent}            'fb_reels': up.get('fb_reels', ''),",
            f"{indent}            'views': up.get('yt_views', up.get('views', 0)),",
            f"{indent}            'likes': up.get('yt_likes', up.get('likes', 0)),",
            f"{indent}            'tt_views': up.get('tt_views', 0),",
            f"{indent}            'tt_likes': up.get('tt_likes', 0),",
            f"{indent}            'tt_comments': up.get('tt_comments', 0)",
            f"{indent}        }})",
            f"{indent}files.sort(key=lambda x: str(x.get('created', '')), reverse=True)"
        ]
        out_lines = out_lines[:target_idx] + snippet + out_lines[target_idx:]
        inserted = True
    out_lines.append(line)

open(path, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
print("BERHASIL: monitor.py diperbaiki & siap dijalankan!")
