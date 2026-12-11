import os, re, json, random, asyncio, textwrap, subprocess
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import edge_tts
from cover_maker import generate_short_cover

WORK_DIR   = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(WORK_DIR, "output")
TEMP_DIR   = os.path.join(WORK_DIR, "temp_en")
HIST_FILE  = os.path.join(WORK_DIR, "en_history.json")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

EN_SHORTS_POOL = [
    {
        "title": "The 2-Second Silence Trick That Makes People Tell the Truth #Series #Shorts",
        "badge": "DARK PSYCHOLOGY",
        "hook": "If someone gives you a vague or suspicious answer, do not say a word. Just maintain calm eye contact for two full seconds. Human brains hate awkward silence so much that they will rush to fill the gap—often revealing the exact truth they tried to hide. Subscribe for the next part in this series.",
        "tags": ["psychology", "darkpsychology", "bodylanguage", "facts", "mindset", "shorts", "subscribe"]
    },
    {
        "title": "Why Your Brain Deletes Faces Inside Your Dreams #Series #Shorts",
        "badge": "MIND BLOWING",
        "hook": "Every single face you have ever seen in a dream belongs to a real person you passed in real life. Your brain cannot invent a brand-new human face from scratch—it simply pulls strangers from your subconscious memory archive. Subscribe for the next part in this series.",
        "tags": ["brainfacts", "dreams", "psychology", "science", "didyouknow", "shorts", "subscribe"]
    },
    {
        "title": "The Terrifying Last Morse Code From SS Ourang Medan #Series #Shorts",
        "badge": "UNSOLVED MYSTERY",
        "hook": "In 1948, ships in the Strait of Malacca intercepted a chilling Morse code distress signal: All officers including the captain are dead, lying in the chartroom and bridge. Then came two final words: I die. When rescuers boarded, the entire crew was frozen in terror without a single wound. Subscribe for the next part in this series.",
        "tags": ["mystery", "history", "scaryfacts", "unsolved", "truecrime", "shorts", "subscribe"]
    },
    {
        "title": "Why Time Moves Twice as Fast as You Get Older #Series #Shorts",
        "badge": "NEUROSCIENCE",
        "hook": "When you were ten years old, one summer felt like forever. Now an entire year vanishes in a blink. Neuroscientists found that as dopamine drops and daily routines repeat, your brain records fewer new memory frames—compressing your perception of time. Subscribe for the next part in this series.",
        "tags": ["neuroscience", "time", "sciencefacts", "psychology", "life", "shorts", "subscribe"]
    },
    {
        "title": "The Benjamin Franklin Effect: Make Anyone Like You Instantly #Series #Shorts",
        "badge": "PSYCHOLOGY HACK",
        "hook": "Want someone who dislikes you to suddenly warm up to you? Do not do them a favor—ask them for a small one instead. To resolve cognitive dissonance, their brain convinces itself they only helped you because they actually like you. Subscribe for the next part in this series.",
        "tags": ["psychologytricks", "socialskills", "persuasion", "charisma", "facts", "shorts", "subscribe"]
    },
    {
        "title": "What Happens to Your Body 10 Seconds in Deep Space #Series #Shorts",
        "badge": "SPACE FACTS",
        "hook": "Contrary to Hollywood movies, you would not explode in outer space. Within ten seconds, the moisture on your tongue would boil away, oxygen would rush out of your bloodstream, and you would lose consciousness in under fifteen seconds. Subscribe for the next part in this series.",
        "tags": ["space", "astronomy", "science", "universe", "facts", "shorts", "subscribe"]
    },
    {
        "title": "Why You Forget What You Walked Into a Room For #Series #Shorts",
        "badge": "BRAIN GLITCH",
        "hook": "Walking into a room and instantly forgetting why is not bad memory - it is the doorway effect. Your brain treats passing through a threshold as a new event and archives the previous goal. Subscribe for the next part in this series.",
        "tags": ["brainfacts", "psychology", "memory", "sciencefacts", "didyouknow", "shorts", "subscribe"]
    },
    {
        "title": "The Spot on Your Eye That Is Completely Blind #Series #Shorts",
        "badge": "OPTIC ILLUSION",
        "hook": "Every eye has a blind spot where the optic nerve connects, yet you never see a hole in your vision. Your brain secretly paints over the missing patch using surrounding textures. Subscribe for the next part in this series.",
        "tags": ["vision", "science", "humanbody", "facts", "illusion", "shorts", "subscribe"]
    }
]
EN_LANDSCAPE_POOL = [
    {
        "title": "5 Dark Psychology Tricks Used to Control Your Decisions Every Day",
        "badge": "DARK PSYCHOLOGY",
        "thumb_hook": "5 MIND CONTROL TRICKS",
        "tags": ["dark psychology", "psychology facts", "manipulation", "human behavior", "mindset", "self improvement"],
        "hook": "Have you ever agreed to something you never wanted to do, yet felt strangely compelled to say yes? That is rarely an accident. Subtle psychological triggers shape your choices long before your conscious mind realizes it.",
        "chapters": [
            ("1. The Chameleon Mirroring Effect", "Skilled persuaders never force agreement right away. Instead, they subtly mirror your posture, speaking pace, and breathing rhythm. Evolutionary wiring makes the human brain instinctively trust people who reflect its own behavior."),
            ("2. The Door-in-the-Face Technique", "Someone opens with an outrageous request they know you will reject. Once you say no and feel a spike of guilt, they immediately follow up with a much smaller favor—which was their true objective from the very beginning."),
            ("3. The Illusion of Restricted Choice", "Rather than asking if you want to take on a difficult task, they ask whether you prefer finishing it tonight or tomorrow morning. Your brain focuses on picking a time slot and forgets that declining altogether was an option."),
            ("4. Strategic Silence Pressure", "After asking a sharp question, they hold calm eye contact for three to four seconds without speaking. That micro-tension triggers discomfort, pushing most people to over-explain and reveal truths they meant to keep private."),
            ("5. Subtle Memory Gaslighting", "By repeatedly questioning small details of events you clearly remember, a manipulator erodes your self-trust. The moment you stop trusting your own perception, full control shifts into their hands.")
        ],
        "outro": "Which of these five psychological tactics have you noticed in real life? Share your experience in the comments below, and subscribe for deeper dives into human psychology."
    },
    {
        "title": "The Unsolved Mystery of SS Ourang Medan: The Ghost Ship of 1948",
        "badge": "HISTORICAL MYSTERY",
        "thumb_hook": "THE GHOST SHIP MYSTERY",
        "tags": ["mystery", "ourang medan", "history documentary", "unsolved mysteries", "ghost ship", "maritime history"],
        "hook": "In February 1948, multiple vessels navigating the Strait of Malacca picked up a frantic SOS broadcast that still baffles maritime historians today. What rescuers discovered on board defied every medical explanation.",
        "chapters": [
            ("1. The Final Morse Transmission", "The American merchant ship Silver Star intercepted erratic Morse code coming from a Dutch freighter named SS Ourang Medan. The operator tapped out a chilling message: All officers including the captain are dead—followed by two final words: I die."),
            ("2. Frozen in Terror on the Deck", "When the boarding party climbed onto the silent ship, no engines were humming and nobody answered their calls. Across the bridge and deck lay the entire crew, eyes wide open, mouths gaping, and arms stretched toward the sky."),
            ("3. Zero Physical Wounds Found", "Investigators checked the bodies for bullet holes, blade marks, or signs of struggle, yet found nothing. Even the ship's dog had died mid-snarl, facing an invisible threat in the empty corridor."),
            ("4. The Sudden Cargo Hold Explosion", "Before the rescue crew could tow the vessel to port, thick smoke began pouring from cargo hold number four. Rescuers barely jumped back to their boat seconds before a massive explosion tore the ship apart and sank it forever."),
            ("5. The Secret Chemical Cargo Theory", "Declassified records suggest the ship may have been smuggling illicit wartime stockpiles of potassium cyanide and nitroglycerin. Seawater leaking into the hold likely released lethal fumes before igniting a catastrophic blast.")
        ],
        "outro": "Do you think the Ourang Medan tragedy was a secret chemical transport disaster, or something far stranger? Drop your theory in the comments and subscribe for more unsolved mysteries."
    }
]
def _font(size: int):
    for p in [r"C:\Windows\Fonts\impact.ttf", r"C:\Windows\Fonts\arialbd.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

async def _tts_en(text: str, out_mp3: str, voice: str = "en-US-AndrewMultilingualNeural"):
    await edge_tts.Communicate(text, voice, rate="+12%").save(out_mp3)

def _dur(path: str) -> float:
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path
    ], text=True).strip())

