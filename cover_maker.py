import os
import re
import textwrap
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

def _get_font(size: int):
    candidates = [
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\seguibl.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def _extract_hook_words(title: str) -> str:
    clean = re.sub(r'#\w+', '', title or '').strip()
    clean = re.sub(r'[^\w\s?!]', '', clean).strip()
    words = clean.split()
    return " ".join(words[:4]).upper() if words else "FAKTA MENGEJUTKAN!"

def generate_short_cover(video_path: str, title: str, badge_text: str = "WAJIB TAHU!") -> str:
    """
    Membuat gambar cover vertikal 1080x1920 dari frame video + tipografi hook kontras tinggi,
    lalu menyisipkannya ke 0.15 detik pertama video agar otomatis terbaca sebagai cover YouTube Shorts.
    """
    if not os.path.exists(video_path):
        return ""

    base_name = os.path.splitext(video_path)[0]
    raw_frame = f"{base_name}_rawframe.jpg"
    cover_jpg = f"{base_name}_cover.jpg"
    temp_mp4  = f"{base_name}_withcover.mp4"

    # 1. Ekstrak frame terbaik pada detik ke-2
    subprocess.run([
        "ffmpeg", "-y", "-ss", "00:00:02", "-i", video_path,
        "-vframes", "1", "-q:v", "2", raw_frame
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)

    if os.path.exists(raw_frame):
        img = Image.open(raw_frame).convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS)
        os.remove(raw_frame)
    else:
        img = Image.new("RGB", (1080, 1920), (18, 24, 38))

    # 2. Tingkatkan saturasi & ketajaman, lalu beri overlay gelap agar teks sangat kontras
    img = ImageEnhance.Color(img).enhance(1.30)
    img = ImageEnhance.Contrast(img).enhance(1.18)
    img = img.filter(ImageFilter.SHARPEN)

    overlay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw_ov = ImageDraw.Draw(overlay)
    # Gelapkan area tengah (safe zone cover Shorts/TikTok)
    draw_ov.rectangle([0, 440, 1080, 1480], fill=(8, 12, 22, 175))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

    draw = ImageDraw.Draw(img)

    # 3. Gambar pita label merah besar di bagian atas safe zone
    badge_font = _get_font(76)
    bw, bh = 580, 112
    bx, by = (1080 - bw) // 2, 490
    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=22, fill=(220, 38, 38))
    draw.text((1080 // 2, by + bh // 2), badge_text.upper(), font=badge_font, fill=(255, 255, 255), anchor="mm")

    # 4. Gambar teks hook utama berukuran besar (kuning-putih dengan outline hitam tebal)
    hook = _extract_hook_words(title)
    lines = textwrap.wrap(hook, width=10)[:3]
    main_font = _get_font(148)
    start_y = 700
    line_gap = 162

    for idx, line in enumerate(lines):
        y = start_y + idx * line_gap
        color = (250, 204, 21) if idx == 0 else (255, 255, 255)
        draw.text(
            (540, y), line, font=main_font, fill=color,
            anchor="mm", stroke_width=11, stroke_fill=(0, 0, 0)
        )

    # 5. Garis aksen & CTA bawah berukuran besar agar jelas di grid Shorts
    draw.rectangle([160, 1210, 920, 1224], fill=(250, 204, 21))
    sub_font = _get_font(72)
    draw.text((540, 1295), "SIMAK SAMPAI HABIS!", font=sub_font, fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    sub_cta_font = _get_font(64)
    draw.text((540, 1385), "SUBSCRIBE FOR MORE SERIES", font=sub_cta_font, fill=(250, 204, 21), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))

    img.save(cover_jpg, "JPEG", quality=95)

    # 6. Sisipkan cover.jpg sebagai 0.15 detik pembuka video (agar otomatis terpilih sebagai thumbnail Shorts)
    try:
        probe_fps = subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=r_frame_rate", "-of", "default=noprint_wrappers=1:nokey=1", video_path
        ], text=True).strip()
        fps = probe_fps if "/" in probe_fps else "30/1"

        total_dur = 15.0
        try:
            dur_out = subprocess.check_output([
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", video_path
            ], text=True).strip()
            total_dur = max(4.0, float(dur_out))
        except Exception:
            pass
        sub_start = max(0.0, total_dur - 3.5)

        font_file = ""
        for fp in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", r"C:\Windows\Fonts\arialbd.ttf"]:
            if os.path.exists(fp):
                font_file = fp.replace("\\", "/").replace(":", "\\:")
                break
        font_opt = f"fontfile='{font_file}':" if font_file else ""

        sub_filter = (
            f"drawbox=x=50:y=1450:w=980:h=126:color=black@0.82:t=fill:enable='gte(t,{sub_start:.2f})',"
            f"drawtext={font_opt}text='SUBSCRIBE FOR MORE DAILY FACTS':fontcolor=0xFACC15:fontsize=66:"
            f"x=(w-text_w)/2:y=1480:box=0:enable='gte(t,{sub_start:.2f})'"
        )

        cmd = [
            "ffmpeg", "-y",
            "-loop", "1", "-t", "0.15", "-r", fps, "-i", cover_jpg,
            "-f", "lavfi", "-t", "0.15", "-i", "anullsrc=r=44100:cl=stereo",
            "-i", video_path,
            "-filter_complex",
            f"[0:v]scale=1080:1920,setsar=1[cv];"
            f"[2:v]scale=1080:1920,setsar=1,{sub_filter}[mv];"
            f"[cv][1:a][mv][2:a]concat=n=2:v=1:a=1[outv][outa]",
            "-map", "[outv]", "-map", "[outa]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "24", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
            temp_mp4
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        if os.path.exists(temp_mp4) and os.path.getsize(temp_mp4) > 50_000:
            os.replace(temp_mp4, video_path)
            print(f"[Cover AI] Cover menarik dibuat & disisipkan ke pembuka video: {os.path.basename(cover_jpg)}")
    except Exception as e:
        if os.path.exists(temp_mp4):
            os.remove(temp_mp4)
        print(f"[Cover AI] Cover tersimpan ({os.path.basename(cover_jpg)}), sisip frame dilewati: {e}")

    return cover_jpg
