path = r"C:\ShortsAgent\monitor.py"
code = open(path, "r", encoding="utf-8-sig").read()

# Tambahkan do_HEAD jika belum ada
if "def do_HEAD(self):" not in code:
    head_method = '''    def do_HEAD(self):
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

    def do_GET(self):'''
    code = code.replace("    def do_GET(self):", head_method, 1)

# Set cookie shorts_pin otomatis saat mengakses URL dengan ?pin=123456
if "Set-Cookie" not in code:
    code = code.replace(
        'self.send_header("Cache-Control", "no-store"); self.end_headers()',
        'self.send_header("Cache-Control", "no-store")\n            if f"pin={ACCESS_PIN}" in self.path: self.send_header("Set-Cookie", f"shorts_pin={ACCESS_PIN}; Path=/; Max-Age=86400; SameSite=Lax")\n            self.end_headers()'
    )

open(path, "w", encoding="utf-8").write(code)
print("BERHASIL: do_HEAD dan Set-Cookie dipasang di monitor.py!")