def _pick_unused(pool, key_prefix):
    used = []
    if os.path.exists(HIST_FILE):
        try:
            used = json.load(open(HIST_FILE, "r", encoding="utf-8"))
        except Exception:
            used = []
    avail = [x for x in pool if f"{key_prefix}:{x['title']}" not in used]
    if not avail:
        used = [u for u in used if not u.startswith(f"{key_prefix}:")]
        avail = pool[:]
    choice = random.choice(avail)
    used.append(f"{key_prefix}:{choice['title']}")
    json.dump(used, open(HIST_FILE, "w", encoding="utf-8"), indent=2)
    return choice

def build_en_short(prefix="en_short"):
    topic = _pick_unused(EN_SHORTS_POOL, "short")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    mp3_p = os.path.join(TEMP_DIR, f"{prefix}_{stamp}.mp3")
    bg_p  = os.path.join(TEMP_DIR, f"{prefix}_{stamp}.jpg")
    out_p = os.path.join(OUTPUT_DIR, f"{prefix}_{stamp}.mp4")

    asyncio.run(_tts_en(topic["hook"], mp3_p))
    dur = min(38.0, _dur(mp3_p) + 0.5)

    img = Image.new("RGB", (1080, 1920), (12, 17, 30))
    draw = ImageDraw.Draw(img, "RGBA")
    c1, _ = random.choice([((30, 58, 138), (56, 189, 248)), ((127, 29, 29), (250, 204, 21)), ((88, 28, 135), (232, 121, 249))])
    for r in range(750, 40, -35):
        draw.ellipse([540 - r, 960 - r*1.3, 540 + r, 960 + r*1.3], fill=(c1[0], c1[1], c1[2], int(34*(1-r/750))))
    lines = textwrap.wrap(re.sub(r'#\w+', '', topic["title"]).upper(), width=12)[:3]
    f_main = _font(132)
    for i, ln in enumerate(lines):
        draw.text((540, 760 + i*148), ln, font=f_main, fill=(255,255,255) if i else (250,204,21), anchor="mm", stroke_width=10, stroke_fill=(0,0,0))
    img.save(bg_p, "JPEG", quality=92)

    subprocess.run([
        "ffmpeg", "-y", "-loop", "1", "-t", f"{dur:.2f}", "-i", bg_p, "-i", mp3_p,
        "-filter_complex", f"[0:v]scale=1242:2208,zoompan=z='min(zoom+0.0014,1.18)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(dur*30)}:s=1080x1920:fps=30,format=yuv420p[v]",
        "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
        "-c:a", "aac", "-b:a", "128k", "-t", f"{dur:.2f}", "-movflags", "+faststart", out_p
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=180)

    for f in (mp3_p, bg_p):
        if os.path.exists(f): os.remove(f)

    generate_short_cover(out_p, topic["title"], topic["badge"])
    desc = f"{topic['hook']}\n\nWhat do you think about this? Comment below!\n" + " ".join(f"#{t}" for t in topic["tags"])
    return {"file": out_p, "title": topic["title"], "description": desc, "tags": topic["tags"]}

def build_en_landscape():
    topic = _pick_unused(EN_LANDSCAPE_POOL, "land")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_p   = os.path.join(OUTPUT_DIR, f"en_landscape_{stamp}.mp4")
    thumb_p = os.path.join(OUTPUT_DIR, f"en_landscape_{stamp}_thumb.jpg")
    cat_txt = os.path.join(TEMP_DIR, f"en_cat_{stamp}.txt")

    sections = [("Introduction", topic["hook"])] + topic["chapters"] + [("Conclusion", topic["outro"])]
    segs, ts_list, elapsed = [], [], 0.0

    for idx, (ch_title, body) in enumerate(sections):
        ts_list.append(f"{int(elapsed//60):02d}:{int(elapsed%60):02d} {ch_title}")
        s_mp3 = os.path.join(TEMP_DIR, f"en_s_{stamp}_{idx}.mp3")
        s_jpg = os.path.join(TEMP_DIR, f"en_s_{stamp}_{idx}.jpg")
        s_mp4 = os.path.join(TEMP_DIR, f"en_s_{stamp}_{idx}.mp4")

        asyncio.run(_tts_en(body, s_mp3))
        d = _dur(s_mp3) + 0.45
        elapsed += d

        img = Image.new("RGB", (1920, 1080), (11, 16, 28))
        dr = ImageDraw.Draw(img, "RGBA")
        dr.rounded_rectangle([140, 110, 1780, 240], radius=20, fill=(15, 23, 42, 210), outline=(56, 189, 248, 220), width=3)
        dr.text((190, 175), ch_title.upper(), font=_font(48), fill=(255, 255, 255), anchor="lm")
        dr.text((1750, 880), f"0{idx+1}", font=_font(220), fill=(255, 255, 255, 25), anchor="rm")
        img.save(s_jpg, "JPEG", quality=92)

        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-t", f"{d:.2f}", "-i", s_jpg, "-i", s_mp3,
            "-filter_complex", f"[0:v]scale=2160:1215,zoompan=z='min(zoom+0.0006,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(d*30)}:s=1920x1080:fps=30,format=yuv420p[v]",
            "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
            "-c:a", "aac", "-b:a", "128k", "-t", f"{d:.2f}", s_mp4
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=180)
        segs.append(s_mp4)

    with open(cat_txt, "w", encoding="utf-8") as cf:
        for sf in segs: cf.write(f"file '{sf}'\n")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", cat_txt, "-c", "copy", "-movflags", "+faststart", out_p], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=180)

    for fn in os.listdir(TEMP_DIR):
        if stamp in fn:
            try: os.remove(os.path.join(TEMP_DIR, fn))
            except Exception: pass

    th = Image.new("RGB", (1920, 1080), (10, 14, 24))
    td = ImageDraw.Draw(th, "RGBA")
    td.rectangle([24, 24, 1896, 1056], outline=(250, 204, 21, 230), width=10)
    td.rounded_rectangle([90, 95, 660, 185], radius=16, fill=(220, 38, 38))
    td.text((375, 140), topic["badge"], font=_font(50), fill=(255, 255, 255), anchor="mm")
    for i, ln in enumerate(textwrap.wrap(topic["thumb_hook"], width=15)[:3]):
        td.text((95, 330 + i*155), ln, font=_font(128), fill=(250, 204, 21) if i==0 else (255, 255, 255), anchor="lm", stroke_width=9, stroke_fill=(0,0,0))
    td.rounded_rectangle([90, 860, 1830, 965], radius=16, fill=(15, 23, 42, 220))
    td.text((130, 912), textwrap.shorten(topic["title"], width=62, placeholder="..."), font=_font(42), fill=(226, 232, 240), anchor="lm")
    th.save(thumb_p, "JPEG", quality=95)

    desc = f"{topic['hook']}\n\nChapters:\n" + "\n".join(ts_list) + "\n\nSubscribe for more global psychology & mystery stories!\n" + " ".join(f"#{t.replace(' ','')}" for t in topic["tags"])
    return {"file": out_p, "thumbnail": thumb_p, "title": topic["title"], "description": desc, "tags": topic["tags"]}
