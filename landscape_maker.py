import os, re, json, math, random, asyncio, textwrap, subprocess, urllib.parse, urllib.request
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import edge_tts

WORK_DIR   = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(WORK_DIR, "output")
TEMP_DIR   = os.path.join(WORK_DIR, "temp_landscape")
HISTORY_DB = os.path.join(WORK_DIR, "landscape_history.json")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

STORY_POOL_ID = [
    {
        "title": "Petualangan Profesor Kiko & Robot Bimo: Rahasia Kota di Dasar Laut",
        "badge": "PETUALANGAN SAINS",
        "thumb_hook": "RAHASIA KOTA BAWAH LAUT",
        "tags": ["cerita anak", "edukasi", "sains seru", "laut dalam", "animasi cerita", "pengetahuan umum"],
        "hook": "Pernahkah kamu membayangkan apa yang tersembunyi di dasar palung laut paling gelap di Bumi? Hari ini, Profesor Kiko dan robot kecilnya, Bimo, menyelam sepuluh ribu meter ke bawah permukaan laut untuk mengungkap dunia yang belum pernah dilihat manusia!",
        "chapters": [
            ("Bab 1: Kapal Selam Cahaya Bimo", "Di dalam kapal selam kuning berteknologi tinggi, Bimo menyalakan lampu sorot ultra-terang. Begitu melewati kedalaman seribu meter, sinar matahari menghilang total, namun laut justru dipenuhi cahaya biru neon dari makhluk hidup yang bercahaya sendiri!", "cute little round yellow robot and friendly explorer professor inside glowing yellow submarine deep ocean bioluminescent jellyfish, 3d pixar animation style, vibrant colors, cinematic lighting, 16:9"),
            ("Bab 2: Naga Laut & Gurita Transparan", "Tiba-tiba layar radar Bimo berbunyi! Seekor gurita kaca transparan melintas anggun di depan jendela, diikuti ikan pemancing dengan lentera alami di kepalanya. Profesor Kiko mencatat bahwa tekanan air di sini seribu kali lebih berat daripada di darat.", "friendly glowing anglerfish and crystal transparent octopus swimming near yellow submarine underwater fantasy science, 3d animated movie style, rich detail, 16:9"),
            ("Bab 3: Hutan Cerobong Asap di Dasar Bumi", "Di dasar samudra yang dingin, Bimo menemukan menara batu raksasa yang menyemburkan air panas kaya mineral. Ajaibnya, di sekitar cerobong panas ini hidup ribuan kepiting putih dan cacing raksasa tanpa membutuhkan sinar matahari sedikit pun!", "underwater hydrothermal vents glowing warm orange in dark blue ocean with cute white crabs and explorer submarine, 3d pixar style, breathtaking scenery, 16:9"),
            ("Bab 4: Pesan Penting untuk Penjaga Bumi", "Sebelum naik kembali ke permukaan, Profesor Kiko dan Bimo menemukan fakta luar biasa: lebih dari separuh oksigen yang kita hirup setiap hari ternyata dihasilkan oleh mikroorganisme kecil di lautan. Menjaga kebersihan laut berarti menjaga napas seluruh makhluk di Bumi.", "yellow submarine rising toward sunny turquoise ocean surface with whales and dolphins jumping, joyful inspiring 3d animation style, golden sunbeams, 16:9")
        ],
        "outro": "Kalau kamu diajak ikut menyelam bersama Profesor Kiko dan Bimo, makhluk laut mana yang paling ingin kamu temui? Tulis di kolom komentar, like videonya, dan subscribe untuk petualangan seru berikutnya!"
    },
    {
        "title": "Kenapa Kucing Selalu Mendarat dengan Kaki? Rahasia Superpower Kucing!",
        "badge": "SAINS & HEWAN",
        "thumb_hook": "RAHASIA SUPERPOWER KUCING",
        "tags": ["kucing lucu", "fakta kucing", "sains anak", "hewan unik", "edukasi keluarga", "pengetahuan"],
        "hook": "Pernahkah kamu melihat seekor kucing melompat dari tempat tinggi dan selalu mendarat mulus dengan keempat kakinya? Ternyata, di dalam tubuh kucing yang menggemaskan tersimpan mekanisme fisika rahasia yang bahkan dipelajari oleh para insinyur roket NASA!",
        "chapters": [
            ("Bab 1: Kompas Ajaib di Dalam Telinga", "Begitu tubuh kucing melayang di udara, sensor keseimbangan super sensitif di telinga bagian dalamnya langsung bekerja dalam sepersekian detik. Otak kucing seketika tahu mana arah atas dan mana arah bawah tanpa perlu melihat tanah.", "cute orange tabby cat floating mid-air with glowing golden physics balance waves around ears, 3d pixar animation style, warm bright studio lighting, 16:9"),
            ("Bab 2: Tulang Belakang Lentur Tanpa Kunci", "Berbeda dengan manusia yang memiliki tulang selangka kaku, tulang belakang kucing punya ruas ekstra yang sangat lentur. Kucing memutar bagian depan tubuhnya terlebih dahulu, lalu menyusul bagian belakang seperti pesenam akrobatik kelas dunia.", "cute orange cat doing graceful mid-air acrobatic twist in slow motion with magical motion trails, 3d animated film style, cheerful colors, 16:9"),
            ("Bab 3: Parasut Bulu & Bantalan Peredam", "Sesaat sebelum menyentuh lantai, kucing merentangkan keempat kakinya untuk menciptakan hambatan udara seperti parasut mini. Bantalan empuk di telapak kakinya lalu menyerap benturan sehingga pendaratannya nyaris tanpa suara.", "cute orange cat landing softly on a cozy wooden floor with glowing shock-absorbing paw pads, 3d pixar style, heartwarming cozy home scene, 16:9"),
            ("Bab 4: Pelajaran untuk Astronot Masa Depan", "Kehebatan refleks kucing ini begitu menakjubkan hingga para ilmuwan luar angkasa meneliti gerakan tubuh kucing untuk melatih astronot cara memutar posisi tubuh saat melayang tanpa gravitasi di stasiun luar angkasa!", "cute orange cat wearing tiny futuristic astronaut helmet floating playfully in space station with friendly astronaut, 3d animation style, vibrant, 16:9")
        ],
        "outro": "Apakah kucing peliharaanmu di rumah juga sering melompat lincah seperti ninja? Ceritakan tingkah lucu kucingmu di komentar, dan jangan lupa subscribe!"
    },
    {
        "title": "Misteri Pulau Raksasa Batu Moai: Bagaimana Patung 80 Ton Bisa Berjalan?",
        "badge": "MISTERI SEJARAH",
        "thumb_hook": "BAGAIMANA PATUNG INI BERJALAN?",
        "tags": ["misteri dunia", "sejarah", "pulau paskah", "fakta unik", "edukasi", "cerita sejarah"],
        "hook": "Di tengah Samudra Pasifik yang terpencil, berdiri hampir seribu patung batu raksasa berwajah manusia bernama Moai. Beratnya mencapai delapan puluh ton—setara tiga belas ekor gajah! Pertanyaannya: bagaimana penduduk zaman dulu memindahkannya tanpa mesin atau roda?",
        "chapters": [
            ("Bab 1: Wajah Misterius di Pulau Terpencil", "Pulau Rapa Nui berjarak ribuan kilometer dari daratan terdekat. Di lereng gunung berapi pulau ini, para pengrajin kuno memahat patung-patung raksasa dari batu vulkanik hanya menggunakan perkakas batu sederhana dengan ketelitian luar biasa.", "majestic giant stone moai statues on lush green volcanic island at golden sunset, 3d animated documentary style, dramatic clouds, rich colors, 16:9"),
            ("Bab 2: Legenda Lokal yang Dianggap Mustahil", "Selama ratusan tahun, penduduk asli bercerita bahwa patung-patung Moai itu tidak diseret, melainkan berjalan sendiri dari gunung menuju pantai. Awalnya para peneliti menganggap kisah itu hanyalah dongeng pengantar tidur.", "ancient polynesian islanders standing beside giant moai statue looking at ocean horizon, warm cinematic 3d animation style, storytelling atmosphere, 16:9"),
            ("Bab 3: Eksperimen Tali yang Mengejutkan Dunia", "Pada tahun 2012, tim arkeolog menguji teori tersebut dengan mengikatkan tiga utas tali tebal di kepala replika patung seberat empat ton. Saat dua kelompok menarik tali secara bergantian ke kiri dan kanan, patung batu itu benar-benar bergoyang maju selangkah demi selangkah seperti sedang berjalan!", "group of explorers and villagers pulling ropes on both sides of a giant stone statue making it walk forward along dirt path, 3d animation style, dynamic action, 16:9"),
            ("Bab 4: Kecerdasan Leluhur yang Melampaui Zaman", "Ternyata, bentuk perut patung yang sedikit condong ke depan sengaja dirancang agar titik beratnya seimbang saat digoyangkan. Kisah yang dulu dikira mitos ternyata adalah bukti kecerdasan fisika masyarakat kuno yang luar biasa.", "row of majestic moai statues standing proudly by turquoise ocean waves under starry twilight sky, 3d pixar documentary style, awe inspiring, 16:9")
        ],
        "outro": "Menurutmu misteri sejarah kuno apa lagi yang paling bikin penasaran untuk kita bahas selanjutnya? Tulis idemu di komentar dan subscribe agar tidak ketinggalan episode baru!"
    }
]
def _get_font(size: int):
    for p in [r"C:\Windows\Fonts\seguibl.ttf", r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\impact.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def _download_ai_scene(prompt: str, out_jpg: str, seed: int) -> bool:
    try:
        encoded = urllib.parse.quote(prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded}?width=1280&height=720&seed={seed}&nologo=true&model=flux"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=28) as resp:
            data = resp.read()
        if len(data) > 15_000:
            tmp_raw = out_jpg + ".raw"
            with open(tmp_raw, "wb") as f:
                f.write(data)
            im = Image.open(tmp_raw).convert("RGB").resize((1920, 1080), Image.Resampling.LANCZOS)
            im = ImageEnhance.Color(im).enhance(1.15)
            im = ImageEnhance.Contrast(im).enhance(1.08)
            im.save(out_jpg, "JPEG", quality=93)
            os.remove(tmp_raw)
            return True
    except Exception as e:
        print(f"[Visual AI] Fallback grafis aktif ({e})")
    return False

def _make_illustrated_fallback(idx: int, out_jpg: str):
    palettes = [((14, 42, 82), (56, 189, 248)), ((76, 29, 149), (244, 114, 182)), ((6, 78, 59), (52, 211, 153)), ((124, 45, 18), (251, 191, 36))]
    bg, acc = palettes[idx % len(palettes)]
    img = Image.new("RGB", (1920, 1080), bg)
    dr = ImageDraw.Draw(img, "RGBA")
    for r in range(720, 40, -30):
        dr.ellipse([960 - r*1.4, 540 - r, 960 + r*1.4, 540 + r], fill=(acc[0], acc[1], acc[2], int(40*(1-r/720))))
    img.save(out_jpg, "JPEG", quality=92)

def _overlay_story_hud(img_path: str, chapter_title: str, subtitle_snippet: str):
    img = Image.open(img_path).convert("RGBA")
    ov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    dr.rounded_rectangle([60, 48, 1040, 128], radius=20, fill=(10, 15, 28, 195), outline=(250, 204, 21, 230), width=3)
    dr.text((92, 88), chapter_title, font=_get_font(34), fill=(250, 204, 21), anchor="lm")

    wrapped = textwrap.fill(subtitle_snippet, width=68)
    lines = wrapped.splitlines()[:2]
    box_h = 64 + len(lines) * 44
    dr.rounded_rectangle([140, 1030 - box_h, 1780, 1030], radius=22, fill=(9, 13, 24, 205), outline=(255, 255, 255, 70), width=2)
    for i, ln in enumerate(lines):
        dr.text((960, 1030 - box_h + 38 + i * 44), ln, font=_get_font(34), fill=(255, 255, 255), anchor="mm")

    final = Image.alpha_composite(img, ov).convert("RGB")
    final.save(img_path, "JPEG", quality=93)

def generate_story_thumbnail(bg_image_path: str, title: str, badge: str, hook_text: str, out_jpg: str):
    if os.path.exists(bg_image_path):
        img = Image.open(bg_image_path).convert("RGBA").resize((1920, 1080), Image.Resampling.LANCZOS)
    else:
        img = Image.new("RGBA", (1920, 1080), (15, 23, 42, 255))

    ov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    for x in range(0, 1180):
        alpha = int(215 * (1 - (x / 1180) ** 1.4))
        dr.line([(x, 0), (x, 1080)], fill=(8, 12, 24, alpha))
    dr.rectangle([18, 18, 1902, 1062], outline=(250, 204, 21, 240), width=10)

    dr.rounded_rectangle([75, 80, 560, 162], radius=18, fill=(220, 38, 38))
    dr.text((317, 121), badge.upper(), font=_get_font(42), fill=(255, 255, 255), anchor="mm")

    lines = textwrap.wrap(hook_text.upper(), width=14)[:3]
    for i, ln in enumerate(lines):
        dr.text((80, 290 + i * 145), ln, font=_get_font(116), fill=(250, 204, 21) if i == 0 else (255, 255, 255), anchor="lm", stroke_width=8, stroke_fill=(0, 0, 0))

    dr.rounded_rectangle([75, 875, 1845, 975], radius=18, fill=(10, 15, 28, 220))
    dr.text((110, 925), textwrap.shorten(title, width=64, placeholder="..."), font=_get_font(38), fill=(241, 245, 249), anchor="lm")

    Image.alpha_composite(img, ov).convert("RGB").save(out_jpg, "JPEG", quality=95)
async def _tts(text: str, out_mp3: str, voice: str = "id-ID-GadisNeural"):
    await edge_tts.Communicate(text, voice, rate="+3%").save(out_mp3)

def _dur(path: str) -> float:
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path
    ], text=True).strip())

