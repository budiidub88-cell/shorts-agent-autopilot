from cover_maker import generate_short_cover
import argparse
import json
import os
import time
from datetime import datetime
from playwright.sync_api import sync_playwright

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILE_DIR = os.path.join(WORK_DIR, "tiktok_profile")
UPLOADS_LOG = os.path.join(WORK_DIR, "uploads.json")

def update_uploads_log(file_path, caption, status="posted"):
    fname = os.path.basename(file_path)
    records = []
    if os.path.exists(UPLOADS_LOG):
        try:
            with open(UPLOADS_LOG, "r", encoding="utf-8-sig") as f:
                records = json.load(f)
        except Exception:
            records = []

    updated = False
    for r in records:
        if r.get("file") == fname:
            r["tiktok"] = status
            r["tiktok_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            updated = True
            break

    if not updated:
        records.insert(0, {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "title": caption[:60],
            "description": caption,
            "file": fname,
            "video_id": "",
            "url": "",
            "privacy": "tiktok-only",
            "tiktok": status,
            "tiktok_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    with open(UPLOADS_LOG, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)

def dismiss_overlays(page):
    for _ in range(4):
        try:
            page.keyboard.press("Escape")
        except Exception:
            pass
        for selector in [
            'div[role="dialog"] button:has-text("Got it")',
            'div[role="dialog"] button:has-text("Mengerti")',
            'div[role="dialog"] button:has-text("Turn on")',
            'div[role="dialog"] button:has-text("Aktifkan")',
            'div[role="dialog"] button:has-text("OK")',
            'div[role="dialog"] button:has-text("Oke")',
            'button[data-test-id="button-close"]',
            'button[aria-label="Close"]',
            'button[aria-label="Tutup"]'
        ]:
            try:
                btn = page.locator(selector).first
                if btn.is_visible(timeout=350):
                    btn.click(force=True)
                    time.sleep(0.4)
            except Exception:
                pass
        try:
            page.evaluate("""() => {
                document.querySelectorAll('#react-joyride-portal, .react-joyride__overlay, .TUXModal-overlay').forEach(el => el.remove());
            }""")
        except Exception:
            pass
        time.sleep(0.4)

def login_tiktok():
    print("=== MODE LOGIN TIKTOK ===")
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=False,
            viewport={"width": 1280, "height": 850},
            args=["--disable-blink-features=AutomationControlled"]
        )
        page = context.pages[0] if context.pages else context.new_page()
        page.goto("https://www.tiktok.com/login", timeout=60000)
        try:
            page.wait_for_event("close", timeout=300000)
        except Exception:
            pass
        context.close()
    print("Sesi login TikTok tersimpan di:", PROFILE_DIR)

def upload_tiktok(file_path, caption):
    if not os.path.exists(PROFILE_DIR):
        raise RuntimeError("Profil TikTok belum login. Jalankan: python upload_tiktok.py --login")

    abs_video = os.path.abspath(file_path)
    if not os.path.exists(abs_video):
        raise FileNotFoundError(f"File video tidak ditemukan: {abs_video}")

    print(f"[TikTok] Mengunggah {os.path.basename(abs_video)}...")
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=False,
            viewport={"width": 1280, "height": 850},
            args=["--disable-blink-features=AutomationControlled"]
        )
        page = context.pages[0] if context.pages else context.new_page()
        page.goto("https://www.tiktok.com/creator-center/upload", wait_until="domcontentloaded", timeout=60000)
        time.sleep(6)
        dismiss_overlays(page)

        file_input = page.locator('input[type="file"][accept*="video"], input[type="file"]').first
        file_input.wait_for(state="attached", timeout=45000)
        file_input.set_input_files(abs_video)

        print("[TikTok] File terkirim, menunggu editor caption...")
        caption_box = page.locator('div.public-DraftEditor-content, div[contenteditable="true"]').first
        caption_box.wait_for(state="visible", timeout=60000)
        time.sleep(2)
        dismiss_overlays(page)

        caption_box.click(force=True)
        time.sleep(0.5)
        page.keyboard.press("Control+A")
        page.keyboard.press("Backspace")
        page.keyboard.type(caption[:2200], delay=15)

        time.sleep(6)
        dismiss_overlays(page)

        post_btn = page.locator('button:has-text("Post"), button:has-text("Posting")').last
        post_btn.wait_for(state="visible", timeout=60000)
        post_btn.scroll_into_view_if_needed()
        post_btn.click(force=True)

        time.sleep(5)
        for confirm_sel in ['div[role="dialog"] button:has-text("Post")', 'div[role="dialog"] button:has-text("Posting")']:
            try:
                cbtn = page.locator(confirm_sel).last
                if cbtn.is_visible(timeout=2000):
                    cbtn.click(force=True)
            except Exception:
                pass

        time.sleep(10)
        context.close()

    update_uploads_log(abs_video, caption, status="posted")
    print("[TikTok] Video berhasil terbit & tersinkronisasi ke dashboard!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--login", action="store_true")
    parser.add_argument("--file")
    parser.add_argument("--caption", default="")
    args = parser.parse_args()

    if args.login:
        login_tiktok()
    elif args.file:
        upload_tiktok(args.file, args.caption)
