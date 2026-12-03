from CTkTree import CTkTree
import customtkinter as CTk
from pathlib import Path
from tqdm import tqdm

def test_C():
    App = CTk.CTk()
    App.geometry("1000x1000")
    Tree = CTkTree(App, rootname="C:/Users")
    Root = Path("C:/Users")
    Tree.grid(row=0, column=0, sticky="news")
    App.grid_columnconfigure(0,weight=1)
    App.grid_rowconfigure(0, weight=1)
    cur = 0

    def walk(root: Path):
        outfiles = []
        try:
            for path, dirs, files in tqdm(root.walk()):
                nonlocal cur
                for f in files:
                    file = f"{(path/f).as_posix()},,,{(path).as_posix()}"
                    outfiles.append(file)
                    cur +=1
                for d in dirs:
                    file = f"{(path/d).as_posix()},,,{path.as_posix()}"
                    outfiles.append(file)
        except KeyboardInterrupt:
            print("Skipped")
        return outfiles

    walkfile = Path(__file__).parent / "walk.tmp"
    if not walkfile.exists():
        files = walk(Root)
        with open(walkfile, "w") as f:
            f.write("\n".join(files))

    with open(walkfile, "r", encoding="utf-8") as f:
        for x in f.read().splitlines():
            try:
                file, parent = x.split(",,,")
            except:
                continue
            Tree.create_row(file, parent, file, do_draw=False)
        
    Tree._generate_tree()
    App.mainloop()