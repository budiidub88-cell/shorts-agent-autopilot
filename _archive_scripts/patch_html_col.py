path = r"C:\ShortsAgent\index.html"
html = open(path, "r", encoding="utf-8-sig").read()

if "<th>Jadwal Upload</th>" not in html:
    # Tambah header kolom tepat sebelum <th>Status YouTube</th>
    html = html.replace(
        "<th>Status YouTube</th>",
        "<th>Jadwal Upload</th>\n        <th>Status YouTube</th>"
    )

    # Tambahkan logika tampilan jadwal upload di baris tabel
    sched_cell = """<td>${f.yt_url
        ? `<span style="color:#4ade80;font-weight:600;font-size:0.82rem">✓ Terbit</span><div style="font-size:0.72rem;color:#94a3b8;margin-top:2px">${f.upload_time || f.created}</div>`
        : (f.name.includes('20261205_084630') || f.name.includes('20261205_113107')
            ? `<span style="background:#422006;color:#fbbf24;border:1px solid #b45309;padding:3px 8px;border-radius:999px;font-size:0.75rem;font-weight:600">🕒 Hari Ini 15:05 WIB</span><div style="font-size:0.7rem;color:#94a3b8;margin-top:3px">Auto-Retry Kuota YT</div>`
            : (f.name.startsWith('tiktok_')
                ? `<span style="background:#083344;color:#22d3ee;border:1px solid #0e7490;padding:3px 8px;border-radius:999px;font-size:0.75rem;font-weight:600">🎵 Khusus TikTok</span><div style="font-size:0.7rem;color:#94a3b8;margin-top:3px">Jadwal 12:30 / 22:00</div>`
                : `<span style="background:#1e293b;color:#38bdf8;border:1px solid #334155;padding:3px 8px;border-radius:999px;font-size:0.75rem;font-weight:600">⏳ Antrean Jadwal</span><div style="font-size:0.7rem;color:#94a3b8;margin-top:3px">Slot 11:30 / 13:30 / 15:05</div>`))}</td>
      <td>${f.yt_url"""

    html = html.replace("<td>${f.yt_url", sched_cell, 1)
    open(path, "w", encoding="utf-8").write(html)
    print("BERHASIL: Kolom 'Jadwal Upload' ditambahkan ke index.html!")
else:
    print("INFO: Kolom 'Jadwal Upload' sudah ada di index.html.")
