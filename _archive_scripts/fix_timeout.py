path = r"C:\ShortsAgent\monitor.py"
code = open(path, "r", encoding="utf-8-sig").read()

# Tambahkan timeout=5 pada urlopen jika belum ada
code = code.replace("urllib.request.urlopen(req)", "urllib.request.urlopen(req, timeout=5)")
code = code.replace("urllib.request.urlopen(url)", "urllib.request.urlopen(url, timeout=5)")
# Tambahkan timeout=4 pada subprocess.check_output di get_task_status
code = code.replace('text=True).strip()', 'text=True, timeout=4).strip()')

open(path, "w", encoding="utf-8").write(code)
print("BERHASIL: Timeout ditambahkan ke monitor.py!")
