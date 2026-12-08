import argparse
import json
import os
import shutil
import tempfile
import time

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(WORK_DIR, "output")
UPLOADS_DB = os.path.join(WORK_DIR, "uploads.json")


def _atomic_write_json(target_path, payload):
    bak_path = target_path + ".bak"
    if os.path.exists(target_path):
        shutil.copy2(target_path, bak_path)

    parent = os.path.dirname(target_path)
    fd, tmp_path = tempfile.mkstemp(prefix=".tmp_uploads_", suffix=".json", dir=parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, target_path)
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def cleanup_uploaded_videos(max_age_days=3, dry_run=False):
    if not os.path.exists(UPLOADS_DB) or not os.path.exists(OUT_DIR):
        print("[Cleanup] uploads.json atau folder output tidak ditemukan.")
        return

    with open(UPLOADS_DB, "r", encoding="utf-8-sig") as f:
        records = json.load(f)

    if not isinstance(records, list):
        print("[Cleanup] Format uploads.json bukan list; dibatalkan.")
        return

    by_file = {r.get("file"): r for r in records if isinstance(r, dict) and r.get("file")}
    now = time.time()
    max_age_sec = max(1, int(max_age_days)) * 86400

    deleted_count = 0
    freed_bytes = 0
    dirty = False

    for fname in sorted(os.listdir(OUT_DIR)):
        if not fname.lower().endswith(".mp4"):
            continue
        fpath = os.path.join(OUT_DIR, fname)
        if not os.path.isfile(fpath):
            continue

        rec = by_file.get(fname)
        age_sec = now - os.path.getmtime(fpath)

        ready_to_delete = False
        reason = ""

        if rec:
            yt_done = bool(rec.get("video_id"))
            tt_done = rec.get("tiktok") == "posted"
            is_tiktok_only = fname.lower().startswith("tiktok_")
            if tt_done if is_tiktok_only else (yt_done and tt_done):
                ready_to_delete = True
                reason = "status unggah selesai"
            elif age_sec >= max_age_sec:
                ready_to_delete = True
                reason = f"usia >= {max_age_days} hari"
        elif age_sec >= max_age_sec:
            ready_to_delete = True
            reason = f"file lama >= {max_age_days} hari"

        if ready_to_delete:
            size = os.path.getsize(fpath)
            if dry_run:
                print(f"[Dry-Run] Akan dihapus ({size / (1024*1024):.2f} MB, {reason}): {fname}")
            else:
                try:
                    os.remove(fpath)
                    if rec is not None:
                        rec["local_deleted"] = True
                        dirty = True
                    deleted_count += 1
                    freed_bytes += size
                    print(f"[Cleanup] Dihapus ({size / (1024*1024):.2f} MB, {reason}): {fname}")
                except Exception as e:
                    print(f"[Cleanup] Gagal menghapus {fname}: {e}")

    if not dry_run and dirty:
        _atomic_write_json(UPLOADS_DB, records)

    prefix = "[Dry-Run]" if dry_run else "[Cleanup]"
    print(f"{prefix} Selesai! Total {deleted_count} video dihapus | Ruang bebas: {freed_bytes / (1024*1024):.2f} MB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-age-days", type=int, default=3)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    cleanup_uploaded_videos(max_age_days=args.max_age_days, dry_run=args.dry_run)
