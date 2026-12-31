"""Compte a rebours du Nouvel An, stylé, avec le Petit Prince.

Lancement : python compte_a_rebour.py
Auto-test de la logique (sans interface) : python compte_a_rebour.py --test
"""

import array
import math
import os
import random
import sys
import tempfile
import wave
from datetime import datetime, timedelta

try:
    import tkinter as tk
except ImportError:
    tk = None

BG = "#0b1026"
FG = "#f5f0e1"
ACCENT = "#ffd166"
DANGER = "#ff5d5d"
STAR_COLORS = ["#f5f0e1", "#ffd166", "#8ecae6", "#ffb4a2", "#cdb4db"]
FINAL_COUNT_COLORS = ["#ffd166", "#ff5d5d", "#8ecae6", "#cdb4db", "#ffb4a2", "#ffffff"]
PARTICLE_PALETTES = [
    ["#ffffff", "#fff3b0", "#ffd166", "#8a6d1a"],
    ["#e0f7ff", "#8ecae6", "#219ebc", "#14505e"],
    ["#ffe5ec", "#ffb4a2", "#ff5d5d", "#7a1f1f"],
    ["#f3e8ff", "#cdb4db", "#9d4edd", "#3c096c"],
]


def star_points(x, y, outer, inner, rotation, points=4):
    coords = []
    for i in range(points * 2):
        angle = rotation + i * math.pi / points
        radius = outer if i % 2 == 0 else inner
        coords.extend([x + math.cos(angle) * radius, y + math.sin(angle) * radius])
    return coords

EXUPERY_QUOTES = [
    "On ne voit bien qu'avec le cœur. L'essentiel est invisible pour les yeux.",
    "Tu deviens responsable pour toujours de ce que tu as apprivoisé.",
    "La perfection est atteinte, non pas quand il n'y a plus rien à ajouter, mais quand il n'y a plus rien à retirer.",
    "Si tu m'apprivoises, nous aurons besoin l'un de l'autre.",
    "Les étoiles sont belles, à cause d'une fleur que l'on ne voit pas.",
    "Il faut exiger de chacun ce que chacun peut donner.",
    "Les gens n'ont plus le temps de rien connaître.",
    "Il est plus difficile de juger soi-même que de juger les autres.",
    "Dans le désert, ce qui embellit le désert, c'est qu'il cache un puits quelque part.",
    "Il faut beaucoup de patience pour les chiffres.",
    "Les grandes personnes aiment les chiffres.",
    "Les grandes personnes sont décidément très bizarres.",
    "On ne connaît que les choses que l'on apprivoise.",
    "L'eau peut être bonne pour le corps. C'est la parole qui est bonne pour l'âme.",
    "Aimer, ce n'est pas se regarder l'un l'autre, c'est regarder ensemble dans la même direction.",
]

OTHER_QUOTES = [
    ("Le temps guérit toutes les blessures.", "Proverbe"),
    ("Qui vivra verra.", "Proverbe"),
    ("Le temps n'attend pas.", "Proverbe"),
    ("Le temps est un grand maître, dit-on ; le malheur est qu'il tue ses élèves.", "Hector Berlioz"),
    ("Il ne faut remettre au lendemain que ce que l'on peut faire le surlendemain.", "Proverbe"),
]



FRANCE_2027_HIGHLIGHTS = [
    ("11 avril 2027", "1er tour de l'élection présidentielle française"),
    ("25 avril 2027", "2nd tour de l'élection présidentielle française"),
    ("2 août 2027", "éclipse solaire : totale hors de France, partielle visible depuis la France"),
    ("Toute l'année 2027", "Année internationale du tourisme durable et résilient (ONU) : de belles occasions de voyager en France"),
]

KONAMI = ["Up", "Up", "Down", "Down", "Left", "Right", "Left", "Right", "b", "a"]


def downloads_folder():
    home = os.path.expanduser("~")
    for name in ("Downloads", "Téléchargements"):
        candidate = os.path.join(home, name)
        if os.path.isdir(candidate):
            return candidate
    return None


def prince_image_path():
    folder = downloads_folder()
    candidates = []
    if folder is not None:
        candidates.append(os.path.join(folder, "petit_prince.png"))
    candidates.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "petit_prince.png"))
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def next_new_year(now=None):
    now = now or datetime.now()
    return datetime(now.year + 1, 1, 1)


