import tkinter as tk
import webbrowser
import tempfile
import gzip, hashlib, io, json, math, os, queue, random, re, shutil, struct, subprocess, sys, threading, time, urllib.parse, urllib.request, uuid, zipfile
from pathlib import Path
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk
import minecraft_launcher_lib as mll

APP, VERSION = "Sakura Launcher", "3.4"
BG, PANEL, PANEL2, TXT, MUTED = "#120d19", "#1c1526", "#271e35", "#f3eaf8", "#9a8fa8"
IS_WIN = os.name == "nt"
ACCENTS = {"Сакура": ("#ff6fa5", "#ff4f93"), "Океан": ("#4fb3ff", "#2f95ee"), "Мята": ("#4fe0b0", "#2fc795"), "Закат": ("#ffa05a", "#ff8636"), "Лаванда": ("#b58cff", "#9a6cff")}
BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
MODS_SRC = BASE / "mods"
BOOT_DIR = Path(os.environ.get("APPDATA", Path.home())) / ".sakura-launcher"
BOOT = BOOT_DIR / "boot.json"
BOOT_DIR.mkdir(parents=True, exist_ok=True)
CRASH_LOG = BOOT_DIR / "crash.log"
def log_crash(title, exc=None, val=None, tb=None):
    """Пишет ошибки в файл (в .exe без консоли их иначе не увидеть): %APPDATA%\\.sakura-launcher\\crash.log"""
    try:
        import traceback
        with open(CRASH_LOG, "a", encoding="utf-8") as f:
            f.write(f"\n=== {time.strftime('%Y-%m-%d %H:%M:%S')}  v{VERSION}  {title}\n")
            f.write("".join(traceback.format_exception(exc, val, tb)) if exc else "".join(traceback.format_stack()))
    except Exception: pass
def _cfg0():
    try: d = Path(json.loads(BOOT.read_text(encoding="utf-8")).get("data_dir") or BOOT_DIR)
    except Exception: d = BOOT_DIR
    try: return json.loads((d / "config.json").read_text(encoding="utf-8"))
    except Exception: return {}
ACCENT_NAME = _cfg0().get("accent", "Сакура"); ACCENT_NAME = ACCENT_NAME if ACCENT_NAME in ACCENTS else "Сакура"
PINK, PINK2 = ACCENTS[ACCENT_NAME]
ACCENT_HUE = {"Сакура": 0, "Океан": -55, "Мята": -85, "Закат": 75, "Лаванда": -5}
UA = {"User-Agent": "SakuraLauncher/3.4 (minecraft launcher)"}
ctk.set_appearance_mode("dark")

def rj(path, default):
    try: return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception: return default

def http_get(url, timeout=60):
    """Скачивание через requests (его сертификаты уже вшиты, как и у установки игры); если нет — обычный urllib. Две попытки."""
    last = None
    for _ in range(2):
        try:
            try: import requests
            except Exception: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()
            r = requests.get(url, headers=UA, timeout=timeout); r.raise_for_status(); return r.content
        except Exception as e: last = e
    raise last
def http_json(url): return json.loads(http_get(url, 25))

def offline_uuid(nick):
    h = bytearray(hashlib.md5(("OfflinePlayer:" + nick).encode()).digest())
    h[6] = (h[6] & 0x0F) | 0x30; h[8] = (h[8] & 0x3F) | 0x80
    return str(uuid.UUID(bytes=bytes(h)))

def slug(s): return re.sub(r"[^\w\-]+", "_", s.strip()) or "instance"

def mod_target_mc(jar):
    try:
        with zipfile.ZipFile(jar) as z:
            d = json.loads(z.read("fabric.mod.json")).get("depends", {}).get("minecraft", "")
            return d if isinstance(d, str) else None
    except Exception: return None

def img(name, size):
    return ctk.CTkImage(Image.open(BASE / "assets" / name), size=size)

def mix(c1, c2, t):
    try:
        a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
        return "#%02x%02x%02x" % tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))
    except Exception: return c1

class Btn(ctk.CTkButton):
    """Кнопка с плавным (анимированным) наведением."""
    _sk0, _sk1, _sk_t, _sk_tg, _sk_run = PINK, PANEL2, 0.0, 0.0, False
    def __init__(self, master, **kw):
        h = kw.pop("hover_color", PANEL2); c = kw.get("fg_color", PINK)
        c = PANEL if c == "transparent" else c
        kw["fg_color"] = c; kw["hover"] = False
        super().__init__(master, **kw)
        self._sk0, self._sk1 = c, h
        self.bind("<Enter>", lambda e: self._sk_go(1.0)); self.bind("<Leave>", lambda e: self._sk_go(0.0))
        self.bind("<Button-1>", lambda e: str(self.cget("state")) != "disabled" and _sfx("click"))
    def configure(self, require_redraw=False, **kw):
        if "hover_color" in kw: self._sk1 = kw.pop("hover_color")
        if "fg_color" in kw:
            self._sk0 = PANEL if kw["fg_color"] == "transparent" else kw["fg_color"]; kw["fg_color"] = mix(self._sk0, self._sk1, self._sk_t)
        super().configure(require_redraw=require_redraw, **kw)
    def set_base(self, c, h=None):
        if h: self._sk1 = h
        self.configure(fg_color=c)
    def _sk_go(self, tg):
        try:
            if str(self.cget("state")) == "disabled": return
        except Exception: return
        if tg == 1.0 and self._sk_tg != 1.0: _sfx("hover")
        self._sk_tg = tg
        if not self._sk_run: self._sk_run = True; self._sk_step()
    def _sk_step(self):
        d = self._sk_tg - self._sk_t
        if abs(d) < 0.06: self._sk_t = self._sk_tg; self._sk_run = False
        else: self._sk_t += d * 0.4
        try: super().configure(fg_color=mix(self._sk0, self._sk1, self._sk_t))
        except Exception: self._sk_run = False; return
        if self._sk_run: self.after(16, self._sk_step)

HL = mix(PINK, "#ffffff", 0.35)
GLOW = mix(PINK, "#150f1d", 0.72)
AUDIO = None
def _sfx(n):
    if AUDIO: AUDIO.play(n)

class Audio:
    """Звуки и музыка. Сначала пробуем pygame-ce, если не вышло — встроенный звук Windows (winsound + MCI)."""
    TRACKS = [("🌸 Лепестки", "music1.wav"), ("🌙 Ночной сад", "music2.wav"), ("🌅 Утро в Киото", "music3.wav"), ("🌧 Дождь над храмом", "music4.wav"), ("🌃 Неон Токио", "music5.wav")]
    def __init__(self, cfg):
        self.cfg, self.ok, self.mode, self.snd, self.err, self.pg = cfg, False, "", {}, "", None
        self.init_backend()
    def init_backend(self):
        errs = []
        try:
            os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
            import pygame
            if not pygame.mixer.get_init(): pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.pg = pygame
            for n in ("click", "hover", "success"):
                p = BASE / "assets" / f"{n}.wav"
                if p.exists(): self.snd[n] = pygame.mixer.Sound(str(p))
            self.ok, self.mode, self.err = True, "pygame", ""; return
        except Exception as e: errs.append(f"pygame: {e}")
        if IS_WIN:
            try:
                import ctypes, winsound
                self.ws = winsound; self.mci_fn = ctypes.windll.winmm.mciSendStringW
                self.ok, self.mode, self.err = True, "windows", ""; return
            except Exception as e: errs.append(f"windows: {e}")
        self.err = "; ".join(errs)
    def retry(self):
        if not self.ok:
            self.init_backend()
            if self.ok: self.start()
    def _mci(self, cmd):
        try: return self.mci_fn(cmd, None, 0, None)
        except Exception as e: self.err = str(e); return -1
    def play(self, n):
        if not (self.ok and self.cfg.get("sfx", True)): return
        try:
            if self.mode == "pygame":
                if n not in self.snd: return
                s = self.snd[n]; s.set_volume(self.cfg.get("sfx_vol", 60) / 100 * (0.4 if n == "hover" else 1.0)); s.play()
            else:
                self.ws.PlaySound(str(BASE / "assets" / f"{n}.wav"), self.ws.SND_FILENAME | self.ws.SND_ASYNC | self.ws.SND_NODEFAULT)
        except Exception: pass
    def track_path(self):
        f = self.cfg.get("music_file")
        if f and Path(f).exists(): return Path(f)
        return BASE / "assets" / self.TRACKS[self.cfg.get("track", 0) % len(self.TRACKS)][1]
    def track_name(self):
        f = self.cfg.get("music_file")
        if f and Path(f).exists(): return "🎵 " + Path(f).stem[:18]
        return self.TRACKS[self.cfg.get("track", 0) % len(self.TRACKS)][0]
    def start(self):
        if not self.ok: return
        try:
            if self.mode == "pygame":
                m = self.pg.mixer.music; m.stop()
                if self.cfg.get("music", True): m.load(str(self.track_path())); m.set_volume(self.cfg.get("music_vol", 35) / 100); m.play(-1, fade_ms=1200)
            else:
                self._mci("close bgm")
                if self.cfg.get("music", True):
                    p = str(self.track_path()); rc = self._mci(f'open "{p}" type mpegvideo alias bgm')
                    if rc: rc = self._mci(f'open "{p}" alias bgm')
                    if rc: self.err = f"MCI: не открылся файл (код {rc})"; return
                    self.volume(); rc = self._mci("play bgm repeat")
                    if rc: self.err = f"MCI: не играет (код {rc})"
        except Exception as e: self.err = str(e)
    def stop(self):
        try:
            if not self.ok: return
            if self.mode == "pygame": self.pg.mixer.music.fadeout(500)
            else: self._mci("close bgm")
        except Exception: pass
    def volume(self):
        try:
            if not self.ok: return
            v = self.cfg.get("music_vol", 35)
            if self.mode == "pygame": self.pg.mixer.music.set_volume(v / 100)
            else: self._mci(f"setaudio bgm volume to {int(v * 10)}")
        except Exception: pass
    def next(self):
        self.cfg["music_file"] = ""; self.cfg["track"] = (self.cfg.get("track", 0) + 1) % len(self.TRACKS); self.start()
    def pause(self):
        try:
            if not self.ok: return
            if self.mode == "pygame": self.pg.mixer.music.pause()
            else: self._mci("pause bgm")
        except Exception: pass
    def resume(self):
        try:
            if not self.ok: return
            if self.mode == "pygame": self.pg.mixer.music.unpause()
            else: self._mci("resume bgm")
        except Exception: pass

class AnimBG:
    """Переливающийся фон: кадры со сдвигом оттенка считаются один раз, потом просто показываются."""
    frames = []
    @classmethod
    def prepare(cls, n=48):
        if cls.frames: return
        base = Image.open(BASE / "assets" / "bg.jpg").convert("RGB"); base.thumbnail((720, 405))
        h, s, v = base.convert("HSV").split()
        for k in range(n):
            sh = int(math.sin(2 * math.pi * k / n) * 22)
            cls.frames.append(Image.merge("HSV", (h.point(lambda x, sh=sh: (x + sh + ACCENT_HUE[ACCENT_NAME]) % 256), s, v)).convert("RGB"))

class Petals:
    """Падающие лепестки сакуры поверх переливающегося фона."""
    sprites, items = [], []
    @classmethod
    def prepare(cls, n=16):
        if cls.sprites: return
        rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
        col, col2 = rgb(mix(PINK, "#ffffff", 0.3)), rgb(mix(PINK, "#ffffff", 0.65))
        for size in (14, 20, 30):
            im = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.ellipse([size * .6, size * .2, size * 1.4, size * 1.8], fill=col + (215,)); d.ellipse([size * .78, size * .4, size * 1.22, size * 1.3], fill=col2 + (170,))
            cls.sprites.append([im.rotate(a, resample=Image.BICUBIC) for a in range(0, 360, 20)])
        rng = random.Random(5)
        for _ in range(n):
            cls.items.append({"x": rng.random(), "y": rng.random(), "v": rng.uniform(.04, .1), "sw": rng.uniform(.01, .035), "ph": rng.uniform(0, 6.3),
                              "s": rng.choice([0, 0, 1, 1, 2]), "a": rng.uniform(0, 360), "ra": rng.uniform(-70, 70)})
    @classmethod
    def step(cls, dt):
        for p in cls.items:
            p["y"] += p["v"] * dt; p["a"] = (p["a"] + p["ra"] * dt) % 360
            if p["y"] > 1.08: p["y"] = -0.08; p["x"] = random.random()
    @classmethod
    def draw(cls, im, now):
        w, h = im.size
        for p in cls.items:
            spr = cls.sprites[p["s"]][int(p["a"] // 20) % 18]
            x = int((p["x"] + p["sw"] * math.sin(now * .9 + p["ph"])) * w) - spr.width // 2; y = int(p["y"] * h) - spr.height // 2
            im.paste(spr, (x, y), spr)

def round_card_image(W, H, r, fill, border):
    """Скруглённая карточка с мягкими краями (рисуем в 3x и уменьшаем) — прозрачные углы, фон просвечивает."""
    k = 3; rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)); im = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W * k - 1, H * k - 1], radius=r * k, fill=rgb(border) + (255,))
    d.rounded_rectangle([2 * k, 2 * k, W * k - 1 - 2 * k, H * k - 1 - 2 * k], radius=(r - 2) * k, fill=rgb(fill) + (255,))
    return ImageTk.PhotoImage(im.resize((W, H), Image.LANCZOS))

