import re

path = r"C:\ShortsAgent\monitor.py"
code = open(path, "r", encoding="utf-8-sig").read()

# Hapus sisipan serve_video_file yang memicu double-header pada else:
code = re.sub(
    r'    def serve_video_file\(self, fpath\):[\s\S]*?\n    def do_GET\(self\):',
    '    def do_GET(self):',
    code
)
code = code.replace(
    '                self.send_response(200); self.send_header("Content-Type", "video/mp4"); self.send_header("Accept-Ranges", "bytes"); self.send_header("Content-Length", str(file_size)); self.end_headers()\n                return self.serve_video_file(filepath)',
    '                self.send_response(200); self.send_header("Content-Type", "video/mp4"); self.send_header("Accept-Ranges", "bytes"); self.send_header("Content-Length", str(file_size)); self.end_headers()\n                with open(filepath, "rb") as f: self.wfile.write(f.read())'
)

# Pastikan path /video/ membuang ?pin=... atau query string sebelum mencari file di OUTPUT_DIR
code = code.replace(
    'filepath = os.path.join(OUTPUT_DIR, os.path.basename(unquote(self.path[len("/video/"):])))',
    'clean_vpath = self.path.split("?", 1)[0]\n            filepath = os.path.join(OUTPUT_DIR, os.path.basename(unquote(clean_vpath[len("/video/"):])))'
)

open(path, "w", encoding="utf-8").write(code)
print("BERHASIL: Rute /video/ dibersihkan dan mendukung query string & HTTP 206 Range!")