def split_remaining(delta):
    total = max(0, int(delta.total_seconds()))
    days, rest = divmod(total, 86400)
    hours, rest = divmod(rest, 3600)
    minutes, seconds = divmod(rest, 60)
    return days, hours, minutes, seconds


def format_countdown(delta):
    days, hours, minutes, seconds = split_remaining(delta)
    return f"{days:02d}j {hours:02d}:{minutes:02d}:{seconds:02d}"


def final_seconds(delta):
    if delta.total_seconds() <= 0:
        return 0
    return math.ceil(delta.total_seconds())


_quote_bag = []


def all_quotes():
    quotes = [f"« {quote} » — Saint-Exupéry" for quote in EXUPERY_QUOTES]
    quotes += [f"« {text} » — {author}" for text, author in OTHER_QUOTES]
    return quotes


def pick_quote():
    global _quote_bag
    if not _quote_bag:
        _quote_bag = all_quotes()
        random.shuffle(_quote_bag)
    return _quote_bag.pop()


def style_level(delta_seconds):
    if delta_seconds > 30 * 86400:
        return 0
    if delta_seconds > 7 * 86400:
        return 1
    if delta_seconds > 86400:
        return 2
    if delta_seconds > 3600:
        return 3
    if delta_seconds > 600:
        return 4
    return 5


LEVEL_FONT_SIZES = [48, 52, 56, 60, 64, 68]
LEVEL_COLORS = [FG, FG, "#ffe8a3", ACCENT, "#ffb347", "#ff8c42"]

MELODY_NOTES = [
    72, 76, 79, 84, 79, 76, 72, 76,
    77, 81, 84, 81, 79, 83, 86, 83,
    74, 77, 81, 86, 81, 77, 74, 77,
    72, 76, 79, 84, 83, 79, 76, 72,
]


def build_melody_wav(path, sample_rate=22050):
    frames = array.array("h")
    for note in MELODY_NOTES:
        frequency = 440.0 * 2 ** ((note - 69) / 12)
        for i in range(int(sample_rate * 0.25)):
            t = i / sample_rate
            envelope = min(1.0, t / 0.01) * math.exp(-3.0 * t / 0.25)
            sample = math.sin(2 * math.pi * frequency * t) + 0.3 * math.sin(4 * math.pi * frequency * t)
            frames.append(int(32767 * 0.35 * envelope * sample / 1.3))
    with wave.open(path, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(frames.tobytes())


class MusicPlayer:
    def __init__(self):
        self.playing = False
        self.path = os.path.join(tempfile.gettempdir(), "nouvel_an_melody.wav")
        try:
            import winsound
            self.winsound = winsound
            self.enabled = True
        except ImportError:
            self.winsound = None
            self.enabled = False

    def start(self):
        if not self.enabled or self.playing:
            return
        if not os.path.exists(self.path):
            build_melody_wav(self.path)
        self.winsound.PlaySound(self.path, self.winsound.SND_ASYNC | self.winsound.SND_LOOP)
        self.playing = True

    def stop(self):
        if not self.enabled or not self.playing:
            return
        self.winsound.PlaySound(None, self.winsound.SND_PURGE)
        self.playing = False


def selftest():
    assert next_new_year(datetime(2025, 12, 31, 23, 59, 59)) == datetime(2026, 1, 1)
    assert next_new_year(datetime(2025, 6, 15, 12, 0, 0)) == datetime(2026, 1, 1)
    assert next_new_year(datetime(2026, 1, 1, 0, 0, 0)) == datetime(2027, 1, 1)
    assert split_remaining(timedelta(days=1, hours=2, minutes=3, seconds=4)) == (1, 2, 3, 4)
    assert split_remaining(timedelta(seconds=-5)) == (0, 0, 0, 0)
    assert format_countdown(timedelta(days=3, hours=4, minutes=5, seconds=6)) == "03j 04:05:06"
    assert final_seconds(timedelta(seconds=5.2)) == 6
    assert final_seconds(timedelta(seconds=5)) == 5
    assert final_seconds(timedelta(seconds=0)) == 0
    assert final_seconds(timedelta(seconds=-1)) == 0
    assert style_level(40 * 86400) == 0
    assert style_level(10 * 86400) == 1
    assert style_level(2 * 86400) == 2
    assert style_level(7200) == 3
    assert style_level(700) == 4
    assert style_level(50) == 5
    assert EXUPERY_QUOTES and OTHER_QUOTES
    assert all(isinstance(q, str) and q for q in EXUPERY_QUOTES)
    assert all(text and author for text, author in OTHER_QUOTES)
    for _ in range(200):
        message = pick_quote()
        assert isinstance(message, str) and message
    global _quote_bag
    _quote_bag = []
    seen = {pick_quote() for _ in range(len(all_quotes()))}
    assert len(seen) == len(all_quotes())
    assert not any("argent" in quote for quote in all_quotes())
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "melody.wav")
        build_melody_wav(path)
        with wave.open(path) as wav:
            assert wav.getnframes() > 10000
    print("Tous les tests passent. Aucun bug detected (promis).")


