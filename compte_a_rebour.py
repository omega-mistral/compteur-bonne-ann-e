"""Compte a rebours du Nouvel An, stylé, avec le Petit Prince.

Lancement : python compte_a_rebour.py
Auto-test de la logique (sans interface) : python compte_a_rebour.py --test
"""

import math
import os
import random
import sys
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

JOKES = [
    "Pourquoi les developpeurs confondent-ils Noel et Halloween ? Parce que OCT 31 = DEC 25.",
    "Il y a 10 types de personnes : celles qui comprennent le binaire, et les autres.",
    "Pourquoi les programmeurs preferent-ils le mode sombre ? Parce que la lumiere attire les bugs.",
    "Un request SQL entre dans un bar, voit deux autres queries et demande : « Je peux JOIN you ? »",
    "Pourquoi le developpeur est-il devenu pauvre ? Il a utilise tout son cache.",
    "Combien de programmeurs faut-il pour changer une ampoule ? Aucun, c'est un bug materiel.",
    "Pourquoi les plongeurs plongent-ils toujours en arriere ? Sinon, ils tombent dans le bateau.",
    "Mon code fonctionne parfaitement sur ma machine. Ce sont les autres machines qui sont cassees.",
]

EXUPERY_QUOTES = [
    "On ne voit bien qu'avec le coeur. L'essentiel est invisible pour les yeux.",
    "Tu deviens responsable pour toujours de ce que tu as apprivoise.",
    "La perfection est atteinte, non pas quand il n'y a plus rien a ajouter, mais quand il n'y a plus rien a retirer.",
    "Si tu m'apprivoises, nous aurons besoin l'un de l'autre.",
    "Les etoiles sont belles, a cause d'une fleur que l'on ne voit pas.",
    "Il faut exiger de chacun ce que chacun peut donner.",
    "Les gens n'ont plus le temps de rien kennen.",
    "L'eau peut etre bonne pour le corps. C'est la parole qui est bonne pour l'ame.",
    "Il est plus difficile de juger soi-meme que de juger les autres.",
    "Dans le desert, ce qui embellit le desert, c'est qu'il cache un puits quelque part.",
]

