import re

path = r"C:\ShortsAgent\monitor.py"
code = open(path, "r", encoding="utf-8-sig").read()

range_helper = '''
    def serve_video_file(self, fpath):
        if not os.path.isfile(fpath):
            self.send_error(404, "Video tidak ditemukan")
            return
        file_size = os.path.getsize(fpath)
        range_header = self.headers.get("Range")
        start, end = 0, file_size - 1
        status = 200
        if range_header and range_header.startswith("bytes="):
            parts = range_header.replace("bytes=", "").split("-")
            if parts[0]: start = int(parts[0])
            if len(parts) > 1 and parts[1]: end = int(parts[1])
            end = min(end, file_size - 1)
            status = 206
        length = end - start + 1
        self.send_response(status)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
        self.end_headers()
        with open(fpath, "rb") as f:
            f.seek(start)
            remaining = length
            while remaining > 0:
                chunk = f.read(min(65536, remaining))
                if not chunk: break
                self.wfile.write(chunk)
                remaining -= len(chunk)
'''

if "def serve_video_file" not in code:
    code = code.replace("    def do_GET(self):", range_helper + "\n    def do_GET(self):")
    # Arahkan pengiriman file .mp4 di do_GET ke serve_video_file
    code = re.sub(
        r'with open\(([^,]+),\s*"rb"\)\s*as\s*f:\s*self\.wfile\.write\(f\.read\(\)\)',
        r'return self.serve_video_file(\1)',
        code
    )
    open(path, "w", encoding="utf-8").write(code)
    print("BERHASIL: Dukungan HTTP 206 Range ditambahkan ke monitor.py!")
else:
    print("Info: serve_video_file sudah terpasang.")