class Particle:
    def __init__(self, x, y, vx, vy, life, colors, size, gravity=0.0, shape="spark"):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.colors = colors
        self.size = size
        self.gravity = gravity
        self.shape = shape
        self.rotation = random.uniform(0, math.pi)
        self.item = None

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.rotation += dt * 4
        self.life -= dt

    def current_color(self):
        ratio = 1 - self.life / self.max_life
        index = min(int(ratio * len(self.colors)), len(self.colors) - 1)
        return self.colors[index]

    def draw(self, canvas):
        color = self.current_color()
        if self.shape == "confetti":
            r = self.size * 2
            coords = [self.x - r, self.y - r / 2, self.x + r, self.y + r / 2]
            if self.item is None:
                self.item = canvas.create_rectangle(*coords, fill=color)
            else:
                canvas.coords(self.item, *coords)
        elif self.shape == "dot":
            r = self.size
            coords = [self.x - r, self.y - r, self.x + r, self.y + r]
            if self.item is None:
                self.item = canvas.create_oval(*coords, fill=color)
            else:
                canvas.coords(self.item, *coords)
        else:
            coords = star_points(self.x, self.y, self.size * 2.2, self.size * 0.7, self.rotation)
            if self.item is None:
                self.item = canvas.create_polygon(*coords, fill=color)
            else:
                canvas.coords(self.item, *coords)
        canvas.itemconfig(self.item, fill=color)


