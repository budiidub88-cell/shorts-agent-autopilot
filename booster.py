import os
import re
import subprocess
import shutil

def _trim_word_boundary(text: str, max_len: int) -> str:
    s = re.sub(r"\s+", " ", (text or "")).strip()
    if len(s) <= max_len:
        return s
    cut = s[:max_len].rstrip()
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0].rstrip(" ,;:-")
    return cut or s[:max_len].strip()

def clean_hook_title(title: str) -> str:
    raw = re.sub(r"\s+", " ", (title or "")).strip()
    has_shorts = bool(re.search(r"#shorts\b", raw, flags=re.I))
    core = re.sub(r"#shorts\b", "", raw, flags=re.I).strip(" -|")
    core = _trim_word_boundary(core, 72)
    if has_shorts or True:
        combined = f"{core} #Shorts".strip()
    return _trim_word_boundary(combined, 95)

def boost_description(description: str) -> str:
    desc = (description or '').strip()
    cta = "Menurut kalian bagian mana yang paling mengejutkan? Tulis di komentar! 👇\n#shorts #faktaunik #edukasi"
    if "Tulis di komentar" not in desc:
        desc = f"{desc}\n\n{cta}"
    return desc

def optimize_video_loop(video_path: str):
    if not os.path.exists(video_path):
        return
    tmp_path = video_path.replace(".mp4", "_opt.mp4")
    try:
        probe = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", video_path
        ], text=True).strip()
        duration = float(probe)
        target_dur = max(5.0, duration - 0.18)

        cmd = [
            "ffmpeg", "-y", "-i", video_path,
            "-t", f"{target_dur:.2f}",
            "-c:v", "libx264", "-preset", "fast", "-crf", "27",
            "-maxrate", "1600k", "-bufsize", "3200k",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "96k",
            "-movflags", "+faststart",
            "-map_metadata", "-1",
            tmp_path
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        if os.path.exists(tmp_path) and os.path.getsize(tmp_path) > 50_000:
            shutil.move(tmp_path, video_path)
            print(f"[FYP Booster] Seamless loop & faststart aktif: {os.path.basename(video_path)}")
    except Exception as e:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        print(f"[FYP Booster] Dilewati ({e})")
