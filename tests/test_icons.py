import json
import customtkinter as CTk
from tqdm import tqdm

from CTkTree import CTkTree, icons, profiler


def test_basic():
    App = CTk.CTk()
    frame = CTk.CTkFrame(App)
    frame._canvas.create_text(100, 100, **icons.translate_icon("Windows"))
    frame.pack()
    App.mainloop()


def test_icon():
    App = CTk.CTk()
    Tree = CTkTree(App)
    Tree.pack()
    Tree.create_row("Root", icon="Python")
    App.mainloop()


def test_icons():
    App = CTk.CTk()
    Tree = CTkTree(App)
    Tree.pack()
    App.update()

    @profiler.Profiler
    def gen():
        for n, icon in enumerate(icons.ICONS):
            print(icon)
            Tree.create_row("Root", text=icon, icon=icon, do_draw=False)
        Tree._generate_tree()

    gen()
    Tree.grid(row=0, column=0, sticky="news")
    App.grid_columnconfigure(0, weight=1)
    App.grid_rowconfigure(0, weight=1)

    App.mainloop()


def test_extensions():
    App = CTk.CTk()
    App.update()
    Tree = CTkTree(App)

    @profiler.Profiler
    def gen():
        for n, icon in enumerate(icons.EXTENSIONS):
            print(icon)
            Tree.create_row("Root", text=icon, icon=icon, do_draw=False)
        Tree._generate_tree()

    Tree.grid(row=0, column=0, sticky="news")
    App.grid_columnconfigure(0, weight=1)
    App.grid_rowconfigure(0, weight=1)
    gen()

    App.mainloop()