class CountdownApp:
    def __init__(self, root):
        self.root = root
        root.title("Le compte a rebours du Petit Prince")
        root.geometry("900x600")
        root.minsize(640, 480)
        root.configure(bg=BG)
        self.fullscreen = False

        self.target = next_new_year()
        self.real_target = self.target
        self.fast_mode = False
        self.celebrating = False
        self.zero_until = 0.0
        self.celebrate_until = 0.0
        self.last_firework = 0.0
        self.last_big = None
        self.last_message_at = 0.0
        self.particles = []
        self.stars = []
        self.background_item = None
        self.typed = ""
        self.konami_buffer = []
        self.arrow_buffer = []
        self.title_clicks = 0
        self.last_level = None
        self.twinkle_speed = 2.0
        self.pop_token = 0
        self.music = MusicPlayer()

        self.canvas = tk.Canvas(root, bg=BG, highlightthickness=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)

        self.title_label = tk.Label(
            root, text="Le Petit Prince vous souhaite une excellente année",
            bg=BG, fg=ACCENT, font=("Helvetica", 16, "bold"), cursor="hand2",
        )
        self.title_label.place(relx=0.5, rely=0.07, anchor="center")
        self.title_label.bind("<Button-1>", self.on_title_click)

        self.count_label = tk.Label(root, text="", bg=BG, fg=FG, font=("Helvetica", 48, "bold"))
        self.count_label.place(relx=0.5, rely=0.42, anchor="center")

        self.message_label = tk.Label(
            root, text="", bg=BG, fg=FG, font=("Helvetica", 14),
            wraplength=760, justify="center",
        )
        self.message_label.place(relx=0.5, rely=0.78, anchor="center")

        self.hidden_button = tk.Label(root, text="·", bg=BG, fg=BG, cursor="hand2")
        self.hidden_button.place(relx=1.0, rely=1.0, anchor="se")
        self.hidden_button.bind("<Button-1>", self.on_hidden_button)

        self.prince_image = self.load_prince_image()
        if self.prince_image is not None:
            self.background_item = self.canvas.create_image(450, 300, image=self.prince_image)

        root.bind("<Key>", self.on_key)
        root.bind("<Configure>", self.on_resize)
        root.bind("<F11>", self.toggle_fullscreen)
        root.bind("<Escape>", self.exit_fullscreen)
        root.bind("<F2>", lambda _event: self.show_france_2027())
        root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.set_fullscreen(True)
        self.set_message(pick_quote())
        self.tick()

    def load_prince_image(self):
        path = prince_image_path()
        if path is None:
            return None
        try:
            return tk.PhotoImage(file=path)
        except Exception:
            return None

    def set_message(self, text):
        self.message_label.config(text=text)
        self.last_message_at = self.now_seconds()

    def now_seconds(self):
        return datetime.now().timestamp()

    def on_resize(self, event):
        if event.widget is self.root:
            self.make_stars()
            if self.background_item is not None:
                self.canvas.coords(self.background_item, event.width // 2, event.height // 2)

    def make_stars(self):
        self.canvas.delete("star")
        self.stars = []
        width = max(self.root.winfo_width(), 640)
        height = max(self.root.winfo_height(), 480)
        for _ in range(140):
            x = random.uniform(0, width)
            y = random.uniform(0, height * 0.75)
            item = self.canvas.create_oval(x - 1, y - 1, x + 1, y + 1, fill=FG, tags="star")
            self.stars.append((item, random.uniform(0, math.pi * 2)))

    def spawn_particle(self, x, y, vx, vy, life, colors, size, gravity=0.0, shape="spark"):
        if self.canvas.winfo_width() <= 1 or len(self.particles) >= 600:
            return
        particle = Particle(x, y, vx, vy, life, colors, size, gravity, shape)
        particle.draw(self.canvas)
        self.particles.append(particle)

    def burst(self, x, y, count=30, confetti=False):
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(60, 320)
            if confetti and random.random() < 0.6:
                shape = "confetti"
            else:
                shape = random.choice(["spark", "spark", "dot"])
            self.spawn_particle(
                x, y,
                math.cos(angle) * speed,
                math.sin(angle) * speed,
                random.uniform(1.0, 2.2),
                random.choice(PARTICLE_PALETTES),
                random.uniform(2.0, 4.0),
                gravity=160 if shape == "confetti" else 60,
                shape=shape,
            )

    def update_particles(self, dt):
        for particle in self.particles[:]:
            particle.update(dt)
            if particle.life <= 0:
                self.canvas.delete(particle.item)
                self.particles.remove(particle)
            else:
                particle.draw(self.canvas)

    def update_stars(self):
        t = self.now_seconds()
        for item, phase in self.stars:
            color = FG if math.sin(t * self.twinkle_speed + phase) > 0 else "#3a4670"
            self.canvas.itemconfig(item, fill=color)

    def apply_style_level(self, level):
        self.count_label.config(font=("Helvetica", LEVEL_FONT_SIZES[level], "bold"), fg=LEVEL_COLORS[level])
        style = "italic" if level >= 3 else "normal"
        self.message_label.config(font=("Helvetica", 14 + level // 2, style))
        self.twinkle_speed = 2.0 + level * 1.5
        self.set_message(pick_quote())
        self.burst(self.root.winfo_width() // 2, self.root.winfo_height() // 2, count=20 + level * 10)
        self.canvas.config(bg="#1c2440")
        self.root.after(120, lambda: self.canvas.config(bg=BG))

    def on_close(self):
        self.music.stop()
        self.root.destroy()

    def set_fullscreen(self, enabled):
        self.fullscreen = enabled
        try:
            self.root.attributes("-fullscreen", enabled)
        except Exception:
            pass
        try:
            if enabled:
                self.root.overrideredirect(True)
                geometry = f"{self.root.winfo_screenwidth()}x{self.root.winfo_screenheight()}+0+0"
                self.root.geometry(geometry)
            else:
                self.root.overrideredirect(False)
                self.root.geometry("900x600")
        except Exception:
            pass

    def toggle_fullscreen(self, _event=None):
        self.set_fullscreen(not self.fullscreen)

    def exit_fullscreen(self, _event=None):
        if self.fullscreen:
            self.set_fullscreen(False)

    def tick(self):
        now = datetime.now()
        delta = (self.target - now).total_seconds()
        dt = 0.05

        if delta <= 0 and not self.celebrating:
            self.start_celebration()

        if self.celebrating:
            if self.now_seconds() < self.zero_until:
                self.count_label.config(text="0", fg=DANGER, font=("Helvetica", 170, "bold"))
            else:
                color = STAR_COLORS[int(self.now_seconds() * 2) % len(STAR_COLORS)]
                self.count_label.config(text=f"BONNE ANNEE {self.real_target.year} !", fg=color, font=("Helvetica", 64, "bold"))
                self.count_label.place(
                    relx=0.5 + random.uniform(-0.008, 0.008),
                    rely=0.42 + random.uniform(-0.015, 0.015),
                    anchor="center",
                )
            if self.now_seconds() >= self.celebrate_until:
                self.end_celebration()
            else:
                if self.now_seconds() - self.last_firework > 0.4:
                    self.last_firework = self.now_seconds()
                    self.burst(
                        random.uniform(60, max(self.root.winfo_width() - 60, 120)),
                        random.uniform(60, 260),
                        count=60, confetti=True,
                    )
                for _ in range(2):
                    self.spawn_particle(
                        random.uniform(0, max(self.root.winfo_width(), 640)), -10,
                        random.uniform(-30, 30), random.uniform(40, 120),
                        random.uniform(3.0, 5.0), random.choice(PARTICLE_PALETTES),
                        random.uniform(2.0, 3.5), gravity=50, shape="confetti",
                    )
        else:
            if delta <= 10:
                self.music.start()
                self.update_final_count(delta)
            else:
                level = style_level(delta)
                if level != self.last_level:
                    self.last_level = level
                    self.apply_style_level(level)
                self.count_label.config(text=format_countdown(timedelta(seconds=delta)))
                self.last_big = None
            if self.now_seconds() - self.last_message_at > 12:
                self.set_message(pick_quote())
            if random.random() < 0.1 + 0.12 * (self.last_level or 0):
                self.spawn_particle(
                    random.uniform(0, max(self.root.winfo_width(), 640)),
                    max(self.root.winfo_height(), 480) - 10,
                    random.uniform(-15, 15), random.uniform(-50, -20),
                    random.uniform(2.5, 5.0), random.choice(PARTICLE_PALETTES),
                    random.uniform(1.5, 2.5), shape="spark",
                )
            if delta <= 10 and random.random() < 0.6:
                self.burst(
                    random.uniform(0, max(self.root.winfo_width(), 640)),
                    random.uniform(100, 300), count=3,
                )

        self.update_particles(dt)
        self.update_stars()
        self.root.after(50, self.tick)

    def update_final_count(self, delta):
        big = final_seconds(timedelta(seconds=delta))
        if big != self.last_big:
            self.last_big = big
            self.pop_token += 1
            token = self.pop_token
            if big <= 5 and big > 0:
                size = 170
            elif big > 0:
                size = 140
            else:
                size = 54
            color = FINAL_COUNT_COLORS[big % len(FINAL_COUNT_COLORS)]
            self.count_label.config(text=str(big), fg=color, font=("Helvetica", size + 60, "bold"))
            self.root.after(120, lambda: self.apply_pop_size(token, size))
            self.root.after(60, lambda: self.flash_background(token))
            self.root.bell()
            self.burst(
                self.root.winfo_width() // 2, self.root.winfo_height() // 2 - 40,
                count=40 if big > 0 else 120, confetti=big == 0,
            )

    def apply_pop_size(self, token, size):
        if token == self.pop_token and not self.celebrating:
            self.count_label.config(font=("Helvetica", size, "bold"))

    def flash_background(self, token):
        if token != self.pop_token:
            return
        self.canvas.config(bg="#1c2440")
        self.root.after(90, lambda: self.unflash_background(token))

    def unflash_background(self, token):
        if token == self.pop_token:
            self.canvas.config(bg=BG)

    def start_celebration(self):
        self.celebrating = True
        self.music.start()
        self.root.bell()
        self.burst(self.root.winfo_width() // 2, self.root.winfo_height() // 2, count=150, confetti=True)
        if not self.fast_mode:
            self.real_target = self.target
        self.zero_until = self.now_seconds() + 1.0
        self.celebrate_until = self.now_seconds() + 21.0
        self.last_firework = 0.0
        self.set_message("« Les etoiles sont belles, a cause d'une fleur que l'on ne voit pas. » — Saint-Exupéry")

    def end_celebration(self):
        celebrated_year = self.real_target.year
        self.celebrating = False
        self.fast_mode = False
        self.music.stop()
        self.target = next_new_year()
        self.real_target = self.target
        self.zero_until = 0.0
        self.last_big = None
        self.last_level = None
        self.pop_token += 1
        self.canvas.config(bg=BG)
        self.count_label.place(relx=0.5, rely=0.42, anchor="center")
        if celebrated_year == 2027:
            self.show_france_2027()
        self.set_message(pick_quote())

    def trigger_verification(self):
        if self.celebrating:
            if self.fast_mode:
                self.end_celebration()
            return
        self.target = datetime.now() + timedelta(seconds=6)
        self.fast_mode = True
        self.set_message("Verification anti-bug : mode ultra-rapide (6 secondes). Refais Haut-Bas-Haut-Bas pour restaurer.")

    def on_hidden_button(self, _event):
        self.trigger_verification()

    def on_title_click(self, _event):
        self.title_clicks += 1
        if self.title_clicks % 5 == 0:
            self.set_message("Tu cherches les easter eggs ? Le renard est tres fier de toi.")
            self.burst(self.root.winfo_width() // 2, 80, count=25)

    def on_key(self, event):
        keysym = event.keysym
        self.arrow_buffer = (self.arrow_buffer + [keysym])[-4:]
        if self.arrow_buffer == ["Up", "Down", "Up", "Down"]:
            self.arrow_buffer = []
            self.trigger_verification()
        self.konami_buffer = (self.konami_buffer + [keysym])[-len(KONAMI):]
        if self.konami_buffer == KONAMI:
            self.konami_buffer = []
            self.set_message("Konami ! 30 ans plus tard, tu restes un enfant de l'air. Volons, et que le compte soit avec toi.")
            self.burst(self.root.winfo_width() // 2, 200, count=60, confetti=True)

        char = event.char
        if char and char.isalnum():
            self.typed = (self.typed + char.lower())[-20:]
            if self.typed.endswith("renard"):
                self.typed = ""
                self.show_fox_egg()
            elif self.typed.endswith("bug"):
                self.typed = ""
                self.set_message("Aucun bug detecte. Le mentionner serait deja un bug.")
            elif self.typed.endswith("2027"):
                self.typed = ""
                self.show_france_2027()

    def show_france_2027(self):
        popup = tk.Toplevel(self.root)
        popup.title("2027 en France : les temps forts")
        popup.configure(bg=BG)
        tk.Label(
            popup, text="2027 en France : les temps forts de l'année",
            bg=BG, fg=ACCENT, font=("Helvetica", 16, "bold"),
        ).pack(pady=10)
        for date, text in FRANCE_2027_HIGHLIGHTS:
            tk.Label(
                popup, text=f"{date} — {text}", bg=BG, fg=FG,
                font=("Helvetica", 12), wraplength=520, justify="left", anchor="w",
            ).pack(pady=4, padx=20, fill="x")
        tk.Label(
            popup,
            text="Source : Wikipédia, article « 2027 » — événements prévus, susceptibles d'évoluer.",
            bg=BG, fg="#8ecae6", font=("Helvetica", 10), wraplength=520, justify="center",
        ).pack(pady=10, padx=20)
        tk.Button(
            popup, text="Fermer", command=popup.destroy,
            bg=BG, fg=FG, activebackground=ACCENT, activeforeground=BG,
        ).pack(pady=(0, 10))

    def show_fox_egg(self):
        popup = tk.Toplevel(self.root)
        popup.title("Le renard")
        popup.configure(bg=BG)
        if self.prince_image is not None:
            label = tk.Label(popup, image=self.prince_image, bg=BG)
            label.image = self.prince_image
            label.pack(pady=10)
        tk.Label(
            popup,
            text="« On ne voit bien qu'avec le coeur. L'essentiel est invisible pour les yeux. »\n"
                 "Et n'oublie jamais : tu deviens responsable pour toujours\n"
                 "de ce que tu as apprivoise. — Le renard, via Saint-Exupéry",
            bg=BG, fg=ACCENT, font=("Helvetica", 13), wraplength=420, justify="center",
        ).pack(pady=10, padx=20)
        self.burst(self.root.winfo_width() // 2, 150, count=40, confetti=True)


def main():
    if "--test" in sys.argv:
        selftest()
        return
    if tk is None:
        print("tkinter est requis (inclus avec Python sur Windows/macOS, paquet python3-tk sur Linux).")
        sys.exit(1)
    root = tk.Tk()
    CountdownApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
