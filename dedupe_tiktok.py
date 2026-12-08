import os
import re
import time
from playwright.sync_api import sync_playwright

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILE_DIR = os.path.join(WORK_DIR, "tiktok_profile")

def clean_tiktok_duplicates():
    print("=== MENGHAPUS 3 POSTINGAN DUPLIKAT DI TIKTOK STUDIO ===")
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=False,
            viewport={"width": 1360, "height": 900},
            args=["--disable-blink-features=AutomationControlled"]
        )
        page = context.pages[0] if context.pages else context.new_page()
        page.goto("https://www.tiktok.com/tiktokstudio/content", wait_until="domcontentloaded", timeout=60000)
        time.sleep(7)

        deleted_count = 0

        for _ in range(8):
            # Temukan semua teks judul postingan berdasarkan posisi kolom kiri (x: 240..460)
            items = page.evaluate("""() => {
                const results = [];
                const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                let node;
                while ((node = walker.nextNode())) {
                    const txt = (node.nodeValue || '').trim();
                    if (txt.length < 15) continue;
                    const el = node.parentElement;
                    if (!el) continue;
                    const rect = el.getBoundingClientRect();
                    // Kolom judul konten berada di sisi kiri tabel (x antara 230 dan 480)
                    if (rect.left >= 230 && rect.left <= 480 && rect.top > 140 && rect.height > 10) {
                        results.push({
                            key: txt.toLowerCase().slice(0, 32),
                            title: txt,
                            y: rect.top + rect.height / 2
                        });
                    }
                }
                const unique = [];
                for (const r of results) {
                    if (!unique.some(u => Math.abs(u.y - r.y) < 35)) {
                        unique.push(r);
                    }
                }
                return unique.sort((a, b) => a.y - b.y);
            }""")

            if not items:
                print("Daftar postingan tidak terbaca.")
                break

            seen = set()
            dup = None
            for it in items:
                if it["key"] in seen:
                    dup = it
                    break
                seen.add(it["key"])

            if not dup:
                break

            print(f"[DUPLIKAT] Menghapus: {dup['title'][:55]}...")

            # Cari koordinat X, Y ikon titik tiga (...) paling kanan pada baris Y yang sama
            dot_coords = page.evaluate("""(targetY) => {
                const icons = Array.from(document.querySelectorAll('svg, button, div[role="button"]')).filter(el => {
                    const r = el.getBoundingClientRect();
                    return r.width >= 12 && r.width <= 45 && r.height >= 12 && r.height <= 45 &&
                           r.left > 1200 && Math.abs((r.top + r.height / 2) - targetY) < 35;
                }).sort((a, b) => b.getBoundingClientRect().left - a.getBoundingClientRect().left);
                if (icons.length > 0) {
                    const r = icons[0].getBoundingClientRect();
                    return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
                }
                return null;
            }""", dup["y"])

            if not dot_coords:
                print("  -> Ikon titik tiga (...) tidak ditemukan di baris tersebut.")
                break

            # Klik fisik menggunakan mouse Playwright pada koordinat ikon titik tiga
            page.mouse.click(dot_coords["x"], dot_coords["y"])
            time.sleep(1.5)

            # Klik menu "Hapus" atau "Delete"
            del_menu = page.locator('text=/^(Hapus|Delete)$/i').last
            if del_menu.is_visible(timeout=3000):
                del_menu.click(force=True)
                time.sleep(1.5)

                # Konfirmasi tombol merah "Hapus" / "Delete" di dialog konfirmasi
                confirm_btn = page.locator('button').filter(has_text=re.compile(r'^(Hapus|Delete)$', re.I)).last
                if confirm_btn.is_visible(timeout=3000):
                    confirm_btn.click(force=True)
                    deleted_count += 1
                    print("  -> Berhasil dihapus!")
                    time.sleep(4)
                else:
                    print("  -> Tombol konfirmasi Hapus tidak muncul.")
                    break
            else:
                print("  -> Menu Hapus tidak terbuka.")
                break

        print(f"=== SELESAI: {deleted_count} video duplikat berhasil dihapus ===")
        time.sleep(2)
        context.close()

if __name__ == "__main__":
    clean_tiktok_duplicates()