class FxBG(tk.Canvas):
    """Фон главного экрана. Переливается редко (дорогая часть), а лепестки — лёгкие объекты Canvas: двигаются без перерисовки фона."""
    spr = None
    def __init__(self, master, app):
        super().__init__(master, bd=0, highlightthickness=0, bg=BG)
        self.app = app; self.bg_item = self.create_image(0, 0, anchor="nw"); self.photo = None
        self.size = (0, 0); self.fi = -1; self.t_bg = 0.0; self.pet = []; self.n = -1; self.cards = []
        if FxBG.spr is None: FxBG.spr = [[ImageTk.PhotoImage(im) for im in row] for row in Petals.sprites]
    def set_count(self, n):
        if n == self.n: return
        for p in self.pet: self.delete(p["id"])
        self.pet = []; self.n = n; rng = random.Random(5)
        for _ in range(n):
            p = {"x": rng.random(), "y": rng.random(), "v": rng.uniform(.04, .1), "sw": rng.uniform(.01, .035), "ph": rng.uniform(0, 6.3),
                 "s": rng.choice([0, 0, 1, 1, 2]), "a": rng.uniform(0, 360), "ra": rng.uniform(-70, 70), "i": 0}
            p["id"] = self.create_image(-100, -100, image=FxBG.spr[p["s"]][0]); self.pet.append(p)
        self.tag_raise("card")
    def add_card(self, widget, inset=10, radius=26):
        """Под виджетом рисуется скруглённая подложка (с прозрачными углами); сам виджет — прямоугольник внутри неё."""
        self.cards.append({"w": widget, "id": self.create_image(0, 0, anchor="nw", tags=("card",)), "inset": inset, "r": radius, "size": None, "photo": None}); self.tag_raise("card")
    def sync_cards(self):
        for c in self.cards:
            w = c["w"]
            try:
                x, y, ww, hh = w.winfo_x(), w.winfo_y(), w.winfo_width(), w.winfo_height()
                if ww < 20 or hh < 20: continue
                d = c["inset"]; W, H = ww + 2 * d, hh + 2 * d
                if c["size"] != (W, H): c["photo"] = round_card_image(W, H, c["r"], w.cget("fg_color"), GLOW); self.itemconfigure(c["id"], image=c["photo"]); c["size"] = (W, H)
                self.coords(c["id"], x - d, y - d)
            except Exception: pass
    def tick(self, now, dt, q, anim, active):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 50 or h < 50 or not AnimBG.frames: return 0.0
        spent = 0.0; moving = anim and q != "low"
        fr = int(now * 8) % len(AnimBG.frames) if moving else 0
        redraw = (w, h) != self.size or (not moving and self.fi != 0)
        if moving and active and fr != self.fi and now - self.t_bg >= (0.16 if q == "high" else 0.4): redraw = True
        if redraw:
            t0 = time.time(); self.photo = ImageTk.PhotoImage(AnimBG.frames[fr].resize((w, h), Image.BILINEAR)); self.itemconfigure(self.bg_item, image=self.photo)
            self.size, self.fi, self.t_bg = (w, h), fr, now; spent = time.time() - t0
        n = {"high": 16, "mid": 8}.get(q, 0) if anim else 0; self.set_count(n)
        if n and active:
            for p in self.pet:
                p["y"] += p["v"] * dt; p["a"] = (p["a"] + p["ra"] * dt) % 360
                if p["y"] > 1.08: p["y"] = -0.08; p["x"] = random.random()
                self.coords(p["id"], (p["x"] + p["sw"] * math.sin(now * .9 + p["ph"])) * w, p["y"] * h)
                i = int(p["a"] // 20) % 18
                if i != p["i"]: p["i"] = i; self.itemconfigure(p["id"], image=FxBG.spr[p["s"]][i])
        return spent

class Card(ctk.CTkFrame):
    """Карточка с плавной подсветкой при наведении и кликом."""
    def __init__(self, master, command=None, base=PANEL, hover="#2d2142", **kw):
        kw.setdefault("corner_radius", 18); kw.setdefault("border_width", 1); kw.setdefault("border_color", mix(PANEL, "#ffffff", 0.12))
        super().__init__(master, fg_color=base, **kw)
        self._cmd, self._c0, self._c1, self._t, self._tg, self._run = command, base, hover, 0.0, 0.0, False
    def adopt(self):
        def walk(w): return [w] + [x for c in w.winfo_children() for x in walk(c)]
        for w in walk(self):
            w.bind("<Enter>", lambda e: self._go(1.0)); w.bind("<Leave>", self._leave); w.bind("<Button-1>", self._click)
    def _leave(self, e=None):
        try:
            x, y = self.winfo_pointerxy(); rx, ry = self.winfo_rootx(), self.winfo_rooty()
            if rx <= x < rx + self.winfo_width() and ry <= y < ry + self.winfo_height(): return
        except Exception: pass
        self._go(0.0)
    def _click(self, e=None):
        _sfx("click")
        if self._cmd: self._cmd()
    def _go(self, tg):
        if tg == 1.0 and self._tg != 1.0: _sfx("hover")
        self._tg = tg
        if not self._run: self._run = True; self._step()
    def _step(self):
        d = self._tg - self._t
        if abs(d) < 0.06: self._t = self._tg; self._run = False
        else: self._t += d * 0.35
        try: super().configure(fg_color=mix(self._c0, self._c1, self._t))
        except Exception: self._run = False; return
        if self._run: self.after(16, self._step)

def fmt_time(sec):
    h, m = divmod(int(sec) // 60, 60)
    return (f"{h} ч {m} мин" if h else f"{m} мин") if sec >= 60 else "—"

def fmt_size(n):
    return f"{n / 1073741824:.2f} ГБ" if n > 1073741824 else f"{n / 1048576:.0f} МБ"

def dir_size(p):
    t = 0
    for r, _, fs in os.walk(p):
        for f in fs:
            try: t += os.path.getsize(os.path.join(r, f))
            except OSError: pass
    return t

def nbt_parse(b):
    pos = [0]
    def rd(fmt):
        v = struct.unpack_from(fmt, b, pos[0])[0]; pos[0] += struct.calcsize(fmt); return v
    def rstr():
        n = rd(">H"); s = b[pos[0]:pos[0] + n].decode("utf-8", "replace"); pos[0] += n; return s
    def tag(t):
        if t == 1: return rd(">b")
        if t == 2: return rd(">h")
        if t == 3: return rd(">i")
        if t == 4: return rd(">q")
        if t == 5: return rd(">f")
        if t == 6: return rd(">d")
        if t == 7: n = rd(">i"); pos[0] += n; return None
        if t == 8: return rstr()
        if t == 9:
            it = rd(">b"); n = rd(">i"); return [tag(it) for _ in range(n)]
        if t == 10:
            d = {}
            while True:
                tt = rd(">b")
                if tt == 0: return d
                k = rstr(); d[k] = tag(tt)
        if t == 11: n = rd(">i"); pos[0] += 4 * n; return None
        if t == 12: n = rd(">i"); pos[0] += 8 * n; return None
    rd(">b"); rstr(); return tag(10)

MODES = {0: "Выживание", 1: "Творческий", 2: "Приключение", 3: "Наблюдатель"}
def world_info(w):
    r = {"path": w, "name": w.name, "mode": "", "ver": "", "last": w.stat().st_mtime, "size": dir_size(w), "icon": (w / "icon.png") if (w / "icon.png").exists() else None}
    try:
        with gzip.open(w / "level.dat") as f: d = nbt_parse(f.read())
        d = d.get("Data", d); r["name"] = d.get("LevelName") or w.name; r["mode"] = MODES.get(d.get("GameType"), "")
        r["ver"] = (d.get("Version") or {}).get("Name", ""); lp = d.get("LastPlayed")
        if lp: r["last"] = lp / 1000
    except Exception: pass
    return r

def mod_info(f):
    fb = f.name.replace(".disabled", "").replace(".jar", "")
    try:
        with zipfile.ZipFile(f) as z:
            names = z.namelist()
            if "fabric.mod.json" in names:
                j = json.loads(z.read("fabric.mod.json"), strict=False)
                return j.get("name") or j.get("id") or fb, str(j.get("version", "")), j.get("description") or ""
            for t in ("META-INF/neoforge.mods.toml", "META-INF/mods.toml"):
                if t in names:
                    s = z.read(t).decode("utf-8", "replace")
                    def g(k):
                        m = re.search(k + r'\s*=\s*"(.*?)"', s)
                        return m.group(1) if m else ""
                    m = re.search(r"description\s*=\s*(?:'''|\"\"\")(.*?)(?:'''|\"\"\")", s, re.S)
                    v = g("version"); v = "" if "$" in v else v
                    return g("displayName") or fb, v, (m.group(1).strip() if m else g("description"))
    except Exception: pass
    return fb, "", ""

ADJ = ["Sakura", "Neon", "Shadow", "Frost", "Cosmic", "Pixel", "Silent", "Crimson", "Lunar", "Turbo", "Mystic", "Ninja", "Golden", "Storm"]
NOUN = ["Fox", "Wolf", "Neko", "Ronin", "Dragon", "Blade", "Panda", "Ghost", "Raven", "Samurai", "Knight", "Cat", "Tiger", "Phoenix"]
def gen_nick():
    return (random.choice(ADJ) + random.choice(NOUN) + (str(random.randint(1, 99)) if random.random() < .6 else ""))[:16]

def read_fmj(j):
    try:
        with zipfile.ZipFile(j) as z: return json.loads(z.read("fabric.mod.json"), strict=False)
    except Exception: return {}
def ver_tuple(v): return tuple(int(x) for x in re.findall(r"\d+", str(v))[:4])
def extra_mods_dir():
    try: return Path(json.loads(BOOT.read_text(encoding="utf-8")).get("data_dir") or BOOT_DIR) / "my_mods"
    except Exception: return BOOT_DIR / "my_mods"
def mod_jars():
    jars = list(MODS_SRC.glob("*.jar")); d = extra_mods_dir()
    if d.exists(): jars += list(d.glob("*.jar"))
    return jars
_VIS_CACHE = {"key": None, "val": []}
def visuals_versions():
    """Версии Minecraft, под которые есть Sakura Visuals (на каждую — самая свежая версия мода): и встроенные, и добавленные пользователем."""
    jars = mod_jars()
    try: key = tuple(sorted((str(j), j.stat().st_mtime_ns, j.stat().st_size) for j in jars))
    except OSError: key = None
    if key is not None and key == _VIS_CACHE["key"]: return list(_VIS_CACHE["val"])
    best = {}
    for j in jars:
        fm = read_fmj(j)
        if fm.get("id") != "sakuravisuals": continue
        mc = (fm.get("depends") or {}).get("minecraft"); ver = str(fm.get("version", ""))
        if not isinstance(mc, str): continue
        mc = mc.strip().lstrip("=")
        if mc not in best or ver_tuple(ver) > ver_tuple(best[mc]["ver"]): best[mc] = {"mc": mc, "jar": j, "ver": ver, "size": j.stat().st_size}
    res = sorted(best.values(), key=lambda x: ver_tuple(x["mc"]), reverse=True); _VIS_CACHE.update(key=key, val=res); return list(res)
def best_jar_for(mc): return next((v["jar"] for v in visuals_versions() if v["mc"] == mc), None)

class Store:
    def __init__(self):
        boot = rj(BOOT, {})
        self.data = Path(boot.get("data_dir") or BOOT_DIR)
        self.reload()
    def reload(self):
        self.data.mkdir(parents=True, exist_ok=True)
        self.mc = self.data / "minecraft"; self.inst_dir = self.data / "instances"
        self.cfg = {"accounts": ["Player"], "account": "Player", "ram": 4, "java": "", "hide": False, "snapshots": False, "selected": "", "name": "", "tour": False, "sfx": True, "music": True, "music_vol": 35, "sfx_vol": 60, "track": 0, "music_file": "", "anim": True, "alpha": 100, "accent": "Сакура", "nav_order": [], "nav_hidden": [], "servers": [], "repo": "", "fx": "high", "shuffle": False, "jvm_opt": False, "jvm_extra": "", "edition": "java", "bedrock_preview": False, "bedrock_last": 0, "shortcut_done": False, "shortcut_asked": False}
        self.cfg.update(rj(self.data / "config.json", {}))
        self.instances = rj(self.data / "instances.json", [])
        if not self.instances:
            self.instances = [{"name": f"Sakura {v['mc']}", "mc": v["mc"], "loader": "Fabric", "ram": 0, "inject": True} for v in visuals_versions()] or [{"name": "Моя сборка", "mc": "1.21.4", "loader": "Fabric", "ram": 0, "inject": False}]
    def save(self):
        (self.data / "config.json").write_text(json.dumps(self.cfg, ensure_ascii=False, indent=1), encoding="utf-8")
        (self.data / "instances.json").write_text(json.dumps(self.instances, ensure_ascii=False, indent=1), encoding="utf-8")
    def inst(self, name): return next((i for i in self.instances if i["name"] == name), None)
    def path(self, inst): return self.inst_dir / slug(inst["name"])

ctk.CTk._deactivate_windows_window_header_manipulation = True   # тёмный заголовок ставим сами (dark_titlebar), без скрытия окна при старте
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.S = Store(); self.title(f"{APP} {VERSION}"); self.configure(fg_color=BG); self.minsize(1280, 720)
        try: self.iconbitmap(str(BASE / "assets" / "icon.ico"))
        except Exception: pass
        self.geometry("1280x760"); self.bind("<F11>", self.toggle_fs); self.fs = False
        self._q = queue.Queue(); self._t0 = time.time(); self.versions = []; self.busy = False; self.maxv = 1; self.icons = {}
        global AUDIO; AUDIO = Audio(self.S.cfg); threading.Thread(target=AnimBG.prepare, daemon=True).start(); Petals.prepare(); self.fx_list = []; self._fl = {}; self._pk = -1; self._slow = 0; self._shuf = 0; self.join = None; self.floaters = []
        try: self.attributes("-alpha", self.S.cfg.get("alpha", 100) / 100)
        except Exception: pass
        self.build_ui(); self.show("play"); self.apply_edition(True)
        self.after(30, self._start_timers); self.bind("<Control-Return>", lambda e: self.play()); [self.bind(f"<Control-Key-{i + 1}>", lambda e, k=k: self.show(k)) for i, (k, _) in enumerate(self.NAV[:9])]; self.bind("<Control-k>", self.open_palette); self.bind("<Control-K>", self.open_palette); self.bind("<Control-Cyrillic_ka>", self.open_palette)
        threading.Thread(target=self.load_versions, daemon=True).start()
        self.protocol("WM_DELETE_WINDOW", self.close)

    def maximize(self):
        try: self.state("zoomed")
        except Exception:
            try: self.attributes("-zoomed", True)
            except Exception: pass
    def toggle_fs(self, _=None):
        self.fs = not self.fs; self.attributes("-fullscreen", self.fs)
    def close(self): self._user_close = True; self.S.save(); AUDIO.stop(); self.destroy()
    def destroy(self):
        if not getattr(self, "_user_close", False) and time.time() - getattr(self, "_t0", 0) < 30: log_crash("окно закрыто в первые 30 секунд — кто вызвал destroy():")
        super().destroy()
    def report_callback_exception(self, exc, val, tb): log_crash("ошибка в обработчике интерфейса", exc, val, tb)
    def _start_timers(self):
        if not getattr(self, "_window_exists", True): self.after(40, self._start_timers); return
        self.after(0, self._poll); self.after(40, self.maximize); self.after(200, self.dark_titlebar)
        if not self.S.cfg.get("name"): self.after(350, self.start_onboarding)
        elif not self.S.cfg.get("shortcut_done"): self.after(3000, self.auto_shortcut)
        self.after(900, self.audio_boot); self.after(120, self.fx_tick); self.after(5000, self.check_update); self.after(20000, self.shuffle_tick)
    def auto_shortcut(self):
        if getattr(self, "ob", None) is None and not self.S.cfg.get("shortcut_done"): self.make_shortcut()
    def dark_titlebar(self):
        if not IS_WIN: return
        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id()); v = ctypes.c_int(1)
            for attr in (20, 19):
                if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(v), ctypes.sizeof(v)) == 0: break
            ctypes.windll.user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, 0x27)
        except Exception: pass
    def ui(self, fn): self._q.put(fn)   # потокобезопасно: UI трогает только главный поток
    def _poll(self):
        try:
            for _ in range(60):
                self._q.get_nowait()()
        except queue.Empty: pass
        except Exception as e: print('ui error:', e)
        self.after(25, self._poll)

    # ------------------------------------------------ layout
    def build_ui(self):
        side = ctk.CTkFrame(self, width=250, fg_color=PANEL, corner_radius=0); side.pack(side="left", fill="y"); side.pack_propagate(False)
        ctk.CTkLabel(side, text="", image=img("logo.png", (96, 96))).pack(pady=(26, 0))
        ctk.CTkLabel(side, text="SAKURA", font=("Segoe UI", 28, "bold"), text_color=PINK).pack()
        ctk.CTkLabel(side, text=f"L A U N C H E R   {VERSION}", font=("Segoe UI", 10), text_color=MUTED).pack(pady=(0, 12))
        Btn(side, text="🔎  Быстрый поиск   Ctrl+K", height=34, corner_radius=10, font=("Segoe UI", 12), fg_color=PANEL2, hover_color="#3a2550", text_color=TXT, command=self.open_palette).pack(fill="x", padx=14, pady=(0, 12))
        self.navbox = ctk.CTkFrame(side, fg_color="transparent"); self.navbox.pack(fill="x")
        self.nav = {}
        for key, label in self.NAV:
            self.nav[key] = Btn(self.navbox, text=label, anchor="w", height=38, corner_radius=11, font=("Segoe UI", 14), fg_color=PANEL, hover_color=PANEL2, text_color=TXT, command=lambda k=key: self.show(k))
        self.apply_nav()
        mini = ctk.CTkFrame(side, fg_color="transparent"); mini.pack(side="bottom", fill="x", padx=12, pady=(0, 14))
        self.mute_btn = Btn(mini, text="🔊", width=60, height=34, corner_radius=10, font=("Segoe UI", 15), fg_color=PANEL2, hover_color="#3a2550", text_color=TXT, command=self.toggle_music)
        self.next_btn = Btn(mini, text="⏭", width=60, height=34, corner_radius=10, font=("Segoe UI", 15), fg_color=PANEL2, hover_color="#3a2550", text_color=TXT, command=self.next_track)
        self.fs_btn = Btn(mini, text="⛶", width=60, height=34, corner_radius=10, font=("Segoe UI", 15), fg_color=PANEL2, hover_color="#3a2550", text_color=TXT, command=self.toggle_fs)
        for b in (self.mute_btn, self.next_btn, self.fs_btn): b.pack(side="left", expand=True, fill="x", padx=3)
        self.track_lbl = ctk.CTkLabel(side, text="", text_color=MUTED, font=("Segoe UI", 11)); self.track_lbl.pack(side="bottom", pady=(0, 6))
        Btn(side, text="🎲  Новый ник", height=34, corner_radius=10, font=("Segoe UI", 12), fg_color=PANEL2, hover_color="#3a2550", text_color=TXT, command=self.dlg_nicks).pack(side="bottom", fill="x", padx=14, pady=(0, 10))
        self.acc = ctk.CTkComboBox(side, values=self.S.cfg["accounts"], height=38, corner_radius=10, button_color=PINK, command=self.set_account)
        self.acc.set(self.S.cfg["account"]); self.acc.pack(side="bottom", fill="x", padx=14, pady=(0, 6))
        ctk.CTkLabel(side, text="Аккаунт (оффлайн)", text_color=MUTED, font=("Segoe UI", 11)).pack(side="bottom", anchor="w", padx=20, pady=(0, 4))
        self.area = ctk.CTkFrame(self, fg_color="transparent"); self.area.pack(side="right", fill="both", expand=True)
        self.pages = {k: ctk.CTkFrame(self.area, fg_color=BG, corner_radius=0) for k in self.nav}
        self.build_play(); self.build_inst(); self.build_mods(); self.build_vis(); self.build_gal(); self.build_worlds(); self.build_srv(); self.build_tools(); self.build_log(); self.build_settings()
        self.refreshers = {"play": self.refresh_play, "inst": self.refresh_inst, "mods": self.refresh_mods, "gal": self.refresh_gal, "worlds": self.refresh_worlds, "srv": self.refresh_srv, "vis": self.refresh_vis, "tools": lambda: None, "log": lambda: None, "set": self.refresh_settings}

    def show(self, key):
        self._tok = getattr(self, "_tok", 0) + 1; tok = self._tok
        for k, p in self.pages.items():
            self.nav[k].set_base(PINK2 if k == key else PANEL, HL if k == key else PANEL2)
            if k != key: p.place_forget()
        page = self.pages[key]; page.place(relx=0.03, rely=0, relwidth=1, relheight=1); page.lift()
        def step(n=0):
            if tok != self._tok: return
            page.place(relx=0.03 * (1 - n / 9) ** 3, rely=0, relwidth=1, relheight=1)
            if n < 9: self.after(14, lambda: step(n + 1))
            else: self.refreshers[key]()
        step()

    def set_account(self, v): self.S.cfg["account"] = v; self.S.save()

    def header(self, page, title, sub=""):
        h = ctk.CTkFrame(page, fg_color="transparent"); h.pack(fill="x", padx=36, pady=(28, 10))
        ctk.CTkLabel(h, text=title, font=("Segoe UI", 30, "bold"), text_color=TXT).pack(anchor="w")
        if sub: ctk.CTkLabel(h, text=sub, text_color=MUTED).pack(anchor="w")
        return h

    def btn(self, parent, text, cmd, w=None, kind="main", **kw):
        colors = {"main": (PINK, PINK2, "#1a0f18"), "dark": (PANEL2, "#3a2f49", TXT), "red": ("#5a2236", "#8a2f50", TXT)}[kind]
        a = dict(text=text, command=cmd, corner_radius=12, height=38, fg_color=colors[0], hover_color=colors[1], text_color=colors[2], font=("Segoe UI", 13, "bold"))
        if w: a["width"] = w
        a.update(kw); return Btn(parent, **a)

    # ------------------------------------------------ play page
    def build_play(self):
        p = self.pages["play"]
        self.bg_play = FxBG(p, self); self.bg_play.place(x=0, y=0, relwidth=1, relheight=1); self.fx_list.append(self.bg_play)
        hero = ctk.CTkFrame(p, fg_color="#150f1d", corner_radius=0, width=520, height=525); hero.place(relx=0.30, rely=0.5, anchor="center"); hero.pack_propagate(False); self.bg_play.add_card(hero)
        self.ed_seg = ctk.CTkSegmentedButton(hero, values=["☕ Java", "🧱 Bedrock"], selected_color=PINK, selected_hover_color=HL, unselected_color=PANEL2, font=("Segoe UI", 13, "bold"), command=self.set_edition); self.ed_seg.set("☕ Java"); self.ed_seg.pack(pady=(14, 0))
        self.hello = ctk.CTkLabel(hero, text="", text_color=PINK, font=("Segoe UI", 14, "bold")); self.hello.pack(pady=(8, 0))
        ctk.CTkLabel(hero, text="", image=img("logo.png", (100, 100))).pack()
        self.play_title = ctk.CTkLabel(hero, text="", font=("Segoe UI", 28, "bold"), text_color=TXT); self.play_title.pack()
        self.play_sub = ctk.CTkLabel(hero, text="", text_color=MUTED); self.play_sub.pack(pady=(0, 10))
        self.play_sel = ctk.CTkComboBox(hero, values=[""], width=360, height=42, corner_radius=12, button_color=PINK, command=self.pick_inst); self.play_sel.pack(pady=4)
        self.play_btn = Btn(hero, text="▶   ИГРАТЬ", width=360, height=68, corner_radius=18, font=("Segoe UI", 26, "bold"), fg_color=PINK, hover_color=HL, text_color="#1a0f18", command=self.play)
        self.play_btn.pack(pady=(14, 8))
        self.bar = ctk.CTkProgressBar(hero, width=360, height=10, progress_color=PINK); self.bar.set(0); self.bar.pack(pady=4)
        self.status = ctk.CTkLabel(hero, text="Готов к запуску", text_color=MUTED); self.status.pack()
        row = ctk.CTkFrame(hero, fg_color="transparent"); row.pack(pady=(14, 0))
        for txt, fn in [("📁 Папка", lambda: self.open_dir(self.S.path(self.cur_inst()))), ("🧩 Моды", lambda: self.goto_mods(self.cur_inst()["name"])), ("🖼 Скрины", lambda: self.show("gal")), ("🌍 Миры", lambda: self.show("worlds"))]:
            self.btn(row, txt, fn, w=96, height=34, kind="dark").pack(side="left", padx=4)
        panel = ctk.CTkFrame(p, fg_color="#150f1d", corner_radius=0, width=380, height=580); panel.place(relx=0.76, rely=0.5, anchor="center"); panel.pack_propagate(False); self.bg_play.add_card(panel)
        ctk.CTkLabel(panel, text="⚡ Быстрая информация", font=("Segoe UI", 18, "bold"), text_color=TXT).pack(anchor="w", padx=22, pady=(18, 6))
        grid = ctk.CTkFrame(panel, fg_color="transparent"); grid.pack(fill="x", padx=22); grid.grid_columnconfigure(1, weight=1)
        self.info_vals = {}
        for r, (k, label) in enumerate([("ver", "Версия Minecraft"), ("ld", "Загрузчик"), ("ram", "Память"), ("mods", "Моды"), ("worlds", "Миры"), ("shots", "Скриншоты"), ("size", "Размер сборки"), ("sak", "Мод Sakura"), ("last", "Последний запуск"), ("time", "Наиграно")]):
            ctk.CTkLabel(grid, text=label, text_color=MUTED, anchor="w").grid(row=r, column=0, sticky="w", pady=2)
            v = ctk.CTkLabel(grid, text="…", text_color=TXT, anchor="e", font=("Segoe UI", 13, "bold")); v.grid(row=r, column=1, sticky="e", padx=(14, 0)); self.info_vals[k] = v
        ctk.CTkLabel(panel, text="🧩 Что установлено и зачем", font=("Segoe UI", 16, "bold"), text_color=TXT).pack(anchor="w", padx=22, pady=(16, 4))
        self.info_mods = ctk.CTkFrame(panel, fg_color="transparent"); self.info_mods.pack(fill="both", expand=True, padx=22, pady=(0, 14))
        self.floaters = [(hero, 0.5, 5, 0.0), (panel, 0.5, 5, 2.4)]
    def refresh_play(self):
        names = [i["name"] for i in self.S.instances]; sel = self.S.cfg["selected"] if self.S.cfg["selected"] in names else names[0]
        self.hello.configure(text=f'Привет, {self.S.cfg["name"]}! 👋' if self.S.cfg.get("name") else ""); self.play_sel.configure(values=names); self.play_sel.set(sel); self.pick_inst(sel)
    def pick_inst(self, name):
        self.S.cfg["selected"] = name; i = self.S.inst(name)
        if self.S.cfg.get("edition") == "bedrock": self.play_title.configure(text="Minecraft Bedrock"); self.play_sub.configure(text="Windows  •  запуск из Microsoft Store"); self.refresh_info(); return
        if i: self.play_title.configure(text=i["name"]); self.play_sub.configure(text=f'Minecraft {i["mc"]}  •  {i["loader"]}'); self.refresh_info()
    def refresh_info(self):
        if self.S.cfg.get("edition") == "bedrock": return self.refresh_bedrock_info()
        i = self.cur_inst(); gd = self.S.path(i)
        def work():
            md = gd / "mods"; mods = sorted(md.glob("*.jar")) if md.exists() else []
            nw = len([d for d in (gd / "saves").iterdir() if d.is_dir()]) if (gd / "saves").exists() else 0
            ns = len(list((gd / "screenshots").glob("*.png"))) if (gd / "screenshots").exists() else 0
            rows = [mod_info(m) for m in mods[:4]]
            self.ui(lambda: self.apply_info(i, len(mods), nw, ns, dir_size(gd) if gd.exists() else 0, rows))
        threading.Thread(target=work, daemon=True).start()
    def apply_info(self, i, nm, nw, ns, size, rows):
        if self.S.cfg.get("edition") == "bedrock": return
        if i["name"] != self.cur_inst()["name"]: return
        if i["loader"] != "Fabric": sak = "только Fabric"
        elif not i.get("inject"): sak = "выключен"
        else:
            sak = "✔ подключится" if best_jar_for(i["mc"]) else "⏸ нет под " + i["mc"]
        last = time.strftime("%d.%m.%Y %H:%M", time.localtime(i["last"])) if i.get("last") else "ещё не запускали"
        vals = {"ver": i["mc"], "ld": i["loader"], "ram": f'{i.get("ram") or self.S.cfg["ram"]} ГБ', "mods": nm, "worlds": nw, "shots": ns, "size": fmt_size(size), "sak": sak, "last": last, "time": fmt_time(i.get("time", 0))}
        for k, v in vals.items(): self.info_vals[k].configure(text=str(v))
        for w in self.info_mods.winfo_children(): w.destroy()
        if not rows: ctk.CTkLabel(self.info_mods, text="Модов пока нет — загляни во вкладку «Моды»", text_color=MUTED, wraplength=330, justify="left").pack(anchor="w")
        for n, v, d in rows:
            ctk.CTkLabel(self.info_mods, text=f"{n}  {v}".strip(), text_color=TXT, font=("Segoe UI", 13, "bold"), anchor="w").pack(anchor="w")
            ctk.CTkLabel(self.info_mods, text=(d.replace("\n", " ")[:62] + "…") if len(d) > 62 else (d or "—"), text_color=MUTED, font=("Segoe UI", 11), anchor="w").pack(anchor="w", pady=(0, 5))

    # ------------------------------------------------ gallery
    def combo_fill(self, cb):
        names = [i["name"] for i in self.S.instances]; sel = self.S.cfg["selected"] if self.S.cfg["selected"] in names else names[0]
        cb.configure(values=names); cb.set(sel)
    def build_gal(self):
        p = self.pages["gal"]; self.header(p, "Галерея", "Твои скриншоты прямо в лаунчере (F2 в игре)")
        bar = ctk.CTkFrame(p, fg_color="transparent"); bar.pack(fill="x", padx=36)
        self.gal_inst = ctk.CTkComboBox(bar, values=[""], width=260, height=40, button_color=PINK, command=lambda v: self.load_gal()); self.gal_inst.pack(side="left")
        self.gal_info = ctk.CTkLabel(bar, text="", text_color=MUTED); self.gal_info.pack(side="left", padx=16)
        self.btn(bar, "📁 Папка", lambda: self.open_dir(self.S.path(self.S.inst(self.gal_inst.get())) / "screenshots"), w=100, kind="dark").pack(side="right")
        self.gal = ctk.CTkScrollableFrame(p, fg_color="transparent"); self.gal.pack(fill="both", expand=True, padx=26, pady=12)
        for c in range(4): self.gal.grid_columnconfigure(c, weight=1)
    def refresh_gal(self): self.combo_fill(self.gal_inst); self.load_gal()
    def load_gal(self):
        i = self.S.inst(self.gal_inst.get()); self._gtok = getattr(self, "_gtok", 0) + 1; tok = self._gtok
        for w in self.gal.winfo_children(): w.destroy()
        d = self.S.path(i) / "screenshots"
        files = sorted(d.glob("*.png"), key=lambda f: f.stat().st_mtime, reverse=True) if d.exists() else []
        self.gal_info.configure(text=f"{len(files)} шт.")
        if not files:
            ctk.CTkLabel(self.gal, text="Скриншотов пока нет. Нажми F2 в игре 📸", text_color=MUTED, font=("Segoe UI", 15)).grid(row=0, column=0, columnspan=4, pady=60); return
        shown = files[:48]; labels = []
        for n, f in enumerate(shown):
            l = ctk.CTkLabel(self.gal, text="…", width=300, height=170, fg_color=PANEL, corner_radius=12, text_color=MUTED)
            l.grid(row=n // 4, column=n % 4, padx=6, pady=6); l.bind("<Button-1>", lambda e, k=n: self.view_shot(shown, k)); labels.append(l)
        def work():
            for l, f in zip(labels, shown):
                if tok != self._gtok: return
                try: im = Image.open(f).convert("RGB"); im.thumbnail((300, 170))
                except Exception: continue
                def put(l=l, im=im):
                    try:
                        if tok == self._gtok: l.configure(image=ctk.CTkImage(im, size=im.size), text="")
                    except Exception: pass
                self.ui(put)
        threading.Thread(target=work, daemon=True).start()
    def view_shot(self, files, idx):
        d = ctk.CTkToplevel(self); d.title("Скриншот"); d.configure(fg_color=BG); d.geometry("1100x720"); d.after(150, d.focus)
        lbl = ctk.CTkLabel(d, text=""); lbl.pack(fill="both", expand=True, padx=10, pady=10)
        info = ctk.CTkLabel(d, text="", text_color=MUTED); info.pack()
        st = {"i": idx}
        def draw():
            f = files[st["i"]]
            try: im = Image.open(f); im.thumbnail((1060, 600)); lbl.configure(image=ctk.CTkImage(im, size=im.size), text="")
            except Exception: lbl.configure(text="Не удалось открыть", image=None)
            info.configure(text=f"{f.name}   ({st['i'] + 1}/{len(files)})")
        def go(dl): st["i"] = (st["i"] + dl) % len(files); draw()
        def rm():
            if not messagebox.askyesno(APP, "Удалить скриншот?", parent=d): return
            files.pop(st["i"]).unlink(missing_ok=True)
            if not files: d.destroy(); self.load_gal(); return
            st["i"] %= len(files); draw(); self.load_gal()
        row = ctk.CTkFrame(d, fg_color="transparent"); row.pack(pady=10)
        self.btn(row, "◀", lambda: go(-1), w=60, kind="dark").pack(side="left", padx=4)
        self.btn(row, "📁 В папке", lambda: self.open_dir(files[st["i"]].parent), w=120, kind="dark").pack(side="left", padx=4)
        self.btn(row, "🗑 Удалить", rm, w=120, kind="red").pack(side="left", padx=4)
        self.btn(row, "▶", lambda: go(1), w=60, kind="dark").pack(side="left", padx=4)
        d.bind("<Left>", lambda e: go(-1)); d.bind("<Right>", lambda e: go(1)); d.bind("<Escape>", lambda e: d.destroy()); draw()

    # ------------------------------------------------ worlds
    def build_worlds(self):
        p = self.pages["worlds"]; self.header(p, "Миры", "Все сохранения: режим, версия, размер, бэкап в один клик")
        bar = ctk.CTkFrame(p, fg_color="transparent"); bar.pack(fill="x", padx=36)
        self.wd_inst = ctk.CTkComboBox(bar, values=[""], width=260, height=40, button_color=PINK, command=lambda v: self.load_worlds()); self.wd_inst.pack(side="left")
        self.btn(bar, "📁 Папка миров", lambda: self.open_dir(self.S.path(self.S.inst(self.wd_inst.get())) / "saves"), w=140, kind="dark").pack(side="right")
        self.wd = ctk.CTkScrollableFrame(p, fg_color="transparent"); self.wd.pack(fill="both", expand=True, padx=26, pady=12)
    def refresh_worlds(self): self.combo_fill(self.wd_inst); self.load_worlds()
    def load_worlds(self):
        i = self.S.inst(self.wd_inst.get()); self._wtok = getattr(self, "_wtok", 0) + 1; tok = self._wtok
        for w in self.wd.winfo_children(): w.destroy()
        ctk.CTkLabel(self.wd, text="Загрузка…", text_color=MUTED).pack(pady=40)
        def work():
            d = self.S.path(i) / "saves"; res = []
            if d.exists():
                for w in sorted(d.iterdir()):
                    if w.is_dir(): res.append(world_info(w))
            self.ui(lambda: tok == self._wtok and self.show_worlds(i, res))
        threading.Thread(target=work, daemon=True).start()
    def show_worlds(self, inst, res):
        for w in self.wd.winfo_children(): w.destroy()
        if not res: return ctk.CTkLabel(self.wd, text="Миров пока нет — создай первый в игре 🌍", text_color=MUTED, font=("Segoe UI", 15)).pack(pady=60)
        for r in sorted(res, key=lambda x: -x["last"]):
            c = ctk.CTkFrame(self.wd, fg_color=PANEL, corner_radius=16); c.pack(fill="x", pady=5, padx=6)
            ic = ctk.CTkLabel(c, text="🌍", width=64, font=("Segoe UI", 30))
            if r["icon"]:
                try: ic = ctk.CTkLabel(c, text="", image=ctk.CTkImage(Image.open(r["icon"]), size=(64, 64)))
                except Exception: pass
            ic.pack(side="left", padx=14, pady=12)
            t = ctk.CTkFrame(c, fg_color="transparent"); t.pack(side="left", fill="y", pady=12)
            ctk.CTkLabel(t, text=r["name"], font=("Segoe UI", 17, "bold"), text_color=TXT).pack(anchor="w")
            det = " • ".join(x for x in [r["mode"], r["ver"], fmt_size(r["size"]), "сыграно " + time.strftime("%d.%m.%Y %H:%M", time.localtime(r["last"]))] if x)
            ctk.CTkLabel(t, text=det, text_color=MUTED).pack(anchor="w")
            b = ctk.CTkFrame(c, fg_color="transparent"); b.pack(side="right", padx=14)
            self.btn(b, "📁", lambda x=r: self.open_dir(x["path"]), w=44, kind="dark").pack(side="left", padx=3)
            self.btn(b, "💾 Бэкап", lambda x=r: self.backup_world(inst, x), w=100, kind="dark").pack(side="left", padx=3)
            self.btn(b, "🗑", lambda x=r: self.delete_world(x), w=44, kind="red").pack(side="left", padx=3)
    def backup_world(self, inst, r):
        def work():
            bd = self.S.path(inst) / "backups"; bd.mkdir(parents=True, exist_ok=True)
            dst = bd / f'{r["path"].name}_{time.strftime("%Y%m%d_%H%M%S")}.zip'
            with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
                for f in r["path"].rglob("*"):
                    if f.is_file(): z.write(f, Path(r["path"].name) / f.relative_to(r["path"]))
            self.ui(lambda: self.toast("Бэкап мира готов"))
        threading.Thread(target=work, daemon=True).start()
    def delete_world(self, r):
        if messagebox.askyesno(APP, f"Удалить мир «{r['name']}» навсегда?"): shutil.rmtree(r["path"], ignore_errors=True); self.load_worlds()

    # ------------------------------------------------ instances page
    def build_inst(self):
        p = self.pages["inst"]; h = self.header(p, "Сборки", "Создавай свои версии на Vanilla, Fabric, Forge и Quilt")
        self.btn(h, "＋ Создать сборку", self.dlg_create, w=200).place(relx=1, rely=0.3, anchor="ne")
        self.inst_list = ctk.CTkScrollableFrame(p, fg_color="transparent"); self.inst_list.pack(fill="both", expand=True, padx=26, pady=(0, 20))
    def refresh_inst(self):
        for w in self.inst_list.winfo_children(): w.destroy()
        for i in self.S.instances:
            c = ctk.CTkFrame(self.inst_list, fg_color=PANEL, corner_radius=16); c.pack(fill="x", pady=6, padx=6)
            ctk.CTkLabel(c, text="", image=img("logo.png", (54, 54))).pack(side="left", padx=16, pady=12)
            t = ctk.CTkFrame(c, fg_color="transparent"); t.pack(side="left", fill="y", pady=12)
            ctk.CTkLabel(t, text=i["name"], font=("Segoe UI", 18, "bold"), text_color=TXT).pack(anchor="w")
            ram = i.get("ram") or self.S.cfg["ram"]
            ctk.CTkLabel(t, text=f'Minecraft {i["mc"]} • {i["loader"]} • {ram} ГБ' + ("  • мод Sakura" if i.get("inject") else ""), text_color=MUTED).pack(anchor="w")
            r = ctk.CTkFrame(c, fg_color="transparent"); r.pack(side="right", padx=14)
            self.btn(r, "▶", lambda n=i["name"]: self.quick_play(n), w=46).pack(side="left", padx=3)
            self.btn(r, "Изменить", lambda n=i["name"]: self.dlg_create(n), w=90, kind="dark").pack(side="left", padx=3)
            self.btn(r, "🧩", lambda n=i["name"]: self.goto_mods(n), w=44, kind="dark").pack(side="left", padx=3)
            self.btn(r, "📁", lambda x=i: self.open_dir(self.S.path(x)), w=44, kind="dark").pack(side="left", padx=3)
            self.btn(r, "⧉", lambda x=i: self.dup(x), w=44, kind="dark").pack(side="left", padx=3)
            self.btn(r, "🗑", lambda n=i["name"]: self.delete_inst(n), w=44, kind="red").pack(side="left", padx=3)
    def quick_play(self, n): self.S.cfg["selected"] = n; self.show("play"); self.play()
    def goto_mods(self, n): self.S.cfg["selected"] = n; self.show("mods")
    def open_dir(self, p):
        p.mkdir(parents=True, exist_ok=True)
        os.startfile(p) if os.name == "nt" else subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(p)])
    def dup(self, i):
        n = dict(i); n["name"] = i["name"] + " копия"; self.S.instances.append(n)
        src = self.S.path(i)
        if src.exists(): shutil.copytree(src, self.S.path(n), dirs_exist_ok=True)
        self.S.save(); self.refresh_inst()
    def delete_inst(self, name):
        if len(self.S.instances) < 2: return messagebox.showinfo(APP, "Нужна хотя бы одна сборка.")
        if messagebox.askyesno(APP, f"Удалить «{name}» вместе с файлами (миры, моды)?"):
            i = self.S.inst(name); shutil.rmtree(self.S.path(i), ignore_errors=True); self.S.instances.remove(i); self.S.save(); self.refresh_inst()

    def dlg_create(self, edit=None):
        old = self.S.inst(edit) if edit else None
        d = ctk.CTkToplevel(self); d.title("Сборка"); d.geometry("520x680"); d.configure(fg_color=PANEL); d.after(120, d.grab_set)
        def lab(t): ctk.CTkLabel(d, text=t, text_color=MUTED).pack(anchor="w", padx=30, pady=(12, 2))
        lab("Название"); name = ctk.CTkEntry(d, height=40, corner_radius=10); name.pack(fill="x", padx=30); name.insert(0, old["name"] if old else "Моя сборка")
        lab("Загрузчик"); loader = ctk.CTkSegmentedButton(d, values=["Vanilla", "Fabric", "Forge", "Quilt"], selected_color=PINK, selected_hover_color=PINK2, unselected_color=PANEL2); loader.set(old["loader"] if old else "Fabric"); loader.pack(fill="x", padx=30)
        lab("Версия Minecraft")
        snaps = ctk.CTkSwitch(d, text="Снапшоты", progress_color=PINK)
        ver = ctk.CTkComboBox(d, values=[""], height=40, corner_radius=10, button_color=PINK); ver.pack(fill="x", padx=30); snaps.pack(anchor="w", padx=30, pady=6)
        def fill():
            ids = [v["id"] for v in self.versions if v["type"] == "release" or (snaps.get() and v["type"] == "snapshot")] or ["1.21.4"]
            ver.configure(values=ids); ver.set(old["mc"] if old else ids[0])
        snaps.configure(command=lambda: (fill(), upd_hint())); fill()
        hint = ctk.CTkLabel(d, text="", font=("Segoe UI", 11), wraplength=440, justify="left"); hint.pack(anchor="w", padx=30)
        def upd_hint(*_):
            have = [v["mc"] for v in visuals_versions()]; ok = ver.get() in have
            hint.configure(text="🌸 Для этой версии визуалы есть" if ok else "Для этой версии визуалов пока нет (есть: " + ", ".join(have) + ")", text_color="#6fe3a0" if ok else MUTED)
        ver.configure(command=upd_hint); upd_hint()
        lab("Оперативная память (ГБ, 0 = по умолчанию)"); ram = ctk.CTkSlider(d, from_=0, to=24, number_of_steps=24, button_color=PINK, progress_color=PINK); ram.set(old.get("ram", 0) if old else 0); ram.pack(fill="x", padx=30)
        inj = ctk.CTkSwitch(d, text="Подключать мой мод (Sakura Visuals) — только Fabric", progress_color=PINK); inj.pack(anchor="w", padx=30, pady=14)
        if not old or old.get("inject"): inj.select()
        def ok():
            n = name.get().strip()
            if not n or (self.S.inst(n) and (not old or n != old["name"])): return messagebox.showwarning(APP, "Введи уникальное название.")
            data = {"name": n, "mc": ver.get(), "loader": loader.get(), "ram": int(ram.get()), "inject": bool(inj.get())}
            if old: old.update(data)
            else: self.S.instances.append(data)
            self.S.save(); d.destroy(); self.refresh_inst()
        self.btn(d, "Сохранить" if old else "Создать", ok, height=46).pack(fill="x", padx=30, pady=16)

    # ------------------------------------------------ mods page
    def build_mods(self):
        p = self.pages["mods"]; self.header(p, "Моды", "Поиск на Modrinth — моды подбираются под версию и загрузчик выбранной сборки")
        bar = ctk.CTkFrame(p, fg_color="transparent"); bar.pack(fill="x", padx=36)
        self.mod_inst = ctk.CTkComboBox(bar, values=[""], width=240, height=40, button_color=PINK, command=lambda v: self.mod_changed()); self.mod_inst.pack(side="left")
        self.mod_q = ctk.CTkEntry(bar, placeholder_text="Поиск модов… (sodium, iris, jei)", height=40, width=360); self.mod_q.pack(side="left", padx=10); self.mod_q.bind("<Return>", lambda e: self.search_mods())
        self.btn(bar, "Найти", self.search_mods, w=100).pack(side="left")
        self.mod_tab = ctk.CTkSegmentedButton(bar, values=["Каталог", "Установлено"], selected_color=PINK, unselected_color=PANEL2, command=lambda v: self.mod_changed()); self.mod_tab.set("Каталог"); self.mod_tab.pack(side="right")
        self.mod_list = ctk.CTkScrollableFrame(p, fg_color="transparent"); self.mod_list.pack(fill="both", expand=True, padx=26, pady=12)
    def refresh_mods(self):
        names = [i["name"] for i in self.S.instances]; sel = self.S.cfg["selected"] if self.S.cfg["selected"] in names else names[0]
        self.mod_inst.configure(values=names); self.mod_inst.set(sel); self.mod_changed()
    def cur_mod_inst(self): return self.S.inst(self.mod_inst.get())
    def mod_changed(self):
        if self.mod_tab.get() == "Установлено": self.show_installed()
        else: self.search_mods()
    def clear_mods(self, msg=""):
        for w in self.mod_list.winfo_children(): w.destroy()
        if msg: ctk.CTkLabel(self.mod_list, text=msg, text_color=MUTED, font=("Segoe UI", 15)).pack(pady=40)
    def search_mods(self):
        i = self.cur_mod_inst()
        if i["loader"] == "Vanilla": return self.clear_mods("У Vanilla нет модов — выбери Fabric, Forge или Quilt в настройках сборки.")
        self.clear_mods("Загрузка…"); q = self.mod_q.get().strip()
        def work():
            try:
                f = json.dumps([["project_type:mod"], [f'versions:{i["mc"]}'], [f'categories:{i["loader"].lower()}']])
                r = http_json("https://api.modrinth.com/v2/search?" + urllib.parse.urlencode({"query": q, "facets": f, "limit": 25, "index": "relevance" if q else "downloads"}))["hits"]
                self.ui(lambda: self.show_hits(r, i))
            except Exception as e:
                msg = f"Ошибка сети: {e}"; self.ui(lambda: self.clear_mods(msg))
        threading.Thread(target=work, daemon=True).start()
    def show_hits(self, hits, inst):
        self.clear_mods("" if hits else "Ничего не найдено для этой версии.")
        for h in hits:
            c = ctk.CTkFrame(self.mod_list, fg_color=PANEL, corner_radius=14); c.pack(fill="x", pady=5, padx=6)
            ic = ctk.CTkLabel(c, text="🧩", width=56, font=("Segoe UI", 28)); ic.pack(side="left", padx=12, pady=10)
            if h.get("icon_url"): threading.Thread(target=self.load_icon, args=(h["icon_url"], ic), daemon=True).start()
            t = ctk.CTkFrame(c, fg_color="transparent"); t.pack(side="left", fill="both", expand=True, pady=8)
            ctk.CTkLabel(t, text=h["title"], font=("Segoe UI", 16, "bold"), text_color=TXT, anchor="w").pack(anchor="w")
            ctk.CTkLabel(t, text=h["description"][:110], text_color=MUTED, anchor="w").pack(anchor="w")
            ctk.CTkLabel(t, text=f'⬇ {h["downloads"]:,}'.replace(",", " "), text_color=PINK, font=("Segoe UI", 11)).pack(anchor="w")
            b = self.btn(c, "Установить", None, w=120); b.configure(command=lambda x=h, bb=b: self.install_mod(x["project_id"], inst, bb)); b.pack(side="right", padx=14)
    def load_icon(self, url, label):
        try:
            if url not in self.icons: self.icons[url] = Image.open(io.BytesIO(http_get(url))).convert("RGBA")
            im = ctk.CTkImage(self.icons[url], size=(48, 48)); self.ui(lambda: label.configure(image=im, text=""))
        except Exception: pass
    def install_mod(self, pid, inst, button):
        button.configure(state="disabled", text="…")
        def work():
            try:
                n = self.fetch_mod(pid, inst, set())
                self.ui(lambda: (button.configure(text=f"✔ Готово ({n})", fg_color=PANEL2), self.toast("Мод установлен")))
            except Exception as e:
                msg = str(e); self.ui(lambda: (button.configure(state="normal", text="Ошибка"), messagebox.showerror(APP, msg)))
        threading.Thread(target=work, daemon=True).start()
    def fetch_mod(self, pid, inst, seen):
        if pid in seen: return 0
        seen.add(pid); mods = self.S.path(inst) / "mods"; mods.mkdir(parents=True, exist_ok=True)
        q = urllib.parse.urlencode({"loaders": json.dumps([inst["loader"].lower()]), "game_versions": json.dumps([inst["mc"]])})
        vs = http_json(f"https://api.modrinth.com/v2/project/{pid}/version?{q}")
        if not vs: raise RuntimeError("Нет версии мода под эту сборку.")
        v = vs[0]; f = next((x for x in v["files"] if x.get("primary")), v["files"][0]); n = 0
        if not (mods / f["filename"]).exists(): (mods / f["filename"]).write_bytes(http_get(f["url"])); n = 1
        for dep in v.get("dependencies", []):
            if dep.get("dependency_type") == "required" and dep.get("project_id"):
                try: n += self.fetch_mod(dep["project_id"], inst, seen)
                except Exception: pass
        return n
    def show_installed(self):
        i = self.cur_mod_inst(); self.clear_mods(); mods = self.S.path(i) / "mods"
        files = sorted(list(mods.glob("*.jar")) + list(mods.glob("*.jar.disabled"))) if mods.exists() else []
        if not files: return self.clear_mods("В этой сборке модов пока нет.")
        for f in files:
            if f.name.startswith("_sakura_"): continue
            on = f.suffix == ".jar"; n, v, d = mod_info(f); c = ctk.CTkFrame(self.mod_list, fg_color=PANEL, corner_radius=12); c.pack(fill="x", pady=4, padx=6)
            left = ctk.CTkFrame(c, fg_color="transparent"); left.pack(side="left", fill="both", expand=True, padx=16, pady=10)
            sw = ctk.CTkSwitch(left, text=f"{n}  {v}".strip(), progress_color=PINK, font=("Segoe UI", 14, "bold")); sw.pack(anchor="w")
            ctk.CTkLabel(left, text=(d.replace("\n", " ")[:120] or "Без описания"), text_color=MUTED, anchor="w").pack(anchor="w", padx=44)
            if on: sw.select()
            sw.configure(command=lambda x=f, s=sw: (x.rename(x.with_suffix(".jar.disabled") if s.get() == 0 else x.with_name(x.name.replace(".disabled", ""))), self.show_installed()))
            self.btn(c, "Удалить", lambda x=f: (x.unlink(), self.show_installed()), w=90, kind="red").pack(side="right", padx=12)

    # ------------------------------------------------ tools page (свои функции)
    def build_tools(self):
        p = self.pages["tools"]; self.header(p, "Инструменты", "Фирменные функции Sakura Launcher")
        g = ctk.CTkFrame(p, fg_color="transparent"); g.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        tools = [("📤  Экспорт сборки", "Упаковать в ZIP и отправить другу", self.t_export),
                 ("📥  Импорт сборки", "Распаковать ZIP как новую сборку", self.t_import),
                 ("🖼  Галерея", "Скриншоты прямо в лаунчере", lambda: self.show("gal")),
                 ("🌍  Миры", "Список миров, бэкап, удаление", lambda: self.show("worlds")),
                 ("🎲  Генератор ника", "Крутые ники в один клик", self.dlg_nicks),
                 ("🚀  Буст FPS", "Sodium, Lithium и др. одной кнопкой", self.t_boost),
                 ("📋  Отчёт о системе", "Скопировать данные для баг-репорта", self.t_report),
                 ("🧹  Очистка кэша", "Удалить логи и краш-репорты", self.t_clean),
                 ("🔧  Проверить файлы", "Перепроверить и починить игру и Java", self.t_verify),
                 ("🧰  Fabric API", "Скачать Fabric API для выбранной сборки", self.t_fabric_api),
                 ("📂  Папка лаунчера", "Открыть данные на диске", lambda: self.open_dir(self.S.data))]
        for k, (t, d, f) in enumerate(tools):
            icon, _, title = t.partition("  ")
            c = Card(g, f); c.grid(row=k // 4, column=k % 4, padx=8, pady=8, sticky="nsew"); g.grid_columnconfigure(k % 4, weight=1); g.grid_rowconfigure(k // 4, weight=1)
            ctk.CTkLabel(c, text=icon, font=("Segoe UI", 34), text_color=PINK).pack(anchor="w", padx=22, pady=(16, 0))
            ctk.CTkLabel(c, text=title, font=("Segoe UI", 17, "bold"), text_color=TXT, anchor="w").pack(anchor="w", padx=22)
            ctk.CTkLabel(c, text=d, font=("Segoe UI", 12), text_color=MUTED, anchor="w", wraplength=190, justify="left").pack(anchor="w", padx=22, pady=(2, 12))
            c.adopt()
    def cur_inst(self): return self.S.inst(self.S.cfg["selected"]) or self.S.instances[0]
    def t_export(self):
        i = self.cur_inst(); dst = filedialog.asksaveasfilename(defaultextension=".zip", initialfile=slug(i["name"]) + ".zip")
        if not dst: return
        src = self.S.path(i); src.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("sakura-instance.json", json.dumps(i))
            for f in src.rglob("*"):
                if f.is_file(): z.write(f, "files/" + str(f.relative_to(src)))
        self.toast("Сборка экспортирована")
    def t_import(self):
        src = filedialog.askopenfilename(filetypes=[("ZIP", "*.zip")])
        if not src: return
        with zipfile.ZipFile(src) as z:
            meta = json.loads(z.read("sakura-instance.json")); n = meta["name"]
            while self.S.inst(n): n += " (импорт)"
            meta["name"] = n; dst = self.S.path(meta)
            for m in z.namelist():
                if m.startswith("files/") and not m.endswith("/"):
                    t = dst / m[6:]
                    if dst.resolve() in t.resolve().parents: t.parent.mkdir(parents=True, exist_ok=True); t.write_bytes(z.read(m))
        self.S.instances.append(meta); self.S.save(); self.show("inst")
    def dlg_nicks(self):
        d = ctk.CTkToplevel(self); d.title("Генератор ника"); d.geometry("560x420"); d.configure(fg_color=PANEL); d.after(120, d.grab_set)
        ctk.CTkLabel(d, text="🎲 Выбери ник", font=("Segoe UI", 22, "bold"), text_color=TXT).pack(pady=(20, 10))
        g = ctk.CTkFrame(d, fg_color="transparent"); g.pack(fill="both", expand=True, padx=20)
        def pick(n):
            if n not in self.S.cfg["accounts"]: self.S.cfg["accounts"].append(n)
            self.S.cfg["account"] = n; self.acc.configure(values=self.S.cfg["accounts"]); self.acc.set(n); self.S.save(); d.destroy()
        def fill():
            for w in g.winfo_children(): w.destroy()
            for k in range(12):
                n = gen_nick(); b = self.btn(g, n, lambda x=n: pick(x), kind="dark"); b.grid(row=k // 3, column=k % 3, padx=5, pady=5, sticky="ew"); g.grid_columnconfigure(k % 3, weight=1)
        fill(); self.btn(d, "🎲 Ещё варианты", fill, height=44).pack(fill="x", padx=30, pady=16)
    def t_boost(self):
        i = self.cur_inst()
        if i["loader"] != "Fabric": return messagebox.showinfo(APP, "Буст FPS работает для сборок на Fabric. Выбери такую сборку на главной.")
        if not messagebox.askyesno(APP, f"Установить Sodium, Lithium, FerriteCore, EntityCulling и ImmediatelyFast в «{i['name']}»?"): return
        self.set_status("Ставлю моды для FPS…")
        def work():
            ok, bad = [], []
            for s in ["sodium", "lithium", "ferrite-core", "entityculling", "immediatelyfast"]:
                try: self.fetch_mod(s, i, set()); ok.append(s)
                except Exception: bad.append(s)
            msg = "Установлено: " + (", ".join(ok) or "ничего") + ("\nНет под эту версию: " + ", ".join(bad) if bad else "")
            self.set_status("Готово"); self.ui(lambda: messagebox.showinfo(APP, msg))
        threading.Thread(target=work, daemon=True).start()
    def t_report(self):
        import platform
        i = self.cur_inst(); t = f"{APP} {VERSION}\nOS: {platform.platform()}\nPython: {platform.python_version()}\nСборка: {i['name']} | Minecraft {i['mc']} | {i['loader']} | RAM {i.get('ram') or self.S.cfg['ram']} ГБ\nПапка: {self.S.data}"
        self.clipboard_clear(); self.clipboard_append(t); messagebox.showinfo(APP, "Скопировано в буфер обмена ✔\n\n" + t)
    def t_clean(self):
        c = 0
        for i in self.S.instances:
            for sub in ("logs", "crash-reports"):
                p = self.S.path(i) / sub
                if p.exists(): shutil.rmtree(p, ignore_errors=True); c += 1
        self.toast(f"Очищено папок: {c}")

    # ------------------------------------------------ console
    def build_log(self):
        p = self.pages["log"]; self.header(p, "Консоль", "Логи установки и игры")
        self.logbox = ctk.CTkTextbox(p, fg_color=PANEL, corner_radius=14, font=("Consolas", 12), text_color="#d8cfe4"); self.logbox.pack(fill="both", expand=True, padx=36, pady=(0, 30))
    def log(self, s): self.ui(lambda: (self.logbox.insert("end", str(s) + "\n"), self.logbox.see("end")))

    # ------------------------------------------------ settings
    def build_settings(self):
        p = self.pages["set"]; self.header(p, "Настройки"); box = ctk.CTkScrollableFrame(p, fg_color="transparent"); box.pack(fill="both", expand=True, padx=26)
        def card(t):
            c = ctk.CTkFrame(box, fg_color=PANEL, corner_radius=16); c.pack(fill="x", pady=8, padx=10); ctk.CTkLabel(c, text=t, font=("Segoe UI", 17, "bold"), text_color=TXT).pack(anchor="w", padx=20, pady=(14, 4)); return c
        c = card("💾 Папка лаунчера (любой диск)")
        self.dir_lbl = ctk.CTkLabel(c, text="", text_color=PINK); self.dir_lbl.pack(anchor="w", padx=20)
        self.btn(c, "Выбрать другую папку / диск…", self.change_dir, w=280).pack(anchor="w", padx=20, pady=12)
        c = card("🧠 Оперативная память по умолчанию")
        self.ram_lbl = ctk.CTkLabel(c, text="", text_color=PINK); self.ram_lbl.pack(anchor="e", padx=20)
        self.ram_s = ctk.CTkSlider(c, from_=1, to=32, number_of_steps=31, button_color=PINK, progress_color=PINK, command=self.ram_changed); self.ram_s.pack(fill="x", padx=20, pady=(0, 16))
        c = card("☕ Java (пусто = скачается автоматически)")
        self.java = ctk.CTkEntry(c, height=38, placeholder_text="C:\\Program Files\\Java\\bin\\javaw.exe"); self.java.pack(fill="x", padx=20, pady=(0, 14))
        c = card("🎛 Поведение")
        self.hide = ctk.CTkSwitch(c, text="Сворачивать лаунчер при запуске игры", progress_color=PINK); self.hide.pack(anchor="w", padx=20, pady=(0, 14))
        self.btn(c, "Полный экран лаунчера (F11)", self.toggle_fs, w=260, kind="dark").pack(anchor="w", padx=20, pady=(0, 14))
        c = card("🔊 Звук и музыка")
        self.sfx_sw = ctk.CTkSwitch(c, text="Звуки нажатия и наведения на кнопки", progress_color=PINK, command=self.audio_changed); self.sfx_sw.pack(anchor="w", padx=20, pady=4)
        self.mus_sw = ctk.CTkSwitch(c, text="Музыка в лаунчере (когда запускается игра — пауза)", progress_color=PINK, command=self.audio_changed); self.mus_sw.pack(anchor="w", padx=20, pady=4)
        ctk.CTkLabel(c, text="Трек", text_color=MUTED).pack(anchor="w", padx=20, pady=(8, 0))
        self.trk = ctk.CTkComboBox(c, values=[n for n, _ in Audio.TRACKS], width=280, height=38, button_color=PINK, command=self.pick_track); self.trk.pack(anchor="w", padx=20, pady=(0, 4))
        self.shuf_sw = ctk.CTkSwitch(c, text="Менять трек каждые 3 минуты", progress_color=PINK, command=self.audio_changed); self.shuf_sw.pack(anchor="w", padx=20, pady=4)
        ctk.CTkLabel(c, text="Громкость музыки", text_color=MUTED).pack(anchor="w", padx=20, pady=(8, 0))
        self.mvol = ctk.CTkSlider(c, from_=0, to=100, button_color=PINK, progress_color=PINK, command=lambda v: self.audio_changed()); self.mvol.pack(fill="x", padx=20, pady=(0, 6))
        ctk.CTkLabel(c, text="Громкость звуков кнопок", text_color=MUTED).pack(anchor="w", padx=20)
        self.svol = ctk.CTkSlider(c, from_=0, to=100, button_color=PINK, progress_color=PINK, command=lambda v: self.audio_changed()); self.svol.pack(fill="x", padx=20, pady=(0, 8))
        row = ctk.CTkFrame(c, fg_color="transparent"); row.pack(fill="x", padx=20, pady=(4, 8))
        self.btn(row, "⏭ Следующий трек", self.next_track, w=170, kind="dark").pack(side="left")
        self.btn(row, "🎵 Своя музыка…", self.pick_music, w=160, kind="dark").pack(side="left", padx=8)
        self.btn(row, "↺ Стандартная", self.reset_music, w=140, kind="dark").pack(side="left")
        self.btn(c, "🔧 Проверить звук", self.audio_test, w=180, kind="dark").pack(anchor="w", padx=20, pady=(0, 6))
        self.audio_err = ctk.CTkLabel(c, text="", text_color="#ff6f8f"); self.audio_err.pack(anchor="w", padx=20, pady=(0, 8))
        c = card("🎨 Оформление")
        self.anim_sw = ctk.CTkSwitch(c, text="Переливающийся фон и плавающие окна", progress_color=PINK, command=self.look_changed); self.anim_sw.pack(anchor="w", padx=20, pady=4)
        ctk.CTkLabel(c, text="Качество анимации (если лагает — поставь ниже)", text_color=MUTED).pack(anchor="w", padx=20, pady=(8, 0))
        self.fx_seg = ctk.CTkSegmentedButton(c, values=["Высокое", "Среднее", "Низкое"], selected_color=PINK, selected_hover_color=HL, unselected_color=PANEL2, command=lambda v: self.look_changed()); self.fx_seg.pack(anchor="w", padx=20, pady=(2, 8))
        ctk.CTkLabel(c, text="Прозрачность окна", text_color=MUTED).pack(anchor="w", padx=20, pady=(8, 0))
        self.alpha_s = ctk.CTkSlider(c, from_=60, to=100, number_of_steps=40, button_color=PINK, progress_color=PINK, command=lambda v: self.look_changed()); self.alpha_s.pack(fill="x", padx=20, pady=(0, 8))
        ctk.CTkLabel(c, text="Цвет акцента (применится после перезапуска)", text_color=MUTED).pack(anchor="w", padx=20)
        row = ctk.CTkFrame(c, fg_color="transparent"); row.pack(anchor="w", padx=20, pady=(6, 10))
        cur = self.S.cfg.get("accent", "Сакура")
        for nm, (c1, c2) in ACCENTS.items():
            Btn(row, text="✔" if nm == cur else "", width=44, height=44, corner_radius=22, fg_color=c1, hover_color=c2, text_color="#1a0f18", font=("Segoe UI", 16, "bold"), command=lambda n=nm: self.set_accent(n)).pack(side="left", padx=4)
        ctk.CTkLabel(c, text="Меню слева: перетаскивай строки за ⠿, переключатель прячет раздел", text_color=MUTED).pack(anchor="w", padx=20, pady=(4, 0))
        self.build_nav_editor(c)
        c = card("🧱 Версия игры: Java / Bedrock")
        self.ed_set = ctk.CTkSegmentedButton(c, values=["☕ Java", "🧱 Bedrock"], selected_color=PINK, selected_hover_color=HL, unselected_color=PANEL2, command=self.set_edition); self.ed_set.pack(anchor="w", padx=20, pady=(0, 6))
        ctk.CTkLabel(c, text="Java — сборки, моды Modrinth и визуалы Sakura.", text_color=MUTED).pack(anchor="w", padx=20)
        ctk.CTkLabel(c, text="Bedrock — лаунчер запускает установленный Minecraft из Microsoft Store (нужна купленная игра; моды Java и визуалы там не работают).", text_color=MUTED, wraplength=720, justify="left").pack(anchor="w", padx=20)
        self.bed_prev = ctk.CTkSwitch(c, text="Использовать Minecraft Preview вместо обычной Bedrock", progress_color=PINK, command=lambda: (self.S.cfg.update(bedrock_preview=bool(self.bed_prev.get())), self.S.save(), self.refresh_info())); self.bed_prev.pack(anchor="w", padx=20, pady=(10, 4))
        self.btn(c, "🔎 Проверить Bedrock", self.bedrock_check, w=190, kind="dark").pack(anchor="w", padx=20, pady=(4, 14))
        c = card("⚡ Производительность")
        self.jvmopt_sw = ctk.CTkSwitch(c, text="Оптимизированные флаги Java (меньше фризов)", progress_color=PINK); self.jvmopt_sw.pack(anchor="w", padx=20, pady=4)
        ctk.CTkLabel(c, text="Свои аргументы Java (необязательно)", text_color=MUTED).pack(anchor="w", padx=20, pady=(8, 0))
        self.jvmx_e = ctk.CTkEntry(c, height=38, placeholder_text="-Dfile.encoding=UTF-8"); self.jvmx_e.pack(fill="x", padx=20, pady=(0, 14))
        c = card("🔄 Обновления")
        ctk.CTkLabel(c, text="Репозиторий GitHub — лаунчер сам скажет, когда выйдет новая версия", text_color=MUTED).pack(anchor="w", padx=20)
        row = ctk.CTkFrame(c, fg_color="transparent"); row.pack(fill="x", padx=20, pady=(4, 14))
        self.repo_e = ctk.CTkEntry(row, width=300, height=38, placeholder_text="ТВОЙ_НИК/SakuraLauncher"); self.repo_e.pack(side="left")
        self.btn(row, "Проверить сейчас", lambda: (self.S.cfg.update(repo=self.repo_e.get().strip()), self.check_update(True)), w=170, kind="dark").pack(side="left", padx=8)
        c = card("👋 Профиль и ярлык")
        row = ctk.CTkFrame(c, fg_color="transparent"); row.pack(fill="x", padx=20, pady=(0, 6))
        self.name_e = ctk.CTkEntry(row, width=240, height=38, placeholder_text="Твоё имя"); self.name_e.pack(side="left")
        self.btn(row, "Показать тур снова", self.start_onboarding, w=190, kind="dark").pack(side="left", padx=8)
        self.btn(c, "🖥  Добавить ярлык на рабочий стол", self.make_shortcut, w=330).pack(anchor="w", padx=20, pady=(6, 14))
        c = card("👤 Аккаунты")
        row = ctk.CTkFrame(c, fg_color="transparent"); row.pack(fill="x", padx=20, pady=(0, 14))
        self.new_nick = ctk.CTkEntry(row, width=220, height=38, placeholder_text="Новый ник"); self.new_nick.pack(side="left")
        self.btn(row, "Добавить", self.add_acc, w=100).pack(side="left", padx=8); self.btn(row, "Удалить текущий", self.del_acc, w=150, kind="red").pack(side="left")
        self.btn(box, "Сохранить настройки", self.save_settings, w=240).pack(anchor="w", padx=10, pady=16)
    def refresh_settings(self):
        self.dir_lbl.configure(text=str(self.S.data)); self.name_e.delete(0, "end"); self.name_e.insert(0, self.S.cfg.get("name", "")); self.ram_s.set(self.S.cfg["ram"]); self.ram_changed(self.S.cfg["ram"])
        self.java.delete(0, "end"); self.java.insert(0, self.S.cfg["java"]); (self.hide.select() if self.S.cfg["hide"] else self.hide.deselect()); self.sync_settings_extra()
    def ram_changed(self, v): self.ram_lbl.configure(text=f"{int(v)} ГБ")
    def save_settings(self):
        self.S.cfg.update(ram=int(self.ram_s.get()), java=self.java.get().strip(), hide=bool(self.hide.get()), name=self.name_e.get().strip(), repo=self.repo_e.get().strip(), jvm_opt=bool(self.jvmopt_sw.get()), jvm_extra=self.jvmx_e.get().strip()); self.S.save(); self.refresh_play(); self.toast("Настройки сохранены")
    def add_acc(self):
        n = re.sub(r"[^A-Za-z0-9_]", "", self.new_nick.get())[:16]
        if n and n not in self.S.cfg["accounts"]: self.S.cfg["accounts"].append(n)
        self.S.cfg["account"] = n or self.S.cfg["account"]; self.acc.configure(values=self.S.cfg["accounts"]); self.acc.set(self.S.cfg["account"]); self.S.save()
    def del_acc(self):
        a = self.acc.get()
        if len(self.S.cfg["accounts"]) > 1: self.S.cfg["accounts"].remove(a); self.S.cfg["account"] = self.S.cfg["accounts"][0]; self.acc.configure(values=self.S.cfg["accounts"]); self.acc.set(self.S.cfg["account"]); self.S.save()
    def change_dir(self):
        d = filedialog.askdirectory(title="Куда поместить данные лаунчера?")
        if not d: return
        new = Path(d) / "SakuraLauncher"
        move = messagebox.askyesno(APP, f"Перенести существующие данные в\n{new}\n?\n(Нет — начать с чистого листа)")
        self.S.save()
        if move and self.S.data.exists() and new != self.S.data:
            self.dir_lbl.configure(text="Копирую файлы… подожди"); self.update()
            shutil.copytree(self.S.data, new, dirs_exist_ok=True)
        BOOT.write_text(json.dumps({"data_dir": str(new)}))
        messagebox.showinfo(APP, "Готово! Перезапусти лаунчер."); self._user_close = True; self.destroy()

    # ------------------------------------------------ меню слева, звук, оформление
    NAV = [("play", "🎮  Играть"), ("inst", "📦  Сборки"), ("mods", "🧩  Моды"), ("vis", "🌸  Визуалы"), ("gal", "🖼  Галерея"), ("worlds", "🌍  Миры"), ("srv", "🌐  Серверы"), ("tools", "🛠  Инструменты"), ("log", "📜  Консоль"), ("set", "⚙  Настройки")]
    def get_nav_order(self):
        keys = [k for k, _ in self.NAV]; saved = [k for k in self.S.cfg.get("nav_order", []) if k in keys]
        return saved + [k for k in keys if k not in saved]
    def apply_nav(self):
        hidden = set(self.S.cfg.get("nav_hidden", [])) - {"play", "set"}
        for b in self.nav.values(): b.pack_forget()
        for k in self.get_nav_order():
            if k not in hidden: self.nav[k].pack(fill="x", padx=14, pady=2)
    def build_nav_editor(self, parent):
        self.nav_box = ctk.CTkFrame(parent, fg_color="transparent"); self.nav_box.pack(fill="x", padx=20, pady=(4, 14)); self._nd = None; self.draw_nav_editor()
    def draw_nav_editor(self):
        for w in self.nav_box.winfo_children(): w.destroy()
        names = dict(self.NAV); self.nav_order = self.get_nav_order(); self.nav_rows = {}; self.nav_sw = {}; hidden = set(self.S.cfg.get("nav_hidden", []))
        for key in self.nav_order:
            row = ctk.CTkFrame(self.nav_box, fg_color=PANEL2, corner_radius=10, height=42); row.pack(fill="x", pady=3); row.pack_propagate(False); self.nav_rows[key] = row
            grip = ctk.CTkLabel(row, text="⠿", width=34, font=("Segoe UI", 20), text_color=MUTED); grip.pack(side="left", padx=(10, 0))
            lab = ctk.CTkLabel(row, text=names[key], text_color=TXT); lab.pack(side="left", padx=6)
            if key not in ("play", "set"):
                sw = ctk.CTkSwitch(row, text="", width=46, progress_color=PINK, command=lambda k=key: self.toggle_nav(k)); sw.pack(side="right", padx=12); self.nav_sw[key] = sw
                if key not in hidden: sw.select()
            for w in (row, grip, lab):
                w.bind("<ButtonPress-1>", lambda e, k=key: self.nav_drag_start(k)); w.bind("<B1-Motion>", self.nav_drag_move); w.bind("<ButtonRelease-1>", self.nav_drag_end)
    def nav_drag_start(self, k):
        self._nd = k; self.nav_rows[k].configure(fg_color=mix(PINK, PANEL2, 0.6)); _sfx("click")
    def nav_drag_move(self, e):
        k = self._nd
        if not k: return
        others = [x for x in self.nav_order if x != k]
        pos = sum(1 for x in others if self.nav_rows[x].winfo_rooty() + self.nav_rows[x].winfo_height() / 2 < e.y_root)
        new = others[:pos] + [k] + others[pos:]
        if new != self.nav_order:
            self.nav_order = new
            for x in new: self.nav_rows[x].pack_forget()
            for x in new: self.nav_rows[x].pack(fill="x", pady=3)
    def nav_drag_end(self, e=None):
        k = self._nd; self._nd = None
        if not k: return
        self.nav_rows[k].configure(fg_color=PANEL2); self.S.cfg["nav_order"] = list(self.nav_order); self.S.save(); self.apply_nav()
    def toggle_nav(self, k):
        h = set(self.S.cfg.get("nav_hidden", []))
        (h.discard if self.nav_sw[k].get() else h.add)(k); self.S.cfg["nav_hidden"] = sorted(h); self.S.save(); self.apply_nav()

    def sync_audio_ui(self):
        on = self.S.cfg.get("music", True) and AUDIO.ok
        self.mute_btn.configure(text="🔊" if on else "🔇")
        self.track_lbl.configure(text=("♪ " + AUDIO.track_name()) if on else ("♪ музыка выключена" if AUDIO.ok else "звук недоступен"))
        if hasattr(self, "trk"): self.trk.set(AUDIO.track_name())
    def toggle_music(self):
        c = self.S.cfg; c["music"] = not c.get("music", True)
        AUDIO.start() if c["music"] else AUDIO.stop(); self.sync_audio_ui(); self.S.save()
        if hasattr(self, "mus_sw"): (self.mus_sw.select if c["music"] else self.mus_sw.deselect)()
    def next_track(self):
        self.S.cfg["music"] = True; AUDIO.next(); self.sync_audio_ui(); self.S.save()
        if hasattr(self, "mus_sw"): self.mus_sw.select()
    def audio_changed(self):
        c = self.S.cfg; was = c.get("music", True)
        c["sfx"] = bool(self.sfx_sw.get()); c["music"] = bool(self.mus_sw.get()); c["shuffle"] = bool(self.shuf_sw.get()); c["music_vol"] = int(self.mvol.get()); c["sfx_vol"] = int(self.svol.get())
        if c["music"] and not was: AUDIO.start()
        elif not c["music"] and was: AUDIO.stop()
        else: AUDIO.volume()
        self.sync_audio_ui()
    def look_changed(self):
        c = self.S.cfg; c["anim"] = bool(self.anim_sw.get()); c["alpha"] = int(self.alpha_s.get()); c["fx"] = {"Высокое": "high", "Среднее": "mid", "Низкое": "low"}[self.fx_seg.get()]
        try: self.attributes("-alpha", c["alpha"] / 100)
        except Exception: pass
    def sync_settings_extra(self):
        c = self.S.cfg
        for sw, k in ((self.sfx_sw, "sfx"), (self.mus_sw, "music"), (self.anim_sw, "anim")): (sw.select if c.get(k, True) else sw.deselect)()
        self.mvol.set(c.get("music_vol", 35)); self.svol.set(c.get("sfx_vol", 60)); self.alpha_s.set(c.get("alpha", 100))
        self.fx_seg.set({"high": "Высокое", "mid": "Среднее", "low": "Низкое"}.get(c.get("fx", "high"))); (self.shuf_sw.select if c.get("shuffle") else self.shuf_sw.deselect)(); self.trk.set(AUDIO.track_name())
        self.audio_err.configure(text=(f"Режим звука: {AUDIO.mode}" if AUDIO.ok else "Звук недоступен") + (f" — {AUDIO.err}" if AUDIO.err else ""), text_color="#ff6f8f" if (AUDIO.err or not AUDIO.ok) else MUTED)
        self.draw_nav_editor(); self.repo_e.delete(0, "end"); self.repo_e.insert(0, c.get("repo", "")); (self.jvmopt_sw.select if c.get("jvm_opt") else self.jvmopt_sw.deselect)(); self.jvmx_e.delete(0, "end"); self.jvmx_e.insert(0, c.get("jvm_extra", "")); self.ed_set.set("🧱 Bedrock" if c.get("edition") == "bedrock" else "☕ Java"); (self.bed_prev.select if c.get("bedrock_preview") else self.bed_prev.deselect)()
    def pick_music(self):
        f = filedialog.askopenfilename(filetypes=[("Музыка", "*.mp3 *.ogg *.wav *.flac")])
        if not f: return
        d = self.S.data / "music"; d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("custom.*"): old.unlink()
        dst = d / ("custom" + Path(f).suffix.lower()); shutil.copy(f, dst)
        self.S.cfg["music_file"] = str(dst); self.S.cfg["music"] = True; AUDIO.start(); self.sync_audio_ui(); self.S.save()
    def reset_music(self):
        self.S.cfg["music_file"] = ""; AUDIO.start(); self.sync_audio_ui(); self.S.save()
    def set_accent(self, name):
        self.S.cfg["accent"] = name; self.S.save()
        if messagebox.askyesno(APP, f"Цвет «{name}» сохранён. Перезапустить лаунчер сейчас, чтобы применить?"): self.restart()
    def restart(self):
        self._user_close = True; self.S.save(); env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
        subprocess.Popen([sys.executable] if getattr(sys, "frozen", False) else [sys.executable, str(Path(__file__).resolve())], env=env); self.destroy()

    def fx_tick(self):
        t0 = time.time()
        try:
            dt = min(0.1, t0 - getattr(self, "_fxt", t0)); self._fxt = t0
            if self.state() != "iconic":
                cfg = self.S.cfg; anim = cfg.get("anim", True); q = cfg.get("fx", "high"); active = self.focus_displayof() is not None
                self._fxn = getattr(self, "_fxn", 0) + 1
                for fx in list(self.fx_list):
                    if not fx.winfo_exists(): self.fx_list.remove(fx); continue
                    if not fx.winfo_viewable(): continue
                    sp = fx.tick(t0, dt, q, anim, active); fx.sync_cards()
                    if sp > 0.05 and anim and active: self._slow += 1
                    elif sp > 0: self._slow = max(0, self._slow - 1)
                if self._slow >= 4 and q != "low":
                    cfg["fx"] = "mid" if q == "high" else "low"; self._slow = 0; self.toast("Включён облегчённый режим анимации (Настройки → Оформление)", "⚡")
                if anim and active and q != "low" and self.pages["play"].winfo_viewable() and not getattr(self, "ob", None):
                    for w, base, amp, ph in self.floaters:
                        off = int(round(amp * math.sin(t0 * 1.1 + ph)))
                        if self._fl.get(id(w)) != off: self._fl[id(w)] = off; w.place(rely=base, y=off)
                    self.update_idletasks(); self.bg_play.sync_cards()
                    if self._fxn % 4 == 0 and not self.busy and self.play_btn._sk_tg == 0:
                        k = round((0.5 + 0.5 * math.sin(t0 * 2.2)) * 8)
                        if k != self._pk: self._pk = k; self.play_btn.set_base(mix(PINK, HL, k / 8 * 0.5))
        except Exception: pass
        self.after(max(8, 33 - int((time.time() - t0) * 1000)), self.fx_tick)

    # ------------------------------------------------ музыка: выбор трека и автосмена
    def pick_track(self, name):
        names = [n for n, _ in Audio.TRACKS]
        if name in names:
            self.S.cfg["track"] = names.index(name); self.S.cfg["music_file"] = ""; self.S.cfg["music"] = True; AUDIO.start(); self.sync_audio_ui(); self.S.save()
            if hasattr(self, "mus_sw"): self.mus_sw.select()
    def shuffle_tick(self):
        try:
            c = self.S.cfg
            if c.get("shuffle") and c.get("music", True) and AUDIO.ok and not self.busy and not c.get("music_file"):
                self._shuf += 20
                if self._shuf >= 180: self._shuf = 0; AUDIO.next(); self.sync_audio_ui()
        except Exception: pass
        self.after(20000, self.shuffle_tick)

    # ------------------------------------------------ обновления лаунчера
    def check_update(self, manual=False):
        repo = re.sub(r"^https?://github\.com/", "", self.S.cfg.get("repo", "").strip()).strip("/")
        if not repo:
            if manual: self.toast("Впиши репозиторий в формате ник/название", "ℹ")
            return
        def work():
            try:
                d = http_json(f"https://api.github.com/repos/{repo}/releases/latest")
                tag = d.get("tag_name", ""); url = d.get("html_url") or f"https://github.com/{repo}/releases"
                nv = tuple(int(x) for x in re.findall(r"\d+", tag)[:3]); cv = tuple(int(x) for x in re.findall(r"\d+", VERSION)[:3])
                if nv > cv: self.ui(lambda: self.ask_update(tag, url))
                elif manual: self.ui(lambda: self.toast("У тебя самая новая версия", "✔"))
            except Exception:
                if manual: self.ui(lambda: self.toast("Не удалось проверить обновления", "⚠"))
        threading.Thread(target=work, daemon=True).start()
    def ask_update(self, tag, url):
        if messagebox.askyesno(APP, f"Вышла новая версия {tag}. Открыть страницу скачивания?"): webbrowser.open(url)

    # ------------------------------------------------ серверы
    def build_srv(self):
        p = self.pages["srv"]; h = self.header(p, "Серверы", "Избранные серверы: кто онлайн и вход в один клик")
        self.btn(h, "＋ Добавить сервер", self.dlg_server, w=200).place(relx=1, rely=0.3, anchor="ne")
        self.srv_list = ctk.CTkScrollableFrame(p, fg_color="transparent"); self.srv_list.pack(fill="both", expand=True, padx=26, pady=(0, 20))
    def refresh_srv(self):
        for w in self.srv_list.winfo_children(): w.destroy()
        srvs = self.S.cfg.setdefault("servers", [])
        if not srvs: ctk.CTkLabel(self.srv_list, text="Серверов пока нет — добавь первый кнопкой «＋ Добавить сервер»", text_color=MUTED, font=("Segoe UI", 15)).pack(pady=60)
        for sv in srvs:
            c = ctk.CTkFrame(self.srv_list, fg_color=PANEL, corner_radius=16, border_width=1, border_color=mix(PANEL, "#ffffff", 0.1)); c.pack(fill="x", pady=6, padx=6)
            ctk.CTkLabel(c, text="🌐", font=("Segoe UI", 30), width=60, text_color=PINK).pack(side="left", padx=14, pady=12)
            t = ctk.CTkFrame(c, fg_color="transparent"); t.pack(side="left", fill="y", pady=12)
            ctk.CTkLabel(t, text=sv["name"], font=("Segoe UI", 18, "bold"), text_color=TXT).pack(anchor="w")
            ctk.CTkLabel(t, text=f'{sv["addr"]}   •   ' + ("🧱 Bedrock" if sv.get("edition") == "bedrock" else f'☕ Java · сборка: {sv.get("inst", "—")}'), text_color=MUTED).pack(anchor="w")
            st = ctk.CTkLabel(t, text="проверяю…", text_color=MUTED); st.pack(anchor="w")
            r = ctk.CTkFrame(c, fg_color="transparent"); r.pack(side="right", padx=14)
            self.btn(r, "▶  Играть", lambda x=sv: self.join_server(x), w=120).pack(side="left", padx=3)
            self.btn(r, "🗑", lambda x=sv: self.del_server(x), w=44, kind="red").pack(side="left", padx=3)
            threading.Thread(target=self.ping_server, args=(sv["addr"], st, sv.get("edition", "java")), daemon=True).start()
    def ping_server(self, addr, lab, edition="java"):
        try:
            d = http_json("https://api.mcsrvstat.us/" + ("bedrock/" if edition == "bedrock" else "") + "3/" + urllib.parse.quote(addr))
            if d.get("online"):
                pl = d.get("players") or {}; txt, col = f'🟢 онлайн   {pl.get("online", 0)}/{pl.get("max", "?")}   {(d.get("version") or "")[:24]}', "#6fe3a0"
            else: txt, col = "🔴 офлайн", "#ff6f8f"
        except Exception: txt, col = "⚪ статус недоступен", MUTED
        def put():
            try: lab.configure(text=txt, text_color=col)
            except Exception: pass
        self.ui(put)
    def join_server(self, sv):
        if sv.get("edition") == "bedrock": return self.play_bedrock(sv["addr"])
        if sv.get("inst") and self.S.inst(sv["inst"]): self.S.cfg["selected"] = sv["inst"]
        self.join = sv["addr"]; self.show("play"); self.play()
    def del_server(self, sv):
        if messagebox.askyesno(APP, f"Удалить сервер «{sv['name']}» из списка?"): self.S.cfg["servers"].remove(sv); self.S.save(); self.refresh_srv()
    def dlg_server(self):
        d = ctk.CTkToplevel(self); d.title("Сервер"); d.geometry("480x540"); d.configure(fg_color=PANEL); d.after(120, d.grab_set)
        def lab(t): ctk.CTkLabel(d, text=t, text_color=MUTED).pack(anchor="w", padx=30, pady=(14, 2))
        lab("Название"); name = ctk.CTkEntry(d, height=40, corner_radius=10, placeholder_text="Мой сервер"); name.pack(fill="x", padx=30)
        lab("Адрес (play.example.com или ip:порт)"); addr = ctk.CTkEntry(d, height=40, corner_radius=10); addr.pack(fill="x", padx=30)
        lab("Версия игры"); ed = ctk.CTkSegmentedButton(d, values=["☕ Java", "🧱 Bedrock"], selected_color=PINK, selected_hover_color=HL, unselected_color=PANEL2); ed.set("🧱 Bedrock" if self.S.cfg.get("edition") == "bedrock" else "☕ Java"); ed.pack(anchor="w", padx=30)
        lab("Сборка для входа (только Java)"); names = [i["name"] for i in self.S.instances]
        inst = ctk.CTkComboBox(d, values=names, height=40, button_color=PINK); inst.set(self.S.cfg["selected"] if self.S.cfg["selected"] in names else names[0]); inst.pack(fill="x", padx=30)
        def ok():
            a_ = addr.get().strip()
            if not a_: return messagebox.showwarning(APP, "Введи адрес сервера.", parent=d)
            self.S.cfg.setdefault("servers", []).append({"name": name.get().strip() or a_, "addr": a_, "inst": inst.get(), "edition": "bedrock" if "Bedrock" in ed.get() else "java"}); self.S.save(); d.destroy(); self.refresh_srv()
        self.btn(d, "Добавить", ok, height=46).pack(fill="x", padx=30, pady=22)

    # ------------------------------------------------ звук: запуск/диагностика
    def audio_boot(self):
        AUDIO.start(); self.sync_audio_ui(); self.log(f"Звук: режим={AUDIO.mode or 'выключен'} {AUDIO.err}")
        if not AUDIO.ok: self.after(4000, self.audio_retry)
    def audio_retry(self):
        AUDIO.retry(); self.sync_audio_ui(); self.log(f"Звук (повтор): режим={AUDIO.mode or 'выключен'} {AUDIO.err}")
    def audio_test(self):
        AUDIO.retry(); AUDIO.play("success"); self.sync_audio_ui(); self.sync_settings_extra()
        self.toast(f"Звук работает ({AUDIO.mode})" if AUDIO.ok else "Звук недоступен — смотри текст ниже", "🔊" if AUDIO.ok else "⚠")

    # ------------------------------------------------ уведомления (тосты)
    def toast(self, text, icon="✔"):
        try:
            f = ctk.CTkFrame(self, fg_color="#241a33", corner_radius=14, border_width=1, border_color=GLOW)
            ctk.CTkLabel(f, text=f"{icon}  {text}", text_color=TXT, font=("Segoe UI", 14, "bold")).pack(padx=20, pady=13)
            self._toasts = [t for t in getattr(self, "_toasts", []) if t.winfo_exists()]; slot = len(self._toasts); self._toasts.append(f); ry = 0.95 - slot * 0.085
            def go(n=0, out=False):
                if not f.winfo_exists(): return
                t = min(1, n / 10); e = 1 - (1 - t) ** 3
                f.place(relx=0.98 + 0.28 * (e if out else 1 - e), rely=ry, anchor="se"); f.lift()
                if n < 10: self.after(16, lambda: go(n + 1, out))
                elif out: f.destroy()
                else: self.after(2800, lambda: go(0, True))
            go()
        except Exception: pass

    # ------------------------------------------------ быстрый поиск (Ctrl+K)
    def open_palette(self, _=None):
        if getattr(self, "pal", None) is not None and self.pal.winfo_exists(): self.pal.destroy(); self.pal = None; return
        acts = [("🎮  Играть", self.play), ("🏠  Главный экран", lambda: self.show("play")), ("📦  Сборки", lambda: self.show("inst")), ("🧩  Моды", lambda: self.show("mods")), ("🌸  Визуалы", lambda: self.show("vis")),
                ("🖼  Галерея скриншотов", lambda: self.show("gal")), ("🌍  Миры", lambda: self.show("worlds")), ("🧱  Переключить Java / Bedrock", self.toggle_edition), ("🌐  Серверы", lambda: self.show("srv")), ("🛠  Инструменты", lambda: self.show("tools")), ("📜  Консоль", lambda: self.show("log")),
                ("⚙  Настройки", lambda: self.show("set")), ("➕  Создать сборку", self.dlg_create), ("🎲  Новый ник", self.dlg_nicks), ("⏭  Следующий трек", self.next_track),
                ("🔇  Музыка вкл/выкл", self.toggle_music), ("📁  Папка игры", lambda: self.open_dir(self.S.path(self.cur_inst()))), ("🖥  Ярлык на рабочий стол", self.make_shortcut),
                ("⛶  Полный экран", self.toggle_fs), ("👋  Показать тур", self.start_onboarding), ("🔄  Перезапустить лаунчер", self.restart)]
        self.pal = ctk.CTkFrame(self, fg_color="#1c1526", corner_radius=20, border_width=1, border_color=GLOW, width=560, height=440)
        self.pal.place(relx=0.5, rely=0.2, anchor="n"); self.pal.pack_propagate(False); self.pal.lift()
        e = ctk.CTkEntry(self.pal, height=48, corner_radius=14, font=("Segoe UI", 18), placeholder_text="Что сделать?  (Esc — закрыть)"); e.pack(fill="x", padx=16, pady=16); e.focus_set()
        box = ctk.CTkFrame(self.pal, fg_color="transparent"); box.pack(fill="both", expand=True, padx=12); st = {"items": []}
        def close(): 
            if self.pal is not None and self.pal.winfo_exists(): self.pal.destroy()
            self.pal = None
        def run(fn): close(); self.after(80, fn)
        def render(*_):
            q = e.get().strip().lower()
            for w in box.winfo_children(): w.destroy()
            st["items"] = [a for a in acts if q in a[0].lower()][:7]
            for i, (t, fn) in enumerate(st["items"]): self.btn(box, t, lambda f=fn: run(f), kind="main" if i == 0 else "dark", height=40, anchor="w").pack(fill="x", pady=3)
        e.bind("<KeyRelease>", lambda ev: render() if ev.keysym not in ("Return", "Escape") else None)
        e.bind("<Return>", lambda ev: st["items"] and run(st["items"][0][1])); e.bind("<Escape>", lambda ev: close()); render()

    # ------------------------------------------------ визуалы (версии, выбор, добавление новых jar)
    def apply_visuals_choice(self, choice):
        first = None
        for mc, on in choice.items():
            inst = next((i for i in self.S.instances if i["mc"] == mc and i["loader"] == "Fabric"), None)
            if inst: inst["inject"] = on
            elif on:
                nm = f"Sakura {mc}"
                while self.S.inst(nm): nm += "+"
                inst = {"name": nm, "mc": mc, "loader": "Fabric", "ram": 0, "inject": True}; self.S.instances.append(inst)
            if on and inst and first is None: first = inst
        if first: self.S.cfg["selected"] = first["name"]
        self.S.save()
    def build_vis(self):
        p = self.pages["vis"]; h = self.header(p, "Sakura Visuals", "Версии Minecraft, на которых установлены визуалы")
        self.btn(h, "➕ Добавить jar мода…", self.add_visuals_jar, w=210).place(relx=1, rely=0.3, anchor="ne")
        self.vis_list = ctk.CTkScrollableFrame(p, fg_color="transparent"); self.vis_list.pack(fill="both", expand=True, padx=26, pady=(0, 6))
        box = ctk.CTkFrame(p, fg_color=PANEL, corner_radius=16, border_width=1, border_color=mix(PANEL, "#ffffff", 0.1)); box.pack(fill="x", padx=36, pady=(0, 22))
        ctk.CTkLabel(box, text="🔍 Есть ли визуалы для версии Minecraft?", font=("Segoe UI", 15, "bold"), text_color=TXT).pack(anchor="w", padx=20, pady=(14, 4))
        row = ctk.CTkFrame(box, fg_color="transparent"); row.pack(fill="x", padx=20, pady=(0, 14))
        self.vis_ver = ctk.CTkComboBox(row, values=[""], width=190, height=38, button_color=PINK, command=lambda v: self.vis_check()); self.vis_ver.pack(side="left")
        self.vis_res = ctk.CTkLabel(row, text="", text_color=MUTED, wraplength=620, justify="left"); self.vis_res.pack(side="left", padx=16)
    def refresh_vis(self):
        for w in self.vis_list.winfo_children(): w.destroy()
        vv = visuals_versions()
        if not vv: ctk.CTkLabel(self.vis_list, text="Визуалов пока нет — нажми «➕ Добавить jar мода…»", text_color=MUTED, font=("Segoe UI", 15)).pack(pady=50)
        for v in vv:
            inst = next((i for i in self.S.instances if i["mc"] == v["mc"] and i["loader"] == "Fabric"), None); on = bool(inst and inst.get("inject"))
            c = ctk.CTkFrame(self.vis_list, fg_color=PANEL, corner_radius=16, border_width=1, border_color=GLOW if on else mix(PANEL, "#ffffff", 0.1)); c.pack(fill="x", pady=6, padx=6)
            ctk.CTkLabel(c, text="🌸", font=("Segoe UI", 34), width=64, text_color=PINK).pack(side="left", padx=14, pady=12)
            t = ctk.CTkFrame(c, fg_color="transparent"); t.pack(side="left", fill="y", pady=12)
            ctk.CTkLabel(t, text=f'Minecraft {v["mc"]}', font=("Segoe UI", 19, "bold"), text_color=TXT).pack(anchor="w")
            ctk.CTkLabel(t, text=f'Sakura Visuals {v["ver"]}   •   {max(1, v["size"] // 1024)} КБ   •   Fabric', text_color=MUTED).pack(anchor="w")
            st = ("✔ Включены в сборке «" + inst["name"] + "»") if on else (("⏸ Выключены в сборке «" + inst["name"] + "»") if inst else "Сборки для этой версии ещё нет")
            ctk.CTkLabel(t, text=st, text_color="#6fe3a0" if on else MUTED).pack(anchor="w")
            r = ctk.CTkFrame(c, fg_color="transparent"); r.pack(side="right", padx=14)
            sw = ctk.CTkSwitch(r, text="Включить", progress_color=PINK); (sw.select if on else sw.deselect)()
            sw.configure(command=lambda mc=v["mc"], s=sw: self.set_visuals(mc, bool(s.get()))); sw.pack(side="left", padx=10)
            self.btn(r, "▶  Играть", lambda mc=v["mc"]: self.play_visuals(mc), w=110).pack(side="left", padx=3)
        ids = [x["id"] for x in self.versions if x["type"] == "release"][:80] or [v["mc"] for v in vv] or ["1.21.4"]
        self.vis_ver.configure(values=ids)
        if self.vis_ver.get() not in ids: self.vis_ver.set(ids[0])
        self.vis_check()
    def vis_check(self):
        mc = self.vis_ver.get(); vv = {v["mc"]: v for v in visuals_versions()}
        if mc in vv: txt, col = f'✔ Для Minecraft {mc} визуалы есть (версия {vv[mc]["ver"]}).', "#6fe3a0"
        else: txt, col = f'✖ Для Minecraft {mc} визуалов пока нет: мод собирается отдельно под каждую версию игры. Есть для: {", ".join(vv) or "—"}.', "#ff9a8f"
        self.vis_res.configure(text=txt, text_color=col)
    def set_visuals(self, mc, on):
        self.apply_visuals_choice({mc: on}); self.refresh_vis(); self.toast(f"Визуалы для {mc}: {'включены' if on else 'выключены'}", "🌸")
    def play_visuals(self, mc):
        self.apply_visuals_choice({mc: True}); self.show("play"); self.play()
    def add_visuals_jar(self):
        files = filedialog.askopenfilenames(title="Выбери jar Sakura Visuals", filetypes=[("Мод Fabric", "*.jar")])
        if not files: return
        d = extra_mods_dir(); d.mkdir(parents=True, exist_ok=True); added = []
        for f in files:
            fm = read_fmj(f); mc = (fm.get("depends") or {}).get("minecraft")
            if fm.get("id") != "sakuravisuals" or not isinstance(mc, str): self.toast(f"{Path(f).name}: это не Sakura Visuals", "⚠"); continue
            shutil.copy(f, d / Path(f).name); added.append(mc.strip().lstrip("="))
        if added: self.toast("Добавлено: Minecraft " + ", ".join(added), "🌸"); self.refresh_vis()

    def ob_visuals(self):
        vv = visuals_versions()
        if not vv: return self.ob_greet()
        fr = self.ob_frame()
        ctk.CTkLabel(fr, text="🌸", font=("Segoe UI", 44), text_color=PINK).pack(pady=(26, 0))
        t = ctk.CTkLabel(fr, text="", font=("Segoe UI", 28, "bold"), text_color=PINK); t.pack()
        def reveal():
            if not fr.winfo_exists(): return
            s = ctk.CTkLabel(fr, text="Sakura Visuals установлены для этих версий Minecraft.\nОтметь, где включить — потом можно поменять в разделе «Визуалы».", font=("Segoe UI", 13), text_color=self.CARD, justify="center", wraplength=540); s.pack(pady=(4, 8)); self.ob_fade(s, MUTED)
            box = ctk.CTkScrollableFrame(fr, fg_color="transparent", height=196); box.pack(fill="x", padx=50); sel = {}
            for v in vv:
                row = ctk.CTkFrame(box, fg_color=PANEL2, corner_radius=14, height=50); row.pack(fill="x", pady=4); row.pack_propagate(False)
                ctk.CTkLabel(row, text=f'Minecraft {v["mc"]}', font=("Segoe UI", 16, "bold"), text_color=TXT).pack(side="left", padx=18)
                ctk.CTkLabel(row, text=f'Visuals {v["ver"]}', text_color=MUTED).pack(side="left")
                sw = ctk.CTkSwitch(row, text="", width=46, progress_color=PINK); sw.select(); sw.pack(side="right", padx=16); sel[v["mc"]] = sw
            ctk.CTkLabel(fr, text="Для других версий визуалов пока нет: под каждую версию игры мод собирается отдельно.", font=("Segoe UI", 11), text_color=MUTED, wraplength=520).pack(pady=(8, 6))
            self.ob_button(fr, "Продолжить  →", lambda: (self.apply_visuals_choice({mc: bool(w.get()) for mc, w in sel.items()}), self.ob_greet())).pack(pady=(4, 0))
        self.ob_type(t, "Выбери визуалы", 40, reveal)

    def jvm_args(self, ram):
        a = [f"-Xmx{ram}G", "-Xms512M"]
        if self.S.cfg.get("jvm_opt"): a += ["-XX:+UseG1GC", "-XX:+ParallelRefProcEnabled", "-XX:MaxGCPauseMillis=100", "-XX:+DisableExplicitGC"]
        return a + self.S.cfg.get("jvm_extra", "").split()

    # ------------------------------------------------ onboarding + ярлык
    CARD = "#150f1d"
    TOUR = [("🎮", "Играть", "Главный экран. Выбери сборку и нажми большую кнопку — лаунчер сам скачает игру и Java. Справа живая информация: что установлено и зачем."),
            ("📦", "Сборки", "Создавай свои версии на Vanilla, Fabric, Forge и Quilt. Изменить, скопировать, удалить — всё в одном месте."),
            ("🧩", "Моды", "Каталог Modrinth. Моды подбираются под версию и загрузчик твоей сборки, нужные зависимости ставятся сами."),
            ("🖼", "Галерея и миры", "Скриншоты и сохранения смотришь прямо в лаунчере. Бэкап мира — одна кнопка."),
            ("🧱", "Java и Bedrock", "Переключатель ☕ Java / 🧱 Bedrock есть на главном экране и в Настройках. Java: сборки, моды и визуалы. Bedrock: лаунчер запускает игру из Microsoft Store (нужна купленная игра)."),
            ("🌸", "Визуалы", "Здесь видно, на каких версиях Minecraft установлены Sakura Visuals. Включай и выключай их в один клик и добавляй новые jar."),
            ("🌐", "Серверы", "Добавляй любимые серверы: лаунчер показывает, кто онлайн, и заходит на сервер одним кликом."),
            ("🛠", "Инструменты", "Экспорт сборки другу, буст FPS, генератор ника, отчёт о системе и другие фишки."),
            ("⚙", "Настройки", "Папка лаунчера на любом диске, память, Java, аккаунты и ярлык на рабочий стол. F11 — полный экран.")]

    def start_onboarding(self):
        if getattr(self, "ob", None) is not None and self.ob.winfo_exists(): return
        self.ob = ctk.CTkFrame(self, fg_color=BG, corner_radius=0); self.ob.place(x=0, y=0, relwidth=1, relheight=1); self.ob.lift()
        bgl = FxBG(self.ob, self); bgl.place(x=0, y=0, relwidth=1, relheight=1); self.fx_list.append(bgl)
        self.card = ctk.CTkFrame(self.ob, fg_color=self.CARD, corner_radius=0, width=640, height=480); self.card.place(relx=0.5, rely=0.5, anchor="center"); self.card.pack_propagate(False); bgl.add_card(self.card, radius=30)
        if self.S.cfg.get("name"): self.ob_tour(0)
        else: self.ob_name()

    def ob_frame(self):
        for w in self.card.winfo_children(): w.destroy()
        fr = ctk.CTkFrame(self.card, fg_color="transparent")
        def step(n=0):
            if not fr.winfo_exists(): return
            fr.place(relx=0.12 * (1 - n / 10) ** 3, rely=0, relwidth=1, relheight=1)
            if n < 10: self.after(14, lambda: step(n + 1))
        step(); return fr
    def ob_logo(self, fr, size=120):
        lg = ctk.CTkLabel(fr, text="", image=img("logo.png", (size, size))); lg.place(relx=.5, y=80, anchor="center")
        def bob(n=0):
            if not lg.winfo_exists(): return
            lg.place(y=80 + 6 * math.sin(n / 8)); self.after(33, lambda: bob(n + 1))
        bob(); return lg
    def ob_type(self, lab, text, speed=40, then=None):
        def st(n=0):
            if not lab.winfo_exists(): return
            lab.configure(text=text[:n] + ("▌" if n < len(text) else ""))
            if n < len(text): self.after(speed, lambda: st(n + 1))
            else:
                lab.configure(text=text)
                if then: self.after(150, then)
        st()
    def ob_fade(self, lab, color, steps=12):
        def st(n=0):
            if not lab.winfo_exists(): return
            lab.configure(text_color=mix(self.CARD, color, n / steps))
            if n < steps: self.after(25, lambda: st(n + 1))
        st()
    def ob_button(self, fr, text, cmd, w=400):
        return Btn(fr, text=text, width=w, height=54, corner_radius=18, font=("Segoe UI", 17, "bold"), fg_color=PINK, hover_color=HL, text_color="#1a0f18", command=cmd)

    def ob_name(self):
        fr = self.ob_frame(); self.ob_logo(fr)
        t = ctk.CTkLabel(fr, text="", font=("Segoe UI", 36, "bold"), text_color=TXT); t.pack(pady=(175, 0))
        def reveal():
            if not fr.winfo_exists(): return
            s = ctk.CTkLabel(fr, text="Как вас зовут?", font=("Segoe UI", 19), text_color=self.CARD); s.pack(pady=(4, 14)); self.ob_fade(s, MUTED)
            e = ctk.CTkEntry(fr, width=400, height=56, corner_radius=18, font=("Segoe UI", 21), justify="center", placeholder_text="Ваше имя…"); e.pack(); e.focus()
            h = ctk.CTkLabel(fr, text="Имя — для приветствия. Ник для игры выберем на следующем шаге.", font=("Segoe UI", 11), text_color=self.CARD); h.pack(pady=8); self.ob_fade(h, MUTED)
            def go(_=None):
                n = e.get().strip()
                if not n:
                    e.configure(border_color="#ff4f6d"); self.after(700, lambda: e.winfo_exists() and e.configure(border_color="#565B5E")); return
                self.S.cfg["name"] = n[:24]; self.S.save(); self.ob_nick()
            e.bind("<Return>", go); self.ob_button(fr, "Отправить  →", go).pack(pady=(6, 0))
        self.ob_type(t, "Здравствуйте! 👋", 45, reveal)

    def ob_nick(self):
        fr = self.ob_frame(); self.ob_logo(fr, 100)
        t = ctk.CTkLabel(fr, text="", font=("Segoe UI", 30, "bold"), text_color=PINK); t.pack(pady=(150, 0))
        def reveal():
            if not fr.winfo_exists(): return
            s = ctk.CTkLabel(fr, text="Его увидят в игре. Латиница, цифры и _ (3–16 символов)", font=("Segoe UI", 12), text_color=self.CARD); s.pack(pady=(4, 14)); self.ob_fade(s, MUTED)
            row = ctk.CTkFrame(fr, fg_color="transparent"); row.pack()
            e = ctk.CTkEntry(row, width=330, height=56, corner_radius=18, font=("Segoe UI", 21), justify="center"); e.insert(0, gen_nick()); e.pack(side="left")
            Btn(row, text="🎲", width=56, height=56, corner_radius=18, font=("Segoe UI", 22), fg_color=PANEL2, hover_color="#3a2550", command=lambda: (e.delete(0, "end"), e.insert(0, gen_nick()))).pack(side="left", padx=(10, 0))
            err = ctk.CTkLabel(fr, text="", text_color="#ff6f8f"); err.pack(pady=6)
            def go(_=None):
                n = re.sub(r"[^A-Za-z0-9_]", "", e.get())[:16]
                if len(n) < 3: return err.configure(text="Минимум 3 символа: латиница, цифры, _")
                acc = [n] + [a for a in self.S.cfg["accounts"] if a not in ("Player", n)]
                self.S.cfg["accounts"] = acc; self.S.cfg["account"] = n; self.acc.configure(values=acc); self.acc.set(n); self.S.save(); self.ob_edition()
            e.bind("<Return>", go); self.ob_button(fr, "Готово  →", go).pack(pady=(4, 0))
        self.ob_type(t, "Теперь придумай ник", 40, reveal)

    def ob_greet(self):
        name = self.S.cfg["name"]; fr = self.ob_frame(); self.ob_logo(fr, 150)
        t = ctk.CTkLabel(fr, text="", font=("Segoe UI", 30, "bold"), text_color=PINK, wraplength=580); t.pack(pady=(200, 0))
        def reveal():
            s = ctk.CTkLabel(fr, text="Сейчас коротко покажу, что здесь за что отвечает", font=("Segoe UI", 16), text_color=self.CARD); s.pack(pady=10); self.ob_fade(s, MUTED)
            self.after(2000, lambda: fr.winfo_exists() and self.ob_tour(0))
        self.ob_type(t, f"Приветствуем, {name}! 🌸", 50, reveal)

    def ob_tour(self, i=0):
        icon, title, desc = self.TOUR[i]; fr = self.ob_frame()
        ctk.CTkLabel(fr, text=icon, font=("Segoe UI", 72)).pack(pady=(44, 0))
        t = ctk.CTkLabel(fr, text="", font=("Segoe UI", 32, "bold"), text_color=TXT); t.pack(); self.ob_type(t, title, 22)
        d = ctk.CTkLabel(fr, text=desc, font=("Segoe UI", 16), text_color=self.CARD, wraplength=520, justify="center"); d.pack(pady=18); self.ob_fade(d, MUTED, 16)
        dots = ctk.CTkFrame(fr, fg_color="transparent"); dots.pack(pady=6)
        for k in range(len(self.TOUR)): ctk.CTkLabel(dots, text="●", text_color=PINK if k == i else "#3a2f49", font=("Segoe UI", 14)).pack(side="left", padx=3)
        row = ctk.CTkFrame(fr, fg_color="transparent"); row.pack(pady=(10, 0))
        if i > 0: self.btn(row, "←", lambda: self.ob_tour(i - 1), w=60, height=48, kind="dark").pack(side="left", padx=6)
        last = i == len(self.TOUR) - 1
        self.ob_button(row, "Начать 🚀" if last else "Дальше  →", self.ob_finish if last else (lambda: self.ob_tour(i + 1)), w=260).pack(side="left", padx=6)
        if not last: ctk.CTkButton(fr, text="Пропустить", fg_color="transparent", hover=False, text_color=MUTED, width=100, command=self.ob_finish).pack(pady=(8, 0))

    def ob_finish(self):
        if getattr(self, "_closing", False): return
        if not self.S.cfg.get("shortcut_done"): self.make_shortcut()
        self._closing = True; _sfx("success"); self.S.cfg["tour"] = True; self.S.save(); self.refresh_play()
        def shut(n=0):
            if not self.ob.winfo_exists(): return
            t = n / 18; self.ob.place(x=0, y=0, relwidth=1, relheight=max(0.001, 1 - t * t))
            if n < 18: self.after(14, lambda: shut(n + 1))
            else:
                self.ob.destroy(); self.ob = None; self._closing = False
                self.set_status(f"Добро пожаловать, {self.S.cfg['name']}! Выбери сборку и жми «Играть» 🌸")
        shut()

    def make_shortcut(self):
        try:
            frozen = getattr(sys, "frozen", False)
            if frozen and str(Path(sys.executable).resolve()).lower().startswith(str(Path(tempfile.gettempdir()).resolve()).lower()):
                self.toast("Лаунчер запущен из временной папки (архива): распакуй его и запусти заново — тогда создастся ярлык", "⚠"); return
            self.S.data.mkdir(parents=True, exist_ok=True)
            ico = self.S.data / "icon.ico"; shutil.copy(BASE / "assets" / "icon.ico", ico); png = self.S.data / "icon.png"; shutil.copy(BASE / "assets" / "logo.png", png)
            if os.name == "nt":
                me = Path(__file__).resolve()
                if frozen: target, args, icon, wd = sys.executable, "", sys.executable, str(Path(sys.executable).parent)
                else:
                    py = Path(sys.executable); pw = py.with_name("pythonw.exe")
                    target, args, icon, wd = str(pw if pw.exists() else py), f'"{me}"', str(ico), str(me.parent)
                q = lambda s: str(s).replace("'", "''")
                ps = ("$w=New-Object -ComObject WScript.Shell;"
                      "foreach($d in @([Environment]::GetFolderPath('Desktop'),[Environment]::GetFolderPath('Programs'))){"
                      "$s=$w.CreateShortcut($d+'\\Sakura Launcher.lnk');"
                      f"$s.TargetPath='{q(target)}';$s.Arguments='{q(args)}';$s.WorkingDirectory='{q(wd)}';$s.IconLocation='{q(icon)},0';$s.Description='Sakura Launcher';$s.Save()}}")
                subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True, creationflags=0x08000000)
                self.toast("Ярлык на рабочем столе и в меню «Пуск» создан 🌸")
            else:
                exe = sys.executable if frozen else f'{sys.executable} "{Path(__file__).resolve()}"'
                txt = f"[Desktop Entry]\nType=Application\nName=Sakura Launcher\nExec={exe}\nIcon={png}\nTerminal=false\nCategories=Game;\n"
                apps = Path.home() / ".local/share/applications"; apps.mkdir(parents=True, exist_ok=True)
                for d in (apps, Path.home() / "Desktop"):
                    if d.exists(): f = d / "sakura-launcher.desktop"; f.write_text(txt); f.chmod(0o755)
                self.toast("Ярлык создан 🌸")
            self.S.cfg["shortcut_done"] = True; self.S.save()
        except Exception as e:
            messagebox.showerror(APP, f"Не удалось создать ярлык: {e}")

    # ------------------------------------------------ versions + launch
    def load_versions(self):
        try: self.versions = mll.utils.get_version_list()
        except Exception as e: self.log(f"Нет связи с Mojang: {e}"); self.versions = [{"id": "1.21.4", "type": "release"}]

    def ensure_fabric_api(self, mc, mods):
        """Fabric API нужен визуалам. Порядок: кэш -> Modrinth -> maven.fabricmc.net. Возвращает (успех, причина)."""
        cache = self.S.data / "cache" / "fabric-api"; cache.mkdir(parents=True, exist_ok=True); cf = cache / f"{mc}.jar"; errs = []
        if cf.exists() and cf.stat().st_size > 1000: shutil.copy(cf, mods / f"fabric-api-cached-{mc}.jar"); return True, ""
        try:
            q = urllib.parse.urlencode({"loaders": '["fabric"]', "game_versions": json.dumps([mc])})
            vs = http_json(f"https://api.modrinth.com/v2/project/P7dR8mSH/version?{q}")
            if vs:
                f = next((x for x in vs[0]["files"] if x.get("primary")), vs[0]["files"][0]); data = http_get(f["url"])
                (mods / f["filename"]).write_bytes(data); cf.write_bytes(data); return True, ""
            errs.append("на Modrinth нет Fabric API для этой версии")
        except Exception as e: errs.append(f"Modrinth: {e}")
        try:
            xml = http_get("https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/maven-metadata.xml").decode("utf-8", "replace")
            vers = [v for v in re.findall(r"<version>([^<]+)</version>", xml) if v.endswith("+" + mc)]
            if vers:
                v = vers[-1]; data = http_get(f"https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/{v}/fabric-api-{v}.jar")
                (mods / f"fabric-api-{v}.jar").write_bytes(data); cf.write_bytes(data); return True, ""
            errs.append("на maven.fabricmc.net нет Fabric API для этой версии")
        except Exception as e: errs.append(f"maven: {e}")
        return False, "; ".join(errs)
    def fabric_api_help(self, mc, mods, why):
        if messagebox.askyesno(APP, f"Не удалось получить Fabric API для Minecraft {mc}.\n\nПричина: {why}\n\nИгра запущена БЕЗ визуалов. Открыть страницу Fabric API и папку mods, чтобы положить файл вручную?"):
            webbrowser.open(f"https://modrinth.com/mod/fabric-api/versions?g={mc}&l=fabric"); self.open_dir(mods)
    def t_fabric_api(self):
        i = self.cur_inst()
        if i["loader"] != "Fabric": return self.toast("Fabric API нужен только сборкам на Fabric", "ℹ")
        mods = self.S.path(i) / "mods"; mods.mkdir(parents=True, exist_ok=True); self.toast("Ставлю Fabric API…", "⬇")
        def work():
            if any(x.name.lower().startswith("fabric-api") for x in mods.glob("*.jar")): self.ui(lambda: self.toast("Fabric API уже установлен", "✔")); return
            ok, why = self.ensure_fabric_api(i["mc"], mods)
            self.ui(lambda: self.toast("Fabric API установлен" if ok else "Не удалось: " + why[:90], "✔" if ok else "⚠"))
        threading.Thread(target=work, daemon=True).start()
    # ------------------------------------------------ Java / Bedrock
    BED_PKG = {False: "Microsoft.MinecraftUWP", True: "Microsoft.MinecraftWindowsBeta"}
    def bedrock_info(self, force=False):
        """Установлен ли Bedrock и какая версия (через PowerShell, только Windows). Результат кэшируется на 30 секунд."""
        prev = bool(self.S.cfg.get("bedrock_preview")); cache = getattr(self, "_bed", {})
        if not force and prev in cache and time.time() - cache[prev][0] < 30: return cache[prev][1]
        info = {"installed": False, "version": "", "aumid": "", "why": ""}
        if not IS_WIN: info["why"] = "Bedrock запускается только на Windows"
        else:
            try:
                ps = ("$p=Get-AppxPackage -Name " + self.BED_PKG[prev] + " | Select-Object -First 1; "
                      "if($p){$m=Get-AppxPackageManifest $p; $id=$m.Package.Applications.Application.Id; $p.Version+'|'+$p.PackageFamilyName+'!'+$id}")
                r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=20, creationflags=0x08000000)
                out = (r.stdout or "").strip().splitlines()
                if out and "|" in out[-1]: v, a_ = out[-1].split("|", 1); info.update(installed=True, version=v, aumid=a_)
                else: info["why"] = "не найден у этого пользователя Windows"
            except Exception as e: info["why"] = str(e)[:80]
        self._bed = dict(cache); self._bed[prev] = (time.time(), info); return info
    def play_bedrock(self, join=None):
        if not IS_WIN: return self.toast("Bedrock запускается только на Windows", "⚠")
        self.toast("Запускаю Minecraft Bedrock…", "🧱")
        def work():
            info = self.bedrock_info(True)
            if not info["installed"]: self.ui(lambda: self.bedrock_help(info["why"])); return
            try:
                if join and not self.S.cfg.get("bedrock_preview"):
                    host, _, port = join.partition(":"); os.startfile(f"minecraft://connect/?serverUrl={urllib.parse.quote(host)}&serverPort={port or 19132}")
                else:
                    subprocess.Popen(["explorer.exe", "shell:AppsFolder\\" + info["aumid"]], creationflags=0x08000000)
                    if join: self.ui(lambda: (self.clipboard_clear(), self.clipboard_append(join), self.toast("Адрес сервера скопирован — вставь его в игре", "📋")))
                self.S.cfg["bedrock_last"] = time.time(); self.S.save(); self.ui(self.refresh_info)
            except Exception as e:
                msg = str(e)[:70]; self.ui(lambda: self.toast("Не удалось запустить Bedrock: " + msg, "⚠"))
        threading.Thread(target=work, daemon=True).start()
    def bedrock_help(self, why=""):
        if messagebox.askyesno(APP, "Minecraft Bedrock не найден на этом компьютере" + (f" ({why})" if why else "") + ".\n\nНужна купленная игра из Microsoft Store (Minecraft для Windows / Java & Bedrock Edition) и вход в свой аккаунт Microsoft.\n\nОткрыть Microsoft Store?"):
            try: os.startfile("ms-windows-store://search/?query=Minecraft")
            except Exception: webbrowser.open("https://www.minecraft.net/download")
    def bedrock_check(self):
        self.toast("Проверяю Bedrock…", "🔎")
        def work():
            i = self.bedrock_info(True)
            self.ui(lambda: self.toast(f"Bedrock {i['version']} найден" if i["installed"] else "Bedrock не найден: " + (i["why"] or "—"), "✔" if i["installed"] else "⚠"))
        threading.Thread(target=work, daemon=True).start()
    def set_edition(self, val):
        ed = "bedrock" if "Bedrock" in str(val) else "java"
        if ed == "bedrock" and not IS_WIN: self.toast("Bedrock доступен только на Windows", "⚠"); ed = "java"
        self.S.cfg["edition"] = ed; self.S.save(); self.apply_edition()
    def toggle_edition(self): self.set_edition("☕ Java" if self.S.cfg.get("edition") == "bedrock" else "🧱 Bedrock")
    def play_label(self): return "▶   ИГРАТЬ  (Bedrock)" if self.S.cfg.get("edition") == "bedrock" else "▶   ИГРАТЬ"
    def apply_edition(self, silent=False):
        if self.S.cfg.get("edition") == "bedrock" and not IS_WIN: self.S.cfg["edition"] = "java"
        be = self.S.cfg.get("edition") == "bedrock"; lab = "🧱 Bedrock" if be else "☕ Java"
        self.ed_seg.set(lab)
        if hasattr(self, "ed_set"): self.ed_set.set(lab)
        if not self.busy: self.play_btn.configure(text=self.play_label())
        self.play_sel.configure(state="disabled" if be else "normal"); self.refresh_play()
        if not silent: self.toast("Режим: Minecraft " + ("Bedrock" if be else "Java"), "🧱" if be else "☕")
    def refresh_bedrock_info(self):
        def work():
            info = self.bedrock_info(); worlds = 0
            try:
                pkg = self.BED_PKG[bool(self.S.cfg.get("bedrock_preview"))] + "_8wekyb3d8bbwe"
                base = Path(os.environ.get("LOCALAPPDATA", "")) / "Packages" / pkg / "LocalState" / "games" / "com.mojang" / "minecraftWorlds"
                if base.exists(): worlds = len([d for d in base.iterdir() if d.is_dir()])
            except Exception: pass
            self.ui(lambda: self.apply_bedrock_info(info, worlds))
        threading.Thread(target=work, daemon=True).start()
    def apply_bedrock_info(self, info, worlds):
        if self.S.cfg.get("edition") != "bedrock": return
        last = time.strftime("%d.%m.%Y %H:%M", time.localtime(self.S.cfg["bedrock_last"])) if self.S.cfg.get("bedrock_last") else "ещё не запускали"
        vals = {"ver": info["version"] or "не найден", "ld": "Bedrock" + (" Preview" if self.S.cfg.get("bedrock_preview") else ""), "ram": "—", "mods": "—", "worlds": worlds if info["installed"] else "—",
                "shots": "—", "size": "—", "sak": "только Java", "last": last, "time": "—"}
        for k, v in vals.items(): self.info_vals[k].configure(text=str(v))
        for w in self.info_mods.winfo_children(): w.destroy()
        txt = "Моды Java и визуалы Sakura на Bedrock не работают." if info["installed"] else "Bedrock не найден: " + (info["why"] or "нужна купленная игра из Microsoft Store")
        ctk.CTkLabel(self.info_mods, text=txt, text_color=MUTED, wraplength=330, justify="left").pack(anchor="w")

    def ob_edition(self):
        fr = self.ob_frame()
        ctk.CTkLabel(fr, text="🎮", font=("Segoe UI", 44), text_color=PINK).pack(pady=(26, 0))
        t = ctk.CTkLabel(fr, text="", font=("Segoe UI", 28, "bold"), text_color=PINK); t.pack()
        def reveal():
            if not fr.winfo_exists(): return
            s = ctk.CTkLabel(fr, text="Во что будешь играть? Это можно поменять в любой момент.", font=("Segoe UI", 13), text_color=self.CARD); s.pack(pady=(4, 10)); self.ob_fade(s, MUTED)
            row = ctk.CTkFrame(fr, fg_color="transparent"); row.pack(pady=4)
            def pick(ed): self.S.cfg["edition"] = ed; self.S.save(); self.apply_edition(True); (self.ob_visuals if ed == "java" else self.ob_greet)()
            Btn(row, text="☕\n\nJava Edition\nсборки · моды · визуалы", width=250, height=180, corner_radius=20, fg_color=PANEL2, hover_color="#4a2c5e", text_color=TXT, font=("Segoe UI", 15, "bold"), command=lambda: pick("java")).pack(side="left", padx=8)
            Btn(row, text="🧱\n\nBedrock Edition\nWindows · аккаунт Microsoft", width=250, height=180, corner_radius=20, fg_color=PANEL2, hover_color="#4a2c5e", text_color=TXT, font=("Segoe UI", 15, "bold"), state="normal" if IS_WIN else "disabled", command=lambda: pick("bedrock")).pack(side="left", padx=8)
            ctk.CTkLabel(fr, text="Bedrock запускается из Microsoft Store: нужна купленная игра." if IS_WIN else "Bedrock доступен только на Windows.", font=("Segoe UI", 11), text_color=MUTED).pack(pady=(10, 0))
        self.ob_type(t, "Какая версия игры?", 40, reveal)

    def forget_install(self, key, code=1):
        """Сбросить отметку «установлено» (после вылета игры или по кнопке) — тогда файлы перепроверятся."""
        if code == 0: return
        reg = rj(self.S.data / "installed.json", {}); reg.pop(key, None); (self.S.data / "installed.json").write_text(json.dumps(reg), encoding="utf-8")
    def t_verify(self):
        i = self.cur_inst(); self.forget_install(f'{i["mc"]}|{i["loader"]}'); self.toast("Файлы проверятся при следующем запуске", "🔧")
    def set_status(self, t): self.ui(lambda: self.status.configure(text=t[:70])); self.log(t)
    def play(self):
        if self.busy: return
        if self.S.cfg.get("edition") == "bedrock": return self.play_bedrock()
        i = self.S.inst(self.S.cfg["selected"]) or self.S.instances[0]; self.S.save()
        self.busy = True; self.play_btn.configure(state="disabled", text="Подготовка…")
        threading.Thread(target=self.run, args=(i,), daemon=True).start()

    def run(self, inst):
        S = self.S
        try:
            mc, ld = inst["mc"], inst["loader"]; mcd = str(S.mc); self.maxv = 1
            cb = {"setStatus": self.set_status, "setMax": lambda m: setattr(self, "maxv", max(m, 1)), "setProgress": lambda v: self.ui(lambda: self.bar.set(min(v / self.maxv, 1)))}
            key = f"{mc}|{ld}"; reg = rj(S.data / "installed.json", {}); vid = reg.get(key)
            fast = bool(vid) and (S.mc / "versions" / vid / f"{vid}.json").exists() and (S.mc / "runtime").exists()
            if fast: self.set_status("Файлы игры уже установлены — запускаю без проверки"); self.ui(lambda: self.bar.set(1))
            else:
                self.set_status(f"Установка Minecraft {mc}…"); mll.install.install_minecraft_version(mc, mcd, callback=cb); vid = mc
                if ld == "Fabric":
                    self.set_status("Установка Fabric…"); mll.fabric.install_fabric(mc, mcd, callback=cb); vid = f"fabric-loader-{mll.fabric.get_latest_loader_version()}-{mc}"
                elif ld == "Quilt":
                    self.set_status("Установка Quilt…"); mll.quilt.install_quilt(mc, mcd, callback=cb); vid = f"quilt-loader-{mll.quilt.get_latest_loader_version()}-{mc}"
                elif ld == "Forge":
                    fv = mll.forge.find_forge_version(mc)
                    if not fv: raise RuntimeError(f"Для Minecraft {mc} нет версии Forge.")
                    self.set_status(f"Установка Forge {fv}…"); mll.forge.install_forge_version(fv, mcd, callback=cb); vid = mll.forge.forge_to_installed_version(fv)
                reg[key] = vid; (S.data / "installed.json").write_text(json.dumps(reg), encoding="utf-8")
            gd = S.path(inst); mods = gd / "mods"; mods.mkdir(parents=True, exist_ok=True)
            for old in mods.glob("_sakura_*.jar"): old.unlink()
            if ld == "Fabric" and inst.get("inject"):
                n = 0
                jar = best_jar_for(mc)
                if jar: shutil.copy(jar, mods / ("_sakura_" + jar.name)); n += 1; self.log(f"Визуалы {mod_info(jar)[1]} для Minecraft {mc} подключены")
                else: self.log(f"Визуалов под Minecraft {mc} пока нет (есть: " + ", ".join(v["mc"] for v in visuals_versions()) + ")")
                if n and not any(x.name.lower().startswith("fabric-api") for x in mods.glob("*.jar")):
                    self.set_status("Готовлю Fabric API…"); ok, why = self.ensure_fabric_api(mc, mods)
                    if not ok:
                        for f in mods.glob("_sakura_*.jar"): f.unlink()
                        self.log(f"Fabric API: {why}. Визуалы пропущены, чтобы игра запустилась."); self.set_status("Fabric API не найден — запускаю без визуалов")
                        self.ui(lambda w=why: self.fabric_api_help(mc, mods, w))
            nick = re.sub(r"[^A-Za-z0-9_]", "", self.acc.get())[:16] or "Player"
            ram = inst.get("ram") or S.cfg["ram"]
            opts = {"username": nick, "uuid": offline_uuid(nick), "token": "0", "gameDirectory": str(gd), "launcherName": "SakuraLauncher", "jvmArguments": self.jvm_args(ram)}
            if S.cfg["java"]: opts["executablePath"] = S.cfg["java"]
            join = self.join; self.join = None
            if join: host, _, port = join.partition(":"); opts["server"] = host; opts["port"] = port or "25565"
            cmd = mll.command.get_minecraft_command(vid, mcd, opts)
            inst["last"] = time.time(); S.save(); self.set_status("Игра запускается…"); self.ui(lambda: self.bar.set(1))
            kw = {"cwd": str(gd)}
            if os.name == "nt": kw["creationflags"] = 0x08000000
            AUDIO.pause(); _sfx("success"); t_play = time.time()
            pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", **kw)
            self.ui(lambda: (self.play_btn.configure(text="Игра запущена"), self.iconify() if S.cfg["hide"] else None))
            for line in pr.stdout: self.log(line.rstrip())
            code = pr.wait(); inst["time"] = inst.get("time", 0) + int(time.time() - t_play); S.save(); AUDIO.resume(); self.forget_install(key, code); self.set_status(f"Игра закрыта (код {code})"); self.ui(self.refresh_info); ses = int(time.time() - t_play); self.ui(lambda: self.toast(("Сессия: " + (fmt_time(ses) if ses >= 60 else "меньше минуты")) + ("   •   игра завершилась с ошибкой" if code else ""), "⚠" if code else "⏱"))
        except Exception as e: self.set_status(f"ОШИБКА: {e}"); self.ui(lambda: self.show("log"))
        finally:
            self.busy = False; AUDIO.resume()
            self.ui(lambda: (self.play_btn.configure(state="normal", text=self.play_label()), self.bar.set(0), self.deiconify()))

if __name__ == "__main__":
    sys.excepthook = lambda e, v, t: log_crash("необработанная ошибка", e, v, t)
    try:
        App().mainloop()
    except tk.TclError as e:
        log_crash("TclError", type(e), e, e.__traceback__)
        if "destroyed" not in str(e): raise
    except Exception as e:
        log_crash("ошибка запуска", type(e), e, e.__traceback__); raise
