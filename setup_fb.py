import urllib.request, json, sys

token = sys.argv[1]
url = f"https://graph.facebook.com/v27.0/me/accounts?fields=id,name,access_token&access_token={token}"
try:
    with urllib.request.urlopen(url, timeout=30) as r:
        data = json.loads(r.read().decode("utf-8"))
    pages = data.get("data", [])
    if not pages:
        print("PERINGATAN: Tidak ada Halaman Facebook (Page) ditemukan pada token ini. Pastikan Anda memilih Page saat Generate Token di Graph API Explorer.")
    else:
        for i, p in enumerate(pages):
            print(f"[{i}] Page Name: {p['name']} | Page ID: {p['id']}")
        chosen = pages[0]
        cfg = {
            "page_id": chosen["id"],
            "page_name": chosen["name"],
            "page_access_token": chosen["access_token"],
            "user_token": token
        }
        with open(r"C:\ShortsAgent\fb_config.json", "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
        print(f"BERHASIL: Konfigurasi tersimpan untuk Halaman '{chosen['name']}' (ID: {chosen['id']})!")
except Exception as e:
    print("ERROR Graph API:", e)
