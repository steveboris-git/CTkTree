import random

from CTkTree import CTkTree, profiler
import customtkinter as CTk
from pathlib import Path


def test_C():
    App = CTk.CTk()
    App.geometry("1000x1000")
    App.configure(topmost=True)
    Tree = CTkTree(App, rootalias="C:/Users")
    Root = Path("C:/Users")
    Tree.grid(row=0, column=0, sticky="news", columnspan=2)
    App.grid_columnconfigure(0, weight=1)
    App.grid_rowconfigure(0, weight=1)
    App.update()
    cur = 0
    selection = 0

    def walk(root: Path):
        outfiles = []
        try:
            for path, dirs, files in (root.walk()):
                nonlocal cur
                for f in files:
                    file = f"{(path / f).as_posix()},,,{(path).as_posix()}"
                    outfiles.append(file)
                    cur += 1
                for d in dirs:
                    file = f"{(path / d).as_posix()},,,{path.as_posix()}"
                    outfiles.append(file)
        except KeyboardInterrupt:
            print("Skipped")
        return outfiles

    walkfile = Path(__file__).parent / "walk.tmp"
    if not walkfile.exists():
        files = walk(Root)
        with open(walkfile, "w") as f:
            f.write("\n".join(files))

    # @profiler.Profiler
    def gen():
        with open(walkfile, "r", encoding="utf-8") as f:
            number = 0
            for x in f.read().splitlines():
                try:
                    file, parent = x.split(",,,")
                    Tree.create_row(parent, file, file, do_draw=False)
                    number += 1
                except BaseException as e:
                    raise BaseException(e)

            f.seek(0)
            nonlocal selection
            selection = f.read().splitlines()[random.randrange(number)].split(",,,")[0]

        Tree.generate_tree()
    gen()
    App.update()
    print(selection)
    Tree.select(str(selection))
    Resetbutton = CTk.CTkButton(App, command=Tree.generate_tree)
    Resetbutton.grid(row=1, column=0)
    Slider = CTk.CTkSlider(App, command=Tree._parent_canvas.yview_moveto)
    Slider.grid(row=1, column=1)
    App.mainloop()


def test_C_with_icons():
    App = CTk.CTk()
    App.geometry("1000x1000")
    Tree = CTkTree(App, rootalias="C:/Users")
    Root = Path("C:/Users")
    Tree.grid(row=0, column=0, sticky="news")
    App.grid_columnconfigure(0, weight=1)
    App.grid_rowconfigure(0, weight=1)
    App.update()
    cur = 0
    selection = 0

    def walk(root: Path):
        outfiles = []
        try:
            for path, dirs, files in (root.walk()):
                nonlocal cur
                for f in files:
                    file = f"{(path / f).as_posix()},,,{(path).as_posix()}"
                    outfiles.append(file)
                    cur += 1
                for d in dirs:
                    file = f"{(path / d).as_posix()},,,{path.as_posix()}"
                    outfiles.append(file)
        except KeyboardInterrupt:
            print("Skipped")
        return outfiles

    walkfile = Path(__file__).parent / "walk.tmp"
    if not walkfile.exists():
        files = walk(Root)
        with open(walkfile, "w") as f:
            f.write("\n".join(files))

    @profiler.Profiler
    def gen():
        with open(walkfile, "r", encoding="utf-8") as f:
            number = 0
            for x in f.read().splitlines():
                try:
                    file, parent = x.split(",,,")
                    icon = file.split(".", 1)
                    if len(icon) > 1:
                        icon = icon[1]
                    else:
                        icon = "file"
                    Tree.create_row(parent, file, file, icon=icon, do_draw=False)
                    number += 1
                except BaseException as e:
                    raise BaseException(e)

            f.seek(0)
            nonlocal selection
            selection = f.read().splitlines()[random.randrange(number)].split(",,,")[0]

        Tree.generate_tree()
    gen()
    App.update()
    # Tree.select(selection)
    App.mainloop()


def test_C_unfold(monkeypatch):
    App = CTk.CTk()
    App.geometry("1000x1000")
    Tree = CTkTree(App, rootalias="C:/Users")
    # monkeypatch.setattr(CTkTree, "_draw_row", lambda self, row: print(row))
    Root = Path("C:/Users")
    Tree.grid(row=0, column=0, sticky="news")
    profilerfunction = profiler.Profiler(CTkTree.generate_tree)
    monkeypatch.setattr(CTkTree, "generate_tree", profilerfunction)
    App.grid_columnconfigure(0, weight=1)
    App.grid_rowconfigure(0, weight=1)
    cur = 0
    selection = 0

    def walk(root: Path):
        outfiles = []
        for path, dirs, files in (root.walk()):
            nonlocal cur
            for f in files:
                file = f"{(path / f).as_posix()},,,{(path).as_posix()}"
                outfiles.append(file)
                cur += 1
            for d in dirs:
                file = f"{(path / d).as_posix()},,,{path.as_posix()}"
                outfiles.append(file)
        return outfiles

    walkfile = Path(__file__).parent / "walk.tmp"
    if not walkfile.exists():
        files = walk(Root)
        with open(walkfile, "w") as f:
            f.write("\n".join(files))

    def gen():
        with open(walkfile, "r", encoding="utf-8") as f:
            number = 0
            try:
                for x in f.read().splitlines():
                    try:
                        file, parent = x.split(",,,")
                        Tree.create_row(parent, file, file, do_draw=False)
                        number += 1
                    except BaseException as e:
                        breakpoint()
                        print(e)
            except KeyboardInterrupt:
                print("Skipped")
            f.seek(0)
            nonlocal selection
            selection = f.read().splitlines()[random.randrange(number)].split(",,,")[0]

        for iid, row in Tree._rows.items():
            if len(row["children"]) > 0:
                Tree._show_children(True, iid)

        Tree.generate_tree()
    gen()
    App.update()
    # Tree.select(selection)
    App.mainloop()


def test_simple_list():
    App = CTk.CTk()
    App.geometry("1000x1000")
    Tree = CTkTree(App)
    Tree.grid(row=0, column=0, sticky="news")
    Tree.rowconfigure(0, weight=1)
    Tree.columnconfigure(0, weight=1)
    for i in range(100):
        Tree.create_row("Root", i, str(i), do_draw=False)
    Tree.generate_tree()
    App.mainloop()