def build_landscape_video():
    used = []
    if os.path.exists(HISTORY_DB):
        try: used = json.load(open(HISTORY_DB, "r", encoding="utf-8"))
        except Exception: used = []

    avail = [t for t in STORY_POOL_ID if t["title"] not in used]
    if not avail:
        used = []
        avail = STORY_POOL_ID[:]
    topic = random.choice(avail)
    used.append(topic["title"])
    json.dump(used, open(HISTORY_DB, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    final_mp4  = os.path.join(OUTPUT_DIR, f"landscape_{stamp}.mp4")
    thumb_jpg  = os.path.join(OUTPUT_DIR, f"landscape_{stamp}_thumb.jpg")
    concat_txt = os.path.join(TEMP_DIR, f"concat_{stamp}.txt")

    first_prompt = topic["chapters"][0][2]
    last_prompt  = topic["chapters"][-1][2]
    sections = [("Pembuka Cerita", topic["hook"], first_prompt)] + topic["chapters"] + [("Penutup & Kesimpulan", topic["outro"], last_prompt)]

    segs, ts_list, elapsed = [], [], 0.0
    hero_bg_for_thumb = ""

    for idx, (ch_title, narasi, vis_prompt) in enumerate(sections):
        ts_list.append(f"{int(elapsed//60):02d}:{int(elapsed%60):02d} {ch_title}")
        s_mp3 = os.path.join(TEMP_DIR, f"seg_{stamp}_{idx}.mp3")
        s_jpg = os.path.join(TEMP_DIR, f"seg_{stamp}_{idx}.jpg")
        s_mp4 = os.path.join(TEMP_DIR, f"seg_{stamp}_{idx}.mp4")

        asyncio.run(_tts(narasi, s_mp3))
        d = _dur(s_mp3) + 0.45
        elapsed += d

        ok = _download_ai_scene(vis_prompt, s_jpg, seed=random.randint(100, 99999))
        if not ok:
            _make_illustrated_fallback(idx, s_jpg)

        if idx == 1:
            hero_bg_for_thumb = s_jpg + "_hero.jpg"
            Image.open(s_jpg).save(hero_bg_for_thumb, "JPEG", quality=94)

        _overlay_story_hud(s_jpg, ch_title, narasi)

        zoom_expr = "min(zoom+0.0007,1.14)" if idx % 2 == 0 else "if(lte(zoom,1.0),1.14,max(1.001,zoom-0.0007))"
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-t", f"{d:.2f}", "-i", s_jpg, "-i", s_mp3,
            "-filter_complex", f"[0:v]scale=2160:1215,zoompan=z='{zoom_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(d*30)}:s=1920x1080:fps=30,format=yuv420p[v]",
            "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k", "-t", f"{d:.2f}", s_mp4
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=180)
        segs.append(s_mp4)

    generate_story_thumbnail(hero_bg_for_thumb, topic["title"], topic["badge"], topic["thumb_hook"], thumb_jpg)

    with open(concat_txt, "w", encoding="utf-8") as cf:
        for sf in segs: cf.write(f"file '{sf}'\n")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", "-movflags", "+faststart", final_mp4], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=180)

    for fn in os.listdir(TEMP_DIR):
        if stamp in fn:
            try: os.remove(os.path.join(TEMP_DIR, fn))
            except Exception: pass

    desc = (
        f"{topic['hook']}\n\n"
        f"Bab Cerita & Pengetahuan:\n" + "\n".join(ts_list) + "\n\n"
        f"Cocok ditonton bersama keluarga! Like, Komentar, dan Subscribe untuk cerita visual berikutnya.\n"
        + " ".join(f"#{t.replace(' ', '')}" for t in topic["tags"])
    )
    return {"file": final_mp4, "thumbnail": thumb_jpg, "title": topic["title"], "description": desc, "tags": topic["tags"], "duration_sec": round(elapsed, 1)}

if __name__ == "__main__":
    print(json.dumps(build_landscape_video(), ensure_ascii=False, indent=2))
