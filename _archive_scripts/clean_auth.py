path = r"C:\ShortsAgent\monitor.py"
lines = open(path, "r", encoding="utf-8-sig").read().splitlines()

# Buang baris sampah di dalam is_authorized (antara line 47 dan return shorts_pin)
cleaned = []
in_bad_block = False
for line in lines:
    if line.strip() == 'if host.startswith("127.0.0.1") or host.startswith("localhost"): return True':
        cleaned.append(line)
        in_bad_block = True
        continue
    if in_bad_block:
        if line.lstrip().startswith('return (f"shorts_pin='):
            in_bad_block = False
            cleaned.append(line)
        continue
    cleaned.append(line)

open(path, "w", encoding="utf-8").write("\n".join(cleaned) + "\n")
print("BERHASIL: Baris salah tempat di is_authorized() dihapus!")
