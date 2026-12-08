path = r"C:\ShortsAgent\index.html"
html = open(path, "r", encoding="utf-8-sig").read()
html = html.replace(
    "<td>${f.size_mb} MB</td>",
    "<td>${f.size_mb > 0 ? f.size_mb + ' MB' : '<span style=\"color:#94a3b8;font-size:0.76rem\">Terhapus (Cloud)</span>'}</td>"
)
open(path, "w", encoding="utf-8").write(html)
print("BERHASIL: Tampilan ukuran file lokal di dashboard disesuaikan!")