OTHER_QUOTES = [
    ("Rien n'est plus puissant qu'une idee dont l'heure est venue.", "Victor Hugo"),
    ("Je pense, donc je suis.", "René Descartes"),
    ("Au milieu de l'hiver, j'apprenais enfin qu'il y avait en moi un ete invincible.", "Albert Camus"),
    ("Un voyage de mille lieues commence par un seul pas.", "Lao Tseu"),
    ("Choisis un travail que tu aimes, et tu n'auras pas a travailler un seul jour de ta vie.", "Confucius"),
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


def pick_quote():
    if random.random() < 0.08:
        text, author = random.choice(OTHER_QUOTES)
        return f"« {text} » — {author}"
    return f"« {random.choice(EXUPERY_QUOTES)} » — Saint-Exupéry"


def pick_message():
    if random.random() < 0.3:
        return random.choice(JOKES)
    return pick_quote()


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
    assert JOKES and EXUPERY_QUOTES and OTHER_QUOTES
    assert all(isinstance(q, str) and q for q in JOKES + EXUPERY_QUOTES)
    assert all(text and author for text, author in OTHER_QUOTES)
    for _ in range(200):
        message = pick_message()
        assert isinstance(message, str) and message
    print("Tous les tests passent. Aucun bug detected (promis).")


class Particle:
    def __init__(self, x, y, vx, vy, life, color, size, gravity=0.0):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.color = color
        self.size = size
        self.gravity = gravity
        self.item = None

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.life -= dt


class CountdownApp:
    def __init__(self, root):
        self.root = root
        root.title("Le compte a rebours du Petit Prince")
        root.geometry("900x600")
        root.minsize(640, 480)
        root.configure(bg=BG)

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
        self.title_clicks = 0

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
        for _ in range(90):
            x = random.uniform(0, width)
            y = random.uniform(0, height * 0.75)
            item = self.canvas.create_oval(x - 1, y - 1, x + 1, y + 1, fill=FG, tags="star")
            self.stars.append((item, random.uniform(0, math.pi * 2)))

    def spawn_particle(self, x, y, vx, vy, life, color, size, gravity=0.0):
        if self.canvas.winfo_width() <= 1:
            return
        particle = Particle(x, y, vx, vy, life, color, size, gravity)
        particle.item = self.canvas.create_oval(
            x - size, y - size, x + size, y + size, fill=color,
        )
        self.particles.append(particle)

    def burst(self, x, y, count=30, confetti=False):
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(40, 220)
            self.spawn_particle(
                x, y,
                math.cos(angle) * speed,
                math.sin(angle) * speed,
                random.uniform(0.8, 1.8),
                random.choice(STAR_COLORS),
                random.uniform(1.5, 3.5),
                gravity=120 if confetti else 40,
            )

    def update_particles(self, dt):
        for particle in self.particles[:]:
            particle.update(dt)
            if particle.life <= 0:
                self.canvas.delete(particle.item)
                self.particles.remove(particle)
            else:
                r = particle.size
                self.canvas.coords(particle.item, particle.x - r, particle.y - r, particle.x + r, particle.y + r)

    def update_stars(self):
        t = self.now_seconds()
        for item, phase in self.stars:
            color = FG if math.sin(t * 2 + phase) > 0 else "#3a4670"
            self.canvas.itemconfig(item, fill=color)

    def tick(self):
        now = datetime.now()
        delta = (self.target - now).total_seconds()
        dt = 0.05

        if delta <= 0 and not self.celebrating:
            self.start_celebration()

        if self.celebrating:
            if self.now_seconds() < self.zero_until:
                self.count_label.config(text="0", fg=DANGER, font=("Helvetica", 150, "bold"))
            else:
                self.count_label.config(text=f"BONNE ANNEE {self.real_target.year} !", fg=ACCENT, font=("Helvetica", 54, "bold"))
            if self.now_seconds() >= self.celebrate_until:
                self.end_celebration()
            elif self.now_seconds() - self.last_firework > 0.4:
                self.last_firework = self.now_seconds()
                self.burst(
                    random.uniform(60, max(self.root.winfo_width() - 60, 120)),
                    random.uniform(60, 260),
                    count=40, confetti=True,
                )
                self.root.bell()
        else:
            if delta <= 10:
                self.update_final_count(delta)
            else:
                self.count_label.config(
                    text=format_countdown(timedelta(seconds=delta)),
                    fg=FG, font=("Helvetica", 48, "bold"),
                )
                self.last_big = None
            if self.now_seconds() - self.last_message_at > 12:
                self.set_message(pick_message())
            if random.random() < 0.3:
                self.spawn_particle(
                    random.uniform(0, max(self.root.winfo_width(), 640)),
                    max(self.root.winfo_height(), 480) - 10,
                    random.uniform(-10, 10), random.uniform(-40, -15),
                    random.uniform(2.0, 4.0), random.choice(STAR_COLORS), 1.5,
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
            if big <= 5 and big > 0:
                size, color = 150, DANGER
            elif big > 0:
                size, color = 120, ACCENT
            else:
                size, color = 54, ACCENT
            self.count_label.config(text=str(big), fg=color, font=("Helvetica", size, "bold"))
            self.root.bell()
            self.burst(
                self.root.winfo_width() // 2, self.root.winfo_height() // 2 - 40,
                count=20 if big > 0 else 60, confetti=big == 0,
            )

    def start_celebration(self):
        self.celebrating = True
        if not self.fast_mode:
            self.real_target = self.target
        self.zero_until = self.now_seconds() + 1.0
        self.celebrate_until = self.now_seconds() + 21.0
        self.last_firework = 0.0
        self.set_message("« Les etoiles sont belles, a cause d'une fleur que l'on ne voit pas. » — Saint-Exupéry")

    def end_celebration(self):
        self.celebrating = False
        self.fast_mode = False
        self.target = next_new_year()
        self.real_target = self.target
        self.zero_until = 0.0
        self.last_big = None
        self.set_message(pick_quote())

    def on_hidden_button(self, _event):
        if self.celebrating:
            if self.fast_mode:
                self.end_celebration()
            return
        self.target = datetime.now() + timedelta(seconds=6)
        self.fast_mode = True
        self.set_message("Mode ultra-rapide : 6 secondes pour verifier le dernier seconde, sans bug.")

    def on_title_click(self, _event):
        self.title_clicks += 1
        if self.title_clicks % 5 == 0:
            self.set_message("Tu cherches les easter eggs ? Le renard est tres fier de toi.")
            self.burst(self.root.winfo_width() // 2, 80, count=25)

    def on_key(self, event):
        keysym = event.keysym
        self.konami_buffer = (self.konami_buffer + [keysym])[-len(KONAMI):]
        if self.konami_buffer == KONAMI:
            self.konami_buffer = []
            self.set_message("Konami ! 30 ans plus tard, tu restes un enfant de l'air. Volons, et que le compte soit avec toi.")
            self.burst(self.root.winfo_width() // 2, 200, count=60, confetti=True)

        char = event.char
        if char and char.isalpha():
            self.typed = (self.typed + char.lower())[-20:]
            if self.typed.endswith("renard"):
                self.typed = ""
                self.show_fox_egg()
            elif self.typed.endswith("bug"):
                self.typed = ""
                self.set_message("Aucun bug detecte. Le mentionner serait deja un bug.")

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
