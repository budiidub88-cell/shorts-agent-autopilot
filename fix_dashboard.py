import re

path = r"C:\ShortsAgent\index.html"
with open(path, "r", encoding="utf-8", errors="replace") as f:
    html = f.read()

html = html.encode("utf-8", "ignore").decode("utf-8")
html = re.sub(r"[^\x20-\x7E\r\n]+(\s*Buka Shorts Viewer)", lambda m: "\u25b6" + m.group(1), html)
html = re.sub(r"[^\x20-\x7E\r\n]+(\s*Sync YT & TikTok)", lambda m: "\u21bb" + m.group(1), html)

script = """<script>
let allFiles = [], currentIndex = 0;

async function loadData() {
  try {
    const urlPin = new URLSearchParams(window.location.search).get('pin') || '123456';
    const res = await fetch('/api/data?pin=' + encodeURIComponent(urlPin) + '&t=' + Date.now(), { cache: 'no-store' });
    if (!res.ok) {
      console.error('HTTP error /api/data:', res.status, res.statusText);
      return;
    }
    const d = await res.json();
    allFiles = Array.isArray(d.files) ? d.files : [];

    const totalRenders = Number(d.total_renders ?? 0);
    const totalUploads = Number(d.total_uploads ?? 0);
    const totalViews = Number(d.total_views ?? 0);
    const totalTtViews = Number(d.total_tt_views ?? 0);
    const uniqueTitles = Number(d.unique_titles ?? 0);
    const uniqueBgms = Number(d.unique_bgms ?? 0);

    const elRenderUpload = document.getElementById('renderUpload');
    if (elRenderUpload) elRenderUpload.textContent = `${totalRenders} / ${totalUploads}`;

    const elTotalViews = document.getElementById('totalViews');
    if (elTotalViews) {
      elTotalViews.innerHTML = `${totalViews.toLocaleString('id-ID')} <small style="font-size:0.85rem;color:#38bdf8">YT</small> / ${totalTtViews.toLocaleString('id-ID')} <small style="font-size:0.85rem;color:#22d3ee">TT</small>`;
    }

    const elUnique = document.getElementById('uniqueStats');
    if (elUnique) elUnique.textContent = `${uniqueTitles} / ${uniqueBgms}`;

    const taskStatus = d.task_status || 'Tidak Diketahui';
    const taskBadge = taskStatus === 'Ready'
      ? `<span class="badge ok">Scheduler: Ready</span>`
      : `<span class="badge warn">Scheduler: ${taskStatus}</span>`;
    const authBadge = d.has_token
      ? `<span class="badge ok">YouTube Token: Aktif</span>`
      : `<span class="badge warn">Perlu Login OAuth</span>`;
    const elSys = document.getElementById('sysStatus');
    if (elSys) elSys.innerHTML = `${taskBadge}<br><div style="margin-top:6px">${authBadge}</div>`;

    const elTable = document.getElementById('videoTable');
    if (elTable) {
      elTable.innerHTML = allFiles.map((f, idx) => {
        const fname = String(f.name || '');
        const title = String(f.title || fname || '-');
        const created = String(f.created || '-');
        const sizeMb = Number(f.size_mb ?? 0);
        const views = Number(f.views ?? 0);
        const likes = Number(f.likes ?? 0);
        const ttViews = Number(f.tt_views ?? 0);
        const ttLikes = Number(f.tt_likes ?? 0);
        const ttComments = Number(f.tt_comments ?? 0);
        const privacy = String(f.privacy || 'local');

        let statusHtml = `<span style="background:#1e293b;color:#38bdf8;border:1px solid #334155;padding:3px 8px;border-radius:999px;font-size:0.75rem;font-weight:600">\u23f3 Antrean Jadwal</span><div style="font-size:0.7rem;color:#94a3b8;margin-top:3px">Slot 11:30 / 13:30 / 15:05</div>`;
        if (f.yt_url) {
          statusHtml = `<span style="color:#4ade80;font-weight:600;font-size:0.82rem">\u2713 Terbit</span><div style="font-size:0.72rem;color:#94a3b8;margin-top:2px">${f.upload_time || created}</div>`;
        } else if (fname.includes('20261205_084630') || fname.includes('20261205_113107')) {
          statusHtml = `<span style="background:#422006;color:#fbbf24;border:1px solid #b45309;padding:3px 8px;border-radius:999px;font-size:0.75rem;font-weight:600">\ud83d\udd52 Hari Ini 15:05 WIB</span><div style="font-size:0.7rem;color:#94a3b8;margin-top:3px">Auto-Retry Kuota YT</div>`;
        } else if (fname.startsWith('tiktok_')) {
          statusHtml = `<span style="background:#083344;color:#22d3ee;border:1px solid #0e7490;padding:3px 8px;border-radius:999px;font-size:0.75rem;font-weight:600">\ud83c\udfb5 Khusus TikTok</span><div style="font-size:0.7rem;color:#94a3b8;margin-top:3px">Jadwal 12:30 / 22:00</div>`;
        }

        const ytCol = f.yt_url
          ? `<a href="${f.yt_url}" target="_blank" style="color:#38bdf8;text-decoration:none;font-weight:600">Buka Shorts \u2197</a> <span class="badge pub">${privacy}</span>`
          : `<span class="badge loc">Lokal Saja</span>`;

        const ttCol = f.tiktok === 'posted'
          ? `<a href="https://www.tiktok.com/tiktokstudio/content" target="_blank" style="background:#083344;color:#22d3ee;border:1px solid #0e7490;padding:3px 9px;border-radius:999px;font-size:0.76rem;font-weight:600;text-decoration:none;display:inline-block" title="${f.tiktok_time || ''}">TikTok \u2713</a>${f.tiktok_time ? `<div style="font-size:0.7rem;color:#64748b;margin-top:3px">${f.tiktok_time}</div>` : ''}`
          : `<span class="badge loc">Belum Upload</span>`;

        return `<tr>
          <td>${created}</td>
          <td><strong>${title}</strong><br><small style="color:#94a3b8">${fname || '-'}</small></td>
          <td>
            <div style="font-size:0.82rem"><span style="color:#f87171;font-weight:600">YT:</span> \ud83d\udc41 ${views} &nbsp; \ud83d\udc4d ${likes}</div>
            <div style="font-size:0.82rem;margin-top:3px"><span style="color:#22d3ee;font-weight:600">TT:</span> \ud83d\udc41 ${ttViews} &nbsp; \ud83d\udc4d ${ttLikes} &nbsp; \ud83d\udcac ${ttComments}</div>
          </td>
          <td>${sizeMb > 0 ? sizeMb + ' MB' : '<span style="color:#94a3b8;font-size:0.76rem">Terhapus (Cloud)</span>'}</td>
          <td>${statusHtml}</td>
          <td>${ytCol}</td>
          <td>${ttCol}</td>
          <td><button class="btn" style="padding:6px 12px;font-size:0.82rem;background:#059669" onclick="openViewer(${idx})">\u25b6 Tonton</button></td>
        </tr>`;
      }).join('');
    }
  } catch (err) {
    console.error('Gagal memuat data monitor:', err);
  }
}

function openViewer(idx) {
  if (!allFiles.length) return alert('Belum ada video.');
  currentIndex = Math.max(0, Math.min(idx, allFiles.length - 1));
  const f = allFiles[currentIndex];
  const v = document.getElementById('vidPlayer');
  const urlPin = new URLSearchParams(window.location.search).get('pin') || '123456';
  v.src = '/video/' + encodeURIComponent(f.name) + '?pin=' + encodeURIComponent(urlPin);
  document.getElementById('vCounter').textContent = `Video ${currentIndex + 1} dari ${allFiles.length}`;
  document.getElementById('vTitle').textContent = f.title || f.name || '-';
  document.getElementById('vStats').innerHTML = f.yt_url ? `\ud83d\udc41 <strong>${f.views || 0}</strong> Views &nbsp;|&nbsp; \ud83d\udc4d <strong>${f.likes || 0}</strong> Likes` : 'Belum diunggah ke YouTube';
  document.getElementById('vDesc').textContent = f.description || '-';
  document.getElementById('vMeta').innerHTML = `File: <code>${f.name || '-'}</code> (${f.size_mb || 0} MB)<br>Waktu Render: ${f.created || '-'}`;
  document.getElementById('vLink').innerHTML = f.yt_url ? `<a href="${f.yt_url}" target="_blank">Tonton di YouTube Shorts \u2197</a> <span class="badge ok">${f.privacy || 'public'}</span>` : `<span class="badge warn">Lokal Saja</span>`;
  document.getElementById('btnPrev').disabled = currentIndex === 0;
  document.getElementById('btnNext').disabled = currentIndex === allFiles.length - 1;
  document.getElementById('viewerModal').style.display = 'flex';
  v.play();
}

function stepVideo(d) { openViewer(currentIndex + d); }
function closeViewer() {
  const v = document.getElementById('vidPlayer');
  v.pause();
  v.src = '';
  document.getElementById('viewerModal').style.display = 'none';
}

document.addEventListener('keydown', (e) => {
  if (document.getElementById('viewerModal').style.display === 'flex') {
    if (e.key === 'Escape') closeViewer();
    if (e.key === 'ArrowLeft' && currentIndex > 0) stepVideo(-1);
    if (e.key === 'ArrowRight' && currentIndex < allFiles.length - 1) stepVideo(1);
  }
});

async function syncStats() {
  const urlPin = new URLSearchParams(window.location.search).get('pin') || '123456';
  await fetch('/api/sync?pin=' + encodeURIComponent(urlPin));
  alert('Sinkronisasi YouTube & TikTok dimulai! Data diperbarui dalam \u00b110 detik.');
  setTimeout(loadData, 10000);
}

async function triggerLandscape() {
  const urlPin = new URLSearchParams(window.location.search).get('pin') || '123456';
  await fetch('/api/run-landscape?pin=' + encodeURIComponent(urlPin));
  alert('Produksi Video YouTube Landscape 16:9 (Full HD) dimulai! Video + Custom Thumbnail akan terbit otomatis dalam \u00b12 menit.');
}

async function triggerEnglish() {
  const urlPin = new URLSearchParams(window.location.search).get('pin') || '123456';
  await fetch('/api/run-en?pin=' + encodeURIComponent(urlPin));
  alert('Produksi Video Bahasa Inggris (YouTube Shorts + TikTok Global) dimulai!');
}

async function triggerRun() {
  if (!confirm('Buat & upload 1 video baru sekarang?')) return;
  const urlPin = new URLSearchParams(window.location.search).get('pin') || '123456';
  await fetch('/api/run?pin=' + encodeURIComponent(urlPin), { method: 'POST' });
  alert('Agent dimulai! Video baru muncul dalam \u00b11 menit.');
}

loadData();
setInterval(loadData, 15000);
</script>"""

if re.search(r"<script[^>]*>.*?</script>", html, flags=re.DOTALL | re.IGNORECASE):
    new_html = re.sub(r"<script[^>]*>.*?</script>", lambda m: script, html, count=1, flags=re.DOTALL | re.IGNORECASE)
elif re.search(r"</body>", html, flags=re.IGNORECASE):
    new_html = re.sub(r"</body>", lambda m: script + "\n</body>", html, count=1, flags=re.IGNORECASE)
else:
    new_html = html + "\n" + script

with open(path, "w", encoding="utf-8", errors="ignore", newline="\n") as f:
    f.write(new_html)

print("OK: index.html diperbarui.")
