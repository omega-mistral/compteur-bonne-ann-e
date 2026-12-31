"""Tests headless : faux tkinter + faux temps pour piloter l'app sans ecran."""

import os
import sys
import tempfile
import types
from datetime import datetime as real_datetime, timedelta


class FakeWidget:
    def __init__(self, master=None, **kwargs):
        self.kwargs = kwargs
        self.handlers = {}

    def config(self, **kwargs):
        self.kwargs.update(kwargs)

    configure = config

    def pack(self, **kwargs):
        pass

    def place(self, **kwargs):
        pass

    def destroy(self):
        pass

    def bind(self, event, handler):
        self.handlers[event] = handler

    def winfo_width(self):
        return 900

    def winfo_height(self):
        return 600

    def winfo_screenwidth(self):
        return 1920

    def winfo_screenheight(self):
        return 1080


class FakeCanvas(FakeWidget):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.next_id = 0

    def create_oval(self, *args, **kwargs):
        self.next_id += 1
        return self.next_id

    def create_image(self, *args, **kwargs):
        self.next_id += 1
        return self.next_id

    def create_polygon(self, *args, **kwargs):
        self.next_id += 1
        return self.next_id

    def create_rectangle(self, *args, **kwargs):
        self.next_id += 1
        return self.next_id

    def delete(self, *args):
        pass

    def coords(self, *args):
        pass

    def itemconfig(self, *args, **kwargs):
        pass


class FakeTk(FakeWidget):
    def __init__(self):
        super().__init__()
        self.bells = 0

    def title(self, *args):
        pass

    def geometry(self, *args):
        pass

    def minsize(self, *args):
        pass

    def after(self, ms, callback):
        pass

    def bell(self):
        self.bells += 1

    def protocol(self, *args):
        pass

    def attributes(self, *args):
        pass

    def overrideredirect(self, *args):
        pass


class FakeToplevel(FakeWidget):
    def title(self, *args):
        pass


fake_tk = types.ModuleType("tkinter")
fake_tk.Tk = FakeTk
fake_tk.Toplevel = FakeToplevel
fake_tk.Label = FakeWidget
fake_tk.Button = FakeWidget
fake_tk.Canvas = FakeCanvas
fake_tk.PhotoImage = lambda **kwargs: object()
sys.modules["tkinter"] = fake_tk

import compte_a_rebour as app_module


class FakeDateTime(real_datetime):
    current = real_datetime(2025, 12, 31, 20, 0, 0)

    @classmethod
    def now(cls, tz=None):
        return cls.current


app_module.datetime = FakeDateTime


def advance(app, seconds):
    steps = int(seconds / 0.05)
    for _ in range(steps):
        FakeDateTime.current += timedelta(seconds=0.05)
        app.tick()


def main():
    app_module.selftest()

    root = FakeTk()
    app = app_module.CountdownApp(root)
    app.make_stars()
    app.music.start()
    app.music.stop()
    assert app.fullscreen
    app.toggle_fullscreen()
    assert not app.fullscreen
    app.toggle_fullscreen()
    assert app.fullscreen
    app.exit_fullscreen()
    assert not app.fullscreen
    app.toggle_fullscreen()

    assert "j" in app.count_label.kwargs["text"], app.count_label.kwargs
    assert not app.celebrating

    app.on_hidden_button(None)
    assert app.fast_mode
    assert app.target == FakeDateTime.current + timedelta(seconds=6)

    saw_zero = False
    saw_final_digits = False
    for _ in range(200):
        FakeDateTime.current += timedelta(seconds=0.05)
        app.tick()
        text = str(app.count_label.kwargs["text"])
        if app.celebrating and text == "0":
            saw_zero = True
        if text in ("1", "2", "3", "4", "5", "6"):
            saw_final_digits = True
        if app.celebrating and text.startswith("BONNE ANNEE"):
            break
    assert saw_final_digits, "le compteur final 6..1 ne s'est pas affiche"
    assert saw_zero, "le zero ne s'est pas affiche"
    assert app.count_label.kwargs["text"] == "BONNE ANNEE 2026 !", app.count_label.kwargs
    assert root.bells > 0

    advance(app, 22)
    assert not app.celebrating
    assert not app.fast_mode
    assert app.target == real_datetime(2026, 1, 1), app.target

    app.on_hidden_button(None)
    advance(app, 7)
    assert app.celebrating
    app.on_hidden_button(None)
    assert not app.celebrating
    assert not app.fast_mode
    assert app.target == real_datetime(2026, 1, 1)

    for keysym in ["Up", "Down", "Up", "Down"]:
        app.on_key(types.SimpleNamespace(keysym=keysym, char=""))
    assert app.fast_mode
    advance(app, 7)
    assert app.celebrating
    app.on_hidden_button(None)
    assert not app.celebrating
    assert not app.fast_mode

    for keysym in app_module.KONAMI:
        app.on_key(types.SimpleNamespace(keysym=keysym, char=""))
    assert "Konami" in app.message_label.kwargs["text"]

    for char in "renard":
        app.on_key(types.SimpleNamespace(keysym=char, char=char))
    assert app.message_label is not None

    for char in "bug":
        app.on_key(types.SimpleNamespace(keysym=char, char=char))
    assert "bug" in app.message_label.kwargs["text"]

    assert app_module.FRANCE_2027_HIGHLIGHTS
    app.show_france_2027()
    for char in "2027":
        app.on_key(types.SimpleNamespace(keysym=char, char=char))

    for _ in range(5):
        app.on_title_click(None)
    assert "easter eggs" in app.message_label.kwargs["text"]

    app.particles.clear()
    app.burst(450, 300, count=50, confetti=True)
    assert len(app.particles) == 50
    for _ in range(6):
        app.update_particles(0.5)
    assert len(app.particles) == 0

    with tempfile.TemporaryDirectory() as tmp:
        downloads = os.path.join(tmp, "Downloads")
        os.mkdir(downloads)
        image_path = os.path.join(downloads, "petit_prince.png")
        with open(image_path, "wb") as file:
            file.write(b"png")
        original = app_module.downloads_folder
        app_module.downloads_folder = lambda: downloads
        try:
            assert app_module.prince_image_path() == image_path
        finally:
            app_module.downloads_folder = original

    print("Tests headless : scenario complet OK (countdown, ultra-rapide, zero, fete, easter eggs, particules, image dans Telechargements).")


if __name__ == "__main__":
    main()
